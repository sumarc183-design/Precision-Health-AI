"""Restitue au moteur 1 les contrôles archivés du 18 décembre, sans solveur."""

import json
from hashlib import sha256
from pathlib import Path

from src.precontrole_moteur_1_3 import CASES

ARCHIVE = Path(__file__).resolve().parents[1] / "data/flux-local/integration-18-decembre"
START = "ce8133a3a8c596af6599810c22e8c68c6124bacac4a30483caef2cb95504b7e4"
END = "5064fd01c2cd8ed4adff6d39c6e64619be4f25cbe9c4865caa41147a0e3db0e9"


def verified(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Empreinte invalide pour {path.name}.")
    return json.loads(raw)


def feedback(directory):
    """Un lot incomplet ne doit transmettre aucun résultat partiel."""
    try:
        meta = verified(directory / "debut.json", START)
        hashes = verified(directory / "fin.json", END)
        if set(hashes) != set(CASES):
            raise ValueError("Liste de témoins incohérente.")
        cases = {}
        for symbol, (gene, reactions, _) in CASES.items():
            row = verified(directory / f"{symbol}.json", hashes[symbol])
            if row["gene"] != gene or set(row["bornes_initiales"]) != set(reactions):
                raise ValueError(f"Correspondance incohérente pour {symbol}.")
            cases[gene] = {
                "symbole": symbol,
                "statut": row["statut"],
                "sens": row["sens"],
                "sens_impossible_pct": row.get("sens_impossible_pct"),
                "uniquement_a_zero": row.get("uniquement_a_zero"),
                "profil": row["courbe"],
            }
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}
    return {"statut": "contrôle technique", "modele_sha256": meta["modele"],
            "hypothese": meta["hypothese"], "cas": cases}


if __name__ == "__main__":
    print(json.dumps(feedback(ARCHIVE), ensure_ascii=False))
