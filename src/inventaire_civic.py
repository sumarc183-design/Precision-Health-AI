"""Comptages agrégés CIViC, sans identifiant de cas ni réponse individuelle."""

import hashlib
import json
from pathlib import Path

REQUETE = (
    "{ a: evidenceItems(status: ACCEPTED, evidenceType: PREDICTIVE, "
    "evidenceLevel: A, first: 1) { totalCount } "
    "b: evidenceItems(status: ACCEPTED, evidenceType: PREDICTIVE, "
    "evidenceLevel: B, first: 1) { totalCount } }"
)
SHA256 = "de02a93ca724273cbae764830f286626c93bc4b1e6c30f4b171a296d477ef3f4"


def compter(raw):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Empreinte CIViC différente.")
    data = json.loads(raw)["data"]
    return {"fiches_A": data["a"]["totalCount"], "fiches_B": data["b"]["totalCount"],
            "cas_independants": "données insuffisantes"}


def inventaire(dossier):
    try:
        return compter((dossier / (SHA256 + ".json")).read_bytes())
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}


if __name__ == "__main__":
    print(json.dumps(inventaire(Path("data/controle-civic")), ensure_ascii=False))
