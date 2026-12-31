"""Collecte des données d'un cas scellé, pour les quatre bras de l'objectif B.

Applique les sections 4, 5 et 7 de docs/plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md.
Chaque cas du tirage scellé demande deux choses, et deux seulement :

- les **maladies candidates** et leur ordre, tels qu'Open Targets les rend pour le
  gène — c'est le bras B, et c'est aussi l'outil existant tel qu'on s'en sert ;
- les **conditions que ClinVar nomme pour ce variant précis** — c'est ce que le
  moteur 1 apporte, et rien d'autre.

**L'ambiguïté donne une abstention, jamais une supposition.** Si la recherche
ClinVar ne rend aucun enregistrement, ou en rend plusieurs, le cas est déclaré
abstenu et compté comme tel. Choisir « le plus probable » parmi plusieurs
enregistrements reviendrait à fabriquer la donnée que le bras A est censé
apporter, et le gain mesuré serait le nôtre, pas celui du moteur.

Le débit, les réessais et l'absence de toute adresse de contact dans les requêtes
viennent de `src.annotate_locus`, pour ne pas écrire deux fois la même politesse
envers des services publics.

Ce module **n'écrit aucun fichier**. L'appelant redirige sa sortie hors du dépôt
et la scelle, comme pour le tirage.

Recherche seulement : aucune sortie de ce module n'est une prescription, une dose
ou un diagnostic.
"""

from __future__ import annotations

import json
import re
from http.client import HTTPException
from src.check_annotation_demo import valid_score
from collections.abc import Mapping, Sequence
from urllib.parse import urlencode

from src.annotate_locus import OPENTARGETS, TOOL, Refused, request_json
from src.classement_moteurs_1_2 import CANDIDATES, InsufficientData, clinvar_conditions, normalise_identifier

ENSEMBL_LOOKUP = "https://rest.ensembl.org/lookup/symbol/homo_sapiens/"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

#: Requête des maladies candidates. La taille vient du protocole, pas d'un essai.
DISEASES_QUERY = (
    "query Target($id: String!, $size: Int!) "
    "{ meta { dataVersion { year month iteration } } "
    "target(ensemblId: $id) { id approvedSymbol "
    "associatedDiseases(page: {index: 0, size: $size}) "
    "{ count rows { score disease { id name } } } } }"
)


def ensembl_identifier(payload: Mapping[str, object]) -> str:
    """Identifiant Ensembl du gène, lu dans la réponse de recherche par symbole.

    Le champ `object_type` est vérifié : une recherche par symbole peut rendre un
    transcrit ou une protéine, et interroger Open Targets avec un identifiant de
    transcrit rendrait une liste vide qu'on prendrait pour une absence
    d'association.
    """
    kind = str(payload.get("object_type") or "")
    identifier = str(payload.get("id") or "")
    if kind != "Gene" or not identifier.startswith("ENSG"):
        raise InsufficientData(
            f"La recherche par symbole n'a pas rendu un gène mais « {kind or 'rien'} »."
        )
    return identifier


def candidate_rows(payload: Mapping[str, object], expected_gene: str | None = None) -> list[dict[str, object]]:
    """Maladies candidates d'Open Targets, dans l'ordre où elles arrivent.

    L'ordre n'est pas retrié : c'est lui le bras B. Le retrier, même « pour
    uniformiser », détruirait la seule chose que ce bras apporte.
    """
    target = ((payload.get("data") or {}).get("target")) or {}
    if not target:
        raise InsufficientData("Open Targets ne connaît pas ce gène.")
    if expected_gene is not None:
        version = ((payload["data"].get("meta") or {}).get("dataVersion") or {})
        if payload.get("errors") or target.get("id") != expected_gene:
            raise ValueError("Réponse partielle ou mauvaise cible Open Targets.")
        if not version.get("year") or not version.get("month"):
            raise ValueError("Version Open Targets absente.")
    associated = target.get("associatedDiseases") or {}
    rows = associated.get("rows") or []
    if expected_gene is not None:
        count = associated.get("count")
        if type(count) is not int or count < 0 or len(rows) != min(count, CANDIDATES):
            raise ValueError("Liste de candidates incomplète.")
    if not rows:
        raise InsufficientData("Open Targets ne rend aucune association pour ce gène.")
    candidates = []
    for row in rows:
        disease = row.get("disease") or {}
        if expected_gene is None and not disease.get("id"):
            continue
        try:
            identifier = normalise_identifier(disease.get("id"))
        except InsufficientData as error:
            raise ValueError("Identifiant Open Targets invalide.") from error
        if expected_gene is not None:
            if not disease.get("name") or not valid_score(row.get("score")):
                raise ValueError("Association invalide.")
            if any(previous["id"] == identifier for previous in candidates):
                raise ValueError("Candidate en double.")
            if candidates and row["score"] > candidates[-1]["score"]:
                raise ValueError("Ordre des scores incohérent.")
        candidates.append(
            {"id": identifier, "nom": disease.get("name"), "score": row.get("score")}
        )
    return candidates


def clinvar_uid(payload: Mapping[str, object]) -> str:
    """Identifiant ClinVar du variant, ou une abstention si la recherche hésite.

    Zéro résultat et plusieurs résultats sont traités de la même façon : une
    abstention. Ce ne sont pourtant pas la même chose, et le rapport les
    distingue ; mais ni l'une ni l'autre ne permet de nommer le variant, et c'est
    tout ce qui compte ici.
    """
    result = payload.get("esearchresult") or {}
    identifiers = result.get("idlist") or []
    if not isinstance(identifiers, list):
        raise ValueError("Liste d’identifiants ClinVar invalide.")
    if len(identifiers) != 1 or str(result.get("count", 1)) != "1":
        raise InsufficientData(
            f"La recherche ClinVar rend {len(identifiers)} enregistrements, il en faut un."
        )
    uid = str(identifiers[0])
    if not re.fullmatch(r"[1-9][0-9]*", uid):
        raise ValueError("Identifiant ClinVar invalide.")
    return uid


def verify_variant_identity(record, uid, dbsnp):
    """Vérifie le lien ESearch → ESummary → dbSNP avant de lire les traits."""
    if str(record.get("uid")) != uid:
        raise ValueError("L'identifiant de la fiche diffère de la recherche ClinVar.")
    variants = record.get("variation_set") or []
    if len(variants) != 1:
        raise InsufficientData("Variant ClinVar absent ou ambigu.")
    ids = set()
    for ref in variants[0].get("variation_xrefs") or []:
        if ref.get("db_source") != "dbSNP":
            continue
        value = str(ref.get("db_id") or "").strip().removeprefix("rs")
        if not re.fullmatch(r"[1-9][0-9]*", value):
            raise InsufficientData("Référence dbSNP illisible.")
        ids.add("rs" + value)
    if ids != {dbsnp}:
        raise InsufficientData("Identifiant dbSNP absent, discordant ou ambigu dans ClinVar.")
    return variants[0]


def search_term(dbsnp: str) -> str:
    """Terme de recherche ClinVar : l'identifiant dbSNP donné par la source de vérité.

    La première version cherchait par gène et changement d'acide aminé, sous la
    forme `p.Pro726Thr`. Un contrôle technique sur un cas déjà lu l'a mise en
    défaut : la recherche par gène et changement rend **vingt** enregistrements,
    car plusieurs changements de nucléotide donnent le même changement de
    protéine. Le bras A se serait alors abstenu presque partout, et son inertie
    aurait été la nôtre, pas celle du moteur.

    L'identifiant dbSNP, lui, est donné par `humsavar.txt` pour chaque variant et
    désigne un variant précis. Quand la source n'en donne pas — elle écrit
    « - » —, le cas s'abstient. Aucune autre écriture n'est tentée : en essayer
    plusieurs jusqu'à ce que l'une réponde reviendrait à chercher le résultat
    plutôt que le variant.
    """
    dbsnp = dbsnp.strip()
    if not re.fullmatch(r"rs[1-9][0-9]*", dbsnp):
        raise InsufficientData(
            "La source de vérité ne donne pas d'identifiant dbSNP pour ce variant."
        )
    return f"{dbsnp}[Variant ID]"


def fetch_case(case: Mapping[str, object], *, request=None) -> dict[str, object]:
    """Données d'un cas, ou le motif de son abstention. Ne lève jamais sur réseau.

    Une requête refusée est une abstention, pas un arrêt : le protocole compte les
    cas tombés, il ne les retire pas du jeu. Un seul service en panne ne doit pas
    pouvoir vider la mesure.
    """
    if request is None:
        request = request_json
    gene = str(case.get("gene") or "")
    report: dict[str, object] = {"gene": gene, "variant": case.get("variant")}
    stage = "conditions"
    try:
        dbsnp = str(case.get("dbsnp") or "-").strip()
        term = search_term(dbsnp)
        stage = "candidates"
        lookup = json.loads(
            request(f"{ENSEMBL_LOOKUP}{gene}?content-type=application/json")
        )
        ensembl = ensembl_identifier(lookup)
        diseases = json.loads(
            request(
                OPENTARGETS,
                {
                    "query": DISEASES_QUERY,
                    "variables": {"id": ensembl, "size": CANDIDATES},
                },
            )
        )
        report["ensembl"] = ensembl
        report["candidates"] = candidate_rows(diseases, ensembl)
        report["version_opentargets"] = diseases["data"]["meta"]["dataVersion"]
        stage = "conditions"
        query = urlencode(
            {
                "db": "clinvar",
                "term": term,
                "retmode": "json",
                "tool": TOOL,
            }
        )
        found = json.loads(request(f"{EUTILS}esearch.fcgi?{query}"))
        uid = clinvar_uid(found)
        summary = json.loads(
            request(
                f"{EUTILS}esummary.fcgi?"
                + urlencode({"db": "clinvar", "id": uid, "retmode": "json", "tool": TOOL})
            )
        )
        record = ((summary.get("result") or {}).get(uid)) or {}
        if not record or record.get("error"):
            raise ValueError("Fiche ClinVar absente de la réponse.")
        symbols = {g.get("symbol") for g in record.get("genes") or []}
        variant = verify_variant_identity(record, uid, dbsnp)
        change = str(case.get("change") or "").removeprefix("p.")
        if (symbols != {gene} or not change
                or not re.search(r"(?<![A-Za-z0-9])" + re.escape(change) + r"(?![A-Za-z0-9])",
                                 variant.get("variation_name") or "")):
            raise InsufficientData("Correspondance gène–substitution non établie.")
        if not (record.get("germline_classification") or {}).get("trait_set"):
            raise InsufficientData("Aucun trait ClinVar.")
        report["clinvar_uid"] = uid
        report["dbsnp_verifie"] = dbsnp
        report["conditions"] = sorted(clinvar_conditions(record))
    except InsufficientData as refus:
        report["abstention"] = f"{stage} : {refus}"
    except (Refused, OSError, HTTPException, ValueError, TypeError, AttributeError, KeyError) as error:
        report["abstention"] = f"{stage} : incident de récupération ({type(error).__name__})"
        report["echec_technique"] = True
    return report


def summarise(reports: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """État de la collecte, abstentions comptées par motif.

    Les abstentions sont rangées par motif plutôt que totalisées : « Open Targets
    ne connaît pas ce gène » et « ClinVar hésite entre trois enregistrements » ne
    disent pas du tout la même chose sur ce que vaut la chaîne.
    """
    motifs: dict[str, int] = {}
    complete = 0
    for report in reports:
        motif = report.get("abstention")
        if not motif and report.get("echec_technique"):
            motif = "échec technique"
        if motif:
            motifs[str(motif).split(" : ", 1)[0]] = (
                motifs.get(str(motif).split(" : ", 1)[0], 0) + 1
            )
        else:
            complete += 1
    return {
        "cas": len(reports),
        "complets": complete,
        "abstentions": len(reports) - complete,
        "motifs": dict(sorted(motifs.items())),
    }
