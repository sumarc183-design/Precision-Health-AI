"""Relevé hors ligne des contributions aux vingt premières associations de HBB et PAH."""

import json
from hashlib import sha256
from pathlib import Path

from src.check_annotation_demo import valid_score
from src.classement_moteurs_1_2 import InsufficientData
from src.collecte_objectif_b import candidate_rows

FOLDER = Path(__file__).resolve().parents[1] / "data/controle-sources-ot"
TARGETS = {
    "HBB": ("ENSG00000244734", "18cf461c43387e156097d1c33577de034d18e66f8eb210a74b11fe5d4a6c0465"),
    "PAH": ("ENSG00000171759", "44856f8dc6f1e363cae282d16e1ca037aae2fcba8f75f79e4aacae183669bf38"),
}


def describe(payload, symbol):
    gene, _ = TARGETS[symbol]
    candidates = candidate_rows(payload, gene)
    target = payload["data"]["target"]
    if target.get("approvedSymbol") != symbol:
        raise ValueError("Symbole Open Targets inattendu.")
    rows = target["associatedDiseases"]["rows"]
    result = []
    for rank, (candidate, row) in enumerate(zip(candidates, rows, strict=True), 1):
        sources = row.get("datasourceScores")
        if not isinstance(sources, list) or not sources:
            raise InsufficientData("Sources absentes.")
        values = {}
        for item in sources:
            key = item.get("id") if isinstance(item, dict) else None
            if not isinstance(key, str) or not key.strip() or not valid_score(item.get("score")):
                raise InsufficientData("Source incomplète.")
            if key in values:
                raise ValueError("Source répétée pour une même association.")
            values[key] = item["score"]
        result.append({
            "rang": rank, "id": candidate["id"],
            "uniprot": any(values.get(k, 0) > 0 for k in ("uniprot_variants", "uniprot_literature")),
            "eva": values.get("eva", 0) > 0,
        })
    return {
        "effectif": len(result),
        "uniprot": sum(r["uniprot"] for r in result),
        "eva": sum(r["eva"] for r in result),
        "les_deux": sum(r["uniprot"] and r["eva"] for r in result),
        "aucune_des_deux": sum(not r["uniprot"] and not r["eva"] for r in result),
        "candidates": result,
    }


def audit():
    verified = {}
    for symbol, (_, digest) in TARGETS.items():
        raw = (FOLDER / f"{symbol.lower()}.json").read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Empreinte invalide pour {symbol}.")
        verified[symbol] = raw
    return {symbol: describe(json.loads(raw), symbol) for symbol, raw in verified.items()}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(), ensure_ascii=False, indent=2))
    except (FileNotFoundError, InsufficientData):
        print(json.dumps({"statut": "données insuffisantes"}, ensure_ascii=False))
