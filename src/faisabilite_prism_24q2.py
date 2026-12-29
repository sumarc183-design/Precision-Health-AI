"""Faisabilité inter-séries PRISM, uniquement à partir des métadonnées."""

import csv
from collections import Counter
import hashlib
import io
import json
import re
from pathlib import Path

from src.controle_dp7 import listes, selection
from src.origines_prism import profils_rna, relations, table
from src.reponse_lignees import missing
from src.separation_prism import composantes

ROOT = Path(__file__).resolve().parents[1]
REGISTRE = ROOT / "docs/FAISABILITE-PRISM-24Q2.md"
METADONNEES = {"46630975.txt", "46631143.txt", "46630978.csv", "46630981.csv", "46631146.csv"}
SERIES = {"REP1M": "REP.1M", "REP300": "REP.300"}


def charger(fichier):
    if fichier.name not in METADONNEES:
        raise ValueError("Lecture limitée aux métadonnées enregistrées.")
    texte = REGISTRE.read_text(encoding="utf8")
    attendu, = re.findall(r"`" + re.escape(fichier.name) + r"` \| `([a-f0-9]{64})`", texte)
    brut = fichier.read_bytes()
    if hashlib.sha256(brut).hexdigest() != attendu:
        raise ValueError("Empreinte de métadonnées incorrecte.")
    return brut.decode("utf-8-sig")


def croiser(panel, catalogue, traitements):
    """Séparer le bloc historique des mesures nouvelles et des exclusions QC."""
    blocs = {"REP.PRIMARY": set(), **{s: set() for s in SERIES.values()}}
    for r in catalogue:
        identifiant = r["IDs"].removeprefix("BRD:")
        if (r["screen"] not in blocs or not identifiant.startswith("BRD-")
                or identifiant in blocs[r["screen"]]):
            raise ValueError("Catalogue ambigu ou série inconnue.")
        blocs[r["screen"]].add(identifiant)
    if not all(blocs.values()) or not panel:
        raise ValueError("Catalogue incomplet.")
    resultat = {"historiques": len(panel & blocs["REP.PRIMARY"])}
    for nom, bloc in SERIES.items():
        ids = {r["broad_id"] for r in traitements
               if r["screen"] == nom and r["perturbation_type"] == "trt_cp"}
        rejetes = {v for v in ids if v.endswith(" - QC Failure")}
        mesures = ids - rejetes
        if mesures != blocs[bloc]:
            raise ValueError("Les deux inventaires ne concordent pas.")
        resultat[nom] = dict(distincts=len(mesures), communs=len(panel & mesures),
                             exclus_qc=len(rejetes))
    return resultat


def compter_origines(lignes, anciens, liens, index, arn):
    if not anciens or {r["screen"] for r in lignes} != set(SERIES):
        raise ValueError("Séries incomplètes.")
    valides = [r["depmap_id"] for r in lignes if re.fullmatch(r"ACH-[0-9]{6}", r["depmap_id"])]
    candidats = set(valides)
    if not candidats:
        raise ValueError("Aucun identifiant exploitable.")
    sans_lien = {m for m in candidats if len(index.get(m, ())) != 1}
    exclus, restants = set(), []
    for famille in composantes(anciens | candidats, liens):
        membres = famille & candidats
        if not membres:
            continue
        if famille & anciens:
            exclus.update(membres)
        elif not membres & sans_lien:
            restants.append(membres)
    return dict(lignes_sans_id=len(lignes) - len(valides), identifiants=len(candidats),
                directs=len(anciens & candidats), indirects=len(exclus - anciens),
                hors_historique_non_resolus=len(candidats - exclus - set().union(*restants)),
                familles_distinctes=len(restants),
                familles_avec_profil=sum(bool(g & arn) for g in restants))


def verifier_axes(lignes, traitements):
    """Contrôler les clés avant de filtrer par série, sans ouvrir la matrice."""
    tailles = {}
    for table_source, cle in ((lignes, "row_id"), (traitements, "profile_id")):
        if {r["screen"] for r in table_source} != set(SERIES):
            raise ValueError("Séries absentes ou inconnues.")
        identifiants = {r[cle] for r in table_source}
        if (len(identifiants) != len(table_source)
                or any(not v or v.strip() in ("", "NA") for v in identifiants)):
            raise ValueError("Clé absente ou ambiguë entre séries.")
        tailles[cle] = len(identifiants)
    return tailles


def verifier_mesures(traitements):
    """Les deux collections doivent viser les mêmes sorties sur des profils distincts."""
    profils = set()
    repetitions = {"PR500A": set(), "PR500B": set()}
    sorties = {nom: set() for nom in repetitions}
    plaques = {nom: set() for nom in repetitions}
    for r in traitements:
        if r["screen"] != "REP1M":
            continue
        lot, profil, rep = r["culture"], r["profile_id"], r["prism_replicate"]
        if (lot not in sorties or profil in profils or profil in ("", "NA")
                or rep in ("", "NA")):
            raise ValueError("Profil de mesure ambigu.")
        profils.add(profil)
        repetitions[lot].add(rep)
        if r["perturbation_type"] == "trt_cp":
            if r["compound_plate"] in ("", "NA"):
                raise ValueError("Plaque inconnue.")
            plaques[lot].add(r["compound_plate"])
            sorties[lot].add(r["broad_id"])
    if (not sorties["PR500A"] or sorties["PR500A"] != sorties["PR500B"]
            or repetitions["PR500A"] & repetitions["PR500B"]):
        raise ValueError("Sorties différentes ou répétitions partagées.")
    return dict(sorties_communes=len(sorties["PR500A"]), profils_distincts=len(profils),
                plaques_communes=len(plaques["PR500A"] & plaques["PR500B"]),
                repetitions_par_collection={k: len(v) for k, v in repetitions.items()})


def partage(lignes, dp7, dp8, liens, index, arn):
    """Étude séparée, REP1M uniquement. Aucun ajustement sur les réponses."""
    if not dp7 or not dp8:
        raise ValueError("Historique incomplet.")
    lignes_vues = set()
    occurrences = Counter()
    lots = {"PR500A": set(), "PR500B": set()}
    pools = {nom: set() for nom in lots}
    controles = {nom: set() for nom in lots}
    for r in lignes:
        if r["screen"] != "REP1M":
            continue
        cle = r["row_id"]
        if cle in ("", "NA") or cle in lignes_vues:
            raise ValueError("Ligne de mesure ambiguë.")
        lignes_vues.add(cle)
        culture = r["culture"]
        if culture not in lots or not r["pool_id"] or r["pool_id"] == "NA":
            raise ValueError("Groupe non identifiable.")
        m = r["depmap_id"]
        if r["pool_id"] == "CTLBC" and re.fullmatch("prism invariant (10|[1-9])", m):
            controles[culture].add(m)
            continue
        if not re.fullmatch(r"ACH-[0-9]{6}", m) or r["pool_id"] == "CTLBC":
            raise ValueError("Identifiant ou témoin non résolu.")
        pools[culture].add(r["pool_id"])
        lots[culture].add(m)
        occurrences[m] += 1
    a, b = lots["PR500A"], lots["PR500B"]
    if not a or not b or pools["PR500A"] & pools["PR500B"]:
        raise ValueError("Collections absentes ou groupes communs.")
    apprentissage = reserve = communs = ambigus = 0
    for famille in composantes(a | b | dp7 | dp8, liens):
        membres = famille & (a | b)
        if famille & a and famille & b:
            communs += 1
            continue
        if any(occurrences[m] > 1 for m in membres):
            ambigus += 1
            continue
        if (famille & dp8 or not membres & arn
                or any(len(index.get(m, ())) != 1 for m in membres)):
            continue
        if famille & a:
            apprentissage += 1
        elif not famille & dp7:
            reserve += 1
    return dict(groupes_a=len(pools["PR500A"]), groupes_b=len(pools["PR500B"]),
                controles_communs=len(controles["PR500A"] & controles["PR500B"]),
                familles_communes=communs, familles_ambigues=ambigus,
                plafond_a=apprentissage, plafond_b=reserve)


def audit(data):
    _, plan = selection(data)
    dp = data / "controle-depmap"
    meta = data / "controle-prism" / "24q2"
    for nom in ("46630975.txt", "46631143.txt"):
        charger(meta / nom)
    def lire(nom):
        return list(csv.DictReader(io.StringIO(charger(meta / nom), newline="")))
    historiques = {}
    for lot in ("DP7", "DP8"):
        brut = (dp / f"liste-{lot}.json").read_bytes()
        if hashlib.sha256(brut).hexdigest() != listes.LISTES[lot]:
            raise ValueError("Liste historique modifiée.")
        historiques[lot] = {m for r in json.loads(brut)["lignes"] for m in r["origine"]}
    anciens = historiques["DP7"] | historiques["DP8"]
    liens, index = relations(table(dp, "liens.tsv"))
    defauts = list(table(dp, "OmicsDefaultModelProfiles.csv"))
    profils = list(table(dp, "OmicsProfiles.csv"))
    arn = profils_rna(defauts, profils)
    lignes = lire("46630978.csv")
    traitements = lire("46631146.csv")
    axes = verifier_axes(lignes, traitements)
    origines = compter_origines(lignes, anciens, liens, index, arn)
    eligibles = listes.correspondances(
        {r["depmap_id"] for r in lignes if r["screen"] == "REP1M"}, defauts, profils,
        listes.charger(dp, "ModelCondition.csv"),
        listes.charger(dp, "OmicsDefaultModelConditionProfiles.csv"))
    repartition = partage(lignes, historiques["DP7"], historiques["DP8"], liens, index,
                          set(eligibles))
    repartition.update(verifier_mesures(traitements))
    sorties = croiser(set(plan[2]), lire("46630981.csv"), traitements)
    return dict(axes=axes, origines=origines, sorties=sorties, rep1m=repartition, passage_lance=False,
                statut="revue requise" if origines["familles_avec_profil"] and
                any(sorties[s]["communs"] for s in SERIES) else "données insuffisantes")


if __name__ == "__main__":
    try:
        rapport = audit(ROOT / "data")
    except FileNotFoundError:
        rapport = missing("métadonnées absentes")
    print(json.dumps(rapport, ensure_ascii=False))
