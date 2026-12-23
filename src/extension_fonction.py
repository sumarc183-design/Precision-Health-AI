"""Inventaire local des substitutions mesurées, sans lecture des cas de test."""
import csv
import hashlib
import io
import json
import math
import re
from collections import defaultdict

from src.jeu_evaluation_objectif_b import excluded_genes
from src.precontrole_metabolique import ROOT, verified

FOLDER = ROOT / "data/extension-fonction"
REGISTER = ROOT / "docs/EXTENSION-FONCTION.md"
COMPARATORS = {"C1GALT1C1", "COQ2", "GLE1", "GUCY2C", "HPDL", "PRPS1", "SLC39A14"}
# Fiches examinées manuellement. Domaine CBL décalé de 853 positions.
REVIEWED = {
    "00000716-a-1": ("CBL", "P22681", 853, 514),
    "00001319-a-1": ("KCNQ1", "P51787", 0, 178),
    "00001320-a-1": ("KCNQ1", "P51787", 0, 178),
}
AMINO = dict(zip("Ala Arg Asn Asp Cys Gln Glu Gly His Ile Leu Lys Met Phe Pro Ser Thr Trp Tyr Val".split(),
                 "ARNDCQEGHILKMFPSTWYV", strict=True))


def read(name, scores=False):
    key = ("Scores " if scores else "") + name
    hashes = re.findall(r"^- \[" + re.escape(key) + r"\].*?`([0-9a-f]{64})`",
                        REGISTER.read_text(encoding="utf8"), re.MULTILINE)
    if len(hashes) != 1:
        raise ValueError("Empreinte manquante ou ambiguë")
    raw = (FOLDER / (name + (".csv" if scores else ".json"))).read_bytes()
    if hashlib.sha256(raw).hexdigest() != hashes[0]:
        raise ValueError("Archive modifiée")
    return raw.decode("utf8") if scores else json.loads(raw)


def eligible(meta, name):
    gene, accession, offset, _ = REVIEWED[name]
    license_info = meta["license"]
    target, = meta["targetGenes"]
    sequence = target["targetSequence"]
    if (meta["urn"] != "urn:mavedb:" + name or meta["private"] is not False
            or not meta["publishedDate"] or not meta["primaryPublicationIdentifiers"]
            or meta["metaAnalyzesScoreSetUrns"] or meta.get("dataUsagePolicy")
            or (license_info["shortName"], license_info["version"]) != ("CC0", "1.0")
            or target["mappedHgncName"] != gene or target["uniprotIdFromMappedMetadata"] != accession
            or sequence["taxonomy"]["code"] != 9606 or sequence["sequenceType"] != "protein"):
        raise ValueError("Fiche hors du périmètre examiné")
    offsets = [r["offset"] for r in target["externalIdentifiers"]
               if r["identifier"]["identifier"] == accession]
    if offsets != ([offset] if offset else []) or (not offset and sequence["sequence"][177:178] != "A"):
        raise ValueError("Coordonnées de la cible à revoir")


def measured(text, name, count, sequence):
    """Compter les substitutions simples avec score fini, sans seuil de valeur."""
    _, _, offset, excluded = REVIEWED[name]
    rows = csv.DictReader(io.StringIO(text))
    if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames):
        raise ValueError("En-tête absent ou ambigu")
    seen, changes = set(), set()
    for row in rows:
        key = row["accession"]
        if not key.startswith("urn:mavedb:" + name + "#") or key in seen:
            raise ValueError("Accession inattendue ou dupliquée")
        seen.add(key)
        match = re.fullmatch(r"p\.([A-Z][a-z]{2})([1-9][0-9]*)([A-Z][a-z]{2})", row["hgvs_pro"])
        if not match:
            continue
        ref, pos, alt = match.groups()
        if ref not in AMINO or alt not in AMINO or ref == alt:
            continue
        if int(pos) > len(sequence) or sequence[int(pos) - 1] != AMINO[ref]:
            raise ValueError("Position ou résidu incompatible")
        position = int(pos) + offset
        if position == excluded or row["score"] in ("NA", ""):
            continue
        if math.isfinite(float(row["score"])):
            changes.add((ref, position, alt))
    if len(seen) != count:
        raise ValueError("Nombre de lignes différent de la fiche")
    return changes


def audit():
    manifest = json.loads(verified(ROOT / "docs/sources/locus-non-prepare.json"))
    genes = (set(excluded_genes(manifest)) - {"HBB", "PAH"}) | COMPARATORS
    candidates = {}
    counts = defaultdict(set)
    totals = {}
    for symbol in sorted(genes):
        page = read(symbol)
        if (page["symbol"] != symbol or page["offset"] != 0
                or len(page["scoreSets"]) != page["total"]):
            raise ValueError("Fiche de gène incomplète")
        entries = sorted(item["urn"] for item in page["scoreSets"] if len(item["targetGenes"]) == 1)
        for urn in entries[:3]:
            name = urn.removeprefix("urn:mavedb:")
            meta = read(name)
            if meta["urn"] != urn:
                raise ValueError("Jeu inattendu")
            if name not in REVIEWED:
                continue
            if REVIEWED[name][0] != symbol:
                raise ValueError("Symbole incompatible")
            eligible(meta, name)
            sequence = meta["targetGenes"][0]["targetSequence"]["sequence"]
            changes = measured(read(name, scores=True), name, meta["numVariants"], sequence)
            candidates[name] = len(changes)
            counts[symbol].update(changes)
    if set(candidates) != set(REVIEWED):
        raise ValueError("Inventaire incomplet")
    for gene, changes in counts.items():
        totals[gene] = {"substitutions": len(changes), "positions": len({c[1] for c in changes})}
    return {"genes_examines": len(genes), "par_jeu": candidates, "par_gene": totals,
            "independance_etablie": False}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(), ensure_ascii=False, indent=2))
    except FileNotFoundError:
        print(json.dumps({"statut": "données insuffisantes"}, ensure_ascii=False))
