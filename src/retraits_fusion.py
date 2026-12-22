"""Retirer un champ à la fois dans les rapports de développement."""
import json
from copy import deepcopy

from src.fusion_preuves import development_reports, fuse


def withdrawals(report):
    for key, value in report.items():
        if isinstance(value, dict) and value:
            for path, replacement in withdrawals(value):
                yield (key, *path), {**report, key: replacement}
        else:
            # Les contributions constituent un groupe, même si la liste est longue.
            yield (key,), {k: v for k, v in report.items() if k != key}


def audit(gene, report):
    baseline = fuse(gene, report)
    if any(baseline.get(k, {}).get("statut") in (None, "données insuffisantes")
           for k in ("m1", "m2")):
        return {"statut": "données insuffisantes", "motif": "témoin M1/M2 incomplet"}
    groups = {"jointure": [], "m1": [], "m2": [], "sans_effet_sur_statut": []}
    for path, reduced in withdrawals(deepcopy(report)):
        result = fuse(gene, reduced)
        field = ".".join(path)
        if "m1" not in result:
            groups["jointure"].append(field)
            continue
        affected = [k for k in ("m1", "m2") if result[k]["statut"] != baseline[k]["statut"]]
        for group in affected or ["sans_effet_sur_statut"]:
            groups[group].append(field)
    return {"statut": "retraits de développement", "gene": gene, "champs": groups}


if __name__ == "__main__":
    print(json.dumps([audit(g, r) for g, r in development_reports()], ensure_ascii=False))
