"""Audit des références de développement, sans lecture des scores MaveDB ni du tirage."""

import hashlib
import json
import re
from itertools import combinations

from src.barriere_abstention import MANIFEST, MANIFEST_SHA256
from src.extension_fonction import FOLDER, REVIEWED, ROOT, eligible, read
from src.reponse_lignees import missing

REGISTRE = ROOT / "docs/PROVENANCE-FONCTION.md"
TEMOINS = {"CBL": ("4825177", "VCV004825177.1", "S514A"),
           "KCNQ1": ("3113", "VCV000003113.3", "A178P")}


def archive(chemin, attendu=None):
    if attendu is None:
        texte = REGISTRE.read_text(encoding="utf8")
        attendu, = re.findall(r"`" + re.escape(chemin.name) + r"` \| `([a-f0-9]{64})`", texte)
    brut = chemin.read_bytes()
    if hashlib.sha256(brut).hexdigest() != attendu:
        raise ValueError("Empreinte invalide.")
    return json.loads(brut)


def pmids(valeurs):
    if isinstance(valeurs, (str, bytes)):
        raise ValueError("Liste de PMID attendue.")
    resultat = set(valeurs)
    if any(not isinstance(p, str) or not re.fullmatch(r"[1-9][0-9]*", p) for p in resultat):
        raise ValueError("Identifiant PubMed invalide.")
    return resultat


def liens(document, uid):
    groupe, = document["linksets"]
    if (document["header"] != {"type": "elink", "version": "0.3"}
            or groupe["dbfrom"] != "clinvar" or groupe["ids"] != [uid]
            or "error" in groupe or "error" in document):
        raise ValueError("Réponse ELink incompatible.")
    if "linksetdbs" not in groupe:
        return set()
    source, = groupe["linksetdbs"]
    if source["dbto"] != "pubmed" or source["linkname"] != "clinvar_pubmed":
        raise ValueError("Liens inattendus.")
    return pmids(source["links"])


def citations(fiche, accession, changement):
    if fiche["primaryAccession"] != accession:
        raise ValueError("Accession UniProt incompatible.")
    gene, exactes, trouves = set(), set(), set()
    for f in fiche["features"]:
        if f["type"] != "Natural variant":
            continue
        refs = pmids(e["id"] for e in f.get("evidences", []) if e["source"] == "PubMed")
        gene.update(refs)
        seq = f.get("alternativeSequence", {})
        pos = int(changement[1:-1])
        if (all(f["location"][c].get("value") == pos for c in ("start", "end"))
                and seq.get("originalSequence") == changement[0]
                and seq.get("alternativeSequences") == [changement[-1]]):
            exactes.update(refs)
            trouves.add(accession + "#" + f["featureId"])
    return gene, exactes, trouves


def intersection(a, b):
    """Une comparaison sans références de part et d'autre reste indéterminée."""
    return len(a & b) if a and b else None


def temoins(gene, accession, loci):
    uid, version, changement = TEMOINS[gene]
    entree = loci["tire-" + uid]

    def historique(cle):
        nom, empreinte, *_ = entree["reponses"][cle]
        return archive(ROOT / "data" / nom, empreinte)

    clinique = historique("clinvar")["result"][uid]
    cible = historique("opentargets")["data"]["target"]
    if (clinique["accession_version"] != version or clinique["gene_sort"] != gene
            or changement not in clinique["protein_change"].split(", ")
            or cible["approvedSymbol"] != gene or cible["id"] != entree["gene_ensembl"]):
        raise ValueError("Mauvais témoin de développement.")
    variant, = clinique["variation_set"]
    ids = {x["db_id"] for x in variant["variation_xrefs"] if x["db_source"] == "UniProtKB"}
    tous, exacts, trouves = citations(archive(FOLDER / (accession + ".json")), accession, changement)
    if ids and ids != trouves:
        raise ValueError("Correspondance UniProt non vérifiée.")
    cv = liens(archive(FOLDER / ("elink-" + uid + ".json")), uid)
    lignes = cible["associatedDiseases"]["rows"]
    return dict(pmids_uniprot_gene=len(tous), annotations_exactes=len(trouves),
                pmids_uniprot_variant=len(exacts), pmids_clinvar=len(cv),
                communs_variant_clinvar=intersection(exacts, cv),
                pmids_communs=sorted(exacts & cv) if exacts and cv else None,
                associations_ot=len(lignes)), tous, exacts, cv


def audit():
    loci = archive(MANIFEST, MANIFEST_SHA256)["loci"]
    sources, fiches, resultats, partage = {}, {}, {}, []
    for nom, (gene, accession, _, _) in REVIEWED.items():
        meta = read(nom)
        eligible(meta, nom)
        if gene not in sources:
            sources[gene] = temoins(gene, accession, loci)
        _, tous, exacts, cv = sources[gene]
        refs = meta["primaryPublicationIdentifiers"]
        pub = pmids(r["identifier"] for r in refs if r["dbName"] == "PubMed")
        doi = {r["doi"].strip().lower() for r in refs if r.get("doi")}
        orcid = {r["orcidId"] for r in meta["contributors"] if r.get("orcidId")}
        fiches[nom] = (pub, doi, orcid)
        resultats[nom] = dict(gene=gene, pmids=len(pub), contributeurs_identifies=len(orcid),
                              communs_uniprot_gene=intersection(pub, tous),
                              communs_uniprot_variant=intersection(pub, exacts),
                              communs_clinvar=intersection(pub, cv))
    for a, b in combinations(fiches, 2):
        communs = [intersection(x, y) for x, y in zip(fiches[a], fiches[b])]
        partage.append(dict(jeux=[a, b], pmids=communs[0], doi=communs[1], orcid=communs[2]))
    return dict(statut="données insuffisantes", independance_etablie=False,
                temoins={k: v[0] for k, v in sources.items()}, jeux=resultats, partage=partage,
                lacunes=["cohortes", "organismes primaires", "publications Open Targets"])


if __name__ == "__main__":
    try:
        rapport = audit()
    except FileNotFoundError:
        rapport = missing("archive absente")
    print(json.dumps(rapport, ensure_ascii=False))
