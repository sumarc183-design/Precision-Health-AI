"""Présélection hors ligne, sans cible attendue ni lecture du tirage."""
import json

from src.check_annotation_demo import abstention
from src.classement_moteurs_1_2 import InsufficientData
from src.recouvrement_pah import DATA, FILES, publications, verified
from src.sources_candidats_ot import FOLDER, TARGETS, describe

METADATA = {
    "HBB": ("HGNC:4827", "3d40311836611f3e39682c47875978afc1e429f10ef78d094e508e3fcb2c36c2"),
    "PAH": ("HGNC:8582", "52d0d956d9caf0b8cd12316f6b80897204214e7672fba460504c3c90dec76e96"),
}


def published_count(payload, symbol):
    if (not isinstance(payload, dict) or payload.get("symbol") != symbol
            or payload.get("hgncId") != METADATA[symbol][0]):
        raise ValueError("Identité MaveDB incompatible")
    count, datasets = payload.get("total"), payload.get("scoreSets")
    if (type(count) is not int or count < 0 or not isinstance(datasets, list)
            or type(payload.get("offset")) is not int or payload["offset"] != 0
            or count != len(datasets)):
        raise InsufficientData("métadonnées MaveDB incomplètes")
    return count


def pathways(payload, symbol):
    candidates = describe(payload, symbol)["candidates"]
    rows = payload["data"]["target"]["associatedDiseases"]["rows"]
    if len(candidates) != 20:
        raise InsufficientData("vingt candidates requises")
    matches = []
    for candidate, row in zip(candidates, rows, strict=True):
        if any(s["id"] == "reactome" and s["score"] > 0 for s in row["datasourceScores"]):
            matches.append(candidate)
    return {
        "candidates": len(candidates), "reactome": len(matches),
        "rangs_reactome": [m["rang"] for m in matches],
        "dont_uniprot": sum(m["uniprot"] for m in matches),
        "dont_eva": sum(m["eva"] for m in matches),
    }


def check_publication():
    notice = verified(DATA / "controle-fonction/19036622.json",
                      "7b34ba25a17efcb809a180b891aab6be042e491d0bbea31675c9fc19015d471c")
    pmid = "19036622"
    result = notice["result"]
    if result["uids"] != [pmid] or result[pmid]["uid"] != pmid:
        raise ValueError("Notice PubMed inattendue")
    files = ("controle-pah/P00439.json", "clinvar-577.json", "controle-pah/elink-577.json")
    uniprot, clinvar = publications(*(verified(DATA / name, FILES[name]) for name in files))
    if not uniprot or not clinvar:
        return abstention("références indisponibles")
    return {"pmid": pmid, "cite_uniprot": pmid in uniprot,
            "lie_clinvar": pmid in clinvar, "independance_etablie": False}


def audit():
    results = {}
    for symbol, (_, digest) in METADATA.items():
        try:
            meta = verified(FOLDER.parent / "controle-fonction" / f"{symbol}.json", digest)
            ot = verified(FOLDER / f"{symbol.lower()}.json", TARGETS[symbol][1])
            count = published_count(meta, symbol)
            results[symbol] = {
                "jeux_mavedb": count, **pathways(ot, symbol),
                "statut": "revue manuelle requise" if count else "données insuffisantes",
                "independance_etablie": False,
            }
        except (FileNotFoundError, InsufficientData):
            results[symbol] = abstention("réponses incomplètes")
    try:
        results["PAH"]["publication"] = check_publication()
    except FileNotFoundError:
        results["PAH"]["publication"] = abstention("notice ou références absentes")
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
