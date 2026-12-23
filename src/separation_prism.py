"""Audit structurel de HTS. Aucun accès aux matrices de mesures."""

import json
from collections import defaultdict
from pathlib import Path

from src.origines_prism import profils_rna, relations, table
from src.recouvrement_prism import lire, par_serie
from src.reponse_lignees import missing


def composantes(modeles, liens):
    """Conserver les chemins indirects passant par des lignées hors panel."""
    adj = defaultdict(set)
    for a, b in liens:
        adj[a].add(b)
        adj[b].add(a)
    restants = set(modeles)
    while restants:
        pile = [next(iter(restants))]
        vus = set()
        while pile:
            cle = pile.pop()
            if cle not in vus:
                vus.add(cle)
                pile.extend(adj[cle] - vus)
        yield restants & vus
        restants -= vus


def ponts(lots, retenus, liens):
    """Simulation d'exclusion exhaustive, sans sélectionner un jeu de test."""
    if not retenus or not retenus <= lots.keys():
        return missing("affectations incomplètes")
    par_pool = defaultdict(set)
    for pool, detection in lots.values():
        if not pool or not detection or "NA" in (pool, detection):
            return missing("lot inconnu")
        par_pool[pool].add(detection)
    if any(len(v) != 1 for v in par_pool.values()):
        return missing("groupe de mesure partagé")
    groupes = defaultdict(set)
    ponts_origine = 0
    exclus = 0
    for famille in composantes(lots, liens):
        detections = {lots[m][1] for m in famille}
        eligibles = famille & retenus
        if len(detections) > 1:
            ponts_origine += 1
            exclus += len(eligibles)
        elif eligibles:
            groupes[next(iter(detections))].add(min(eligibles))
    return {"origines_sur_plusieurs_lots": ponts_origine,
            "modeles_eligibles_concernes": exclus,
            "origines_restantes_par_lot": {k: len(v) for k, v in sorted(groupes.items())},
            "independance": "données insuffisantes"}


def audit(data):
    pr, dp = data / "controle-prism", data / "controle-depmap"
    try:
        lignes, groupes, traitements = [
            list(lire(pr, f"primary-screen-{s}.csv"))
            for s in ("cell-line-info", "pooling-info", "replicate-collapsed-treatment-info")
        ]
        hts = par_serie(lignes, groupes, traitements)["HTS"]
        rna = profils_rna(table(dp, "OmicsDefaultModelProfiles.csv"), table(dp, "OmicsProfiles.csv"))
        liens, index = relations(table(dp, "liens.tsv"))
    except FileNotFoundError:
        return missing("métadonnées absentes")
    noms = {r["row_name"]: r["depmap_id"] for r in lignes}
    controles = {nom for nom in noms if nom.startswith("CONTROL")}
    lots = {}
    controles_hts = set()
    for g in groupes:
        if g["screen_id"] != "HTS":
            continue
        nom = g["row_name"]
        if nom in controles:
            controles_hts.add(nom)
        modele = noms[nom]
        if modele in hts and g["passed_str_profiling"] == "TRUE":
            lot = g["pool_id"], g["detection_pool"]
            if lots.setdefault(modele, lot) != lot:
                raise ValueError("Affectation HTS ambiguë.")
    if lots.keys() != hts:
        return missing("lignées sans lot")
    retenus = {m for m in hts & rna if len(index[m]) == 1}
    return {**ponts(lots, retenus, liens), "codes_controles": len(controles),
            "codes_rattaches_hts": len(controles_hts)}


if __name__ == "__main__":
    print(json.dumps(audit(Path("data")), ensure_ascii=False))
