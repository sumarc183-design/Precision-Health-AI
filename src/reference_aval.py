"""Références prospectives sur réseau fictif, sans optimisation ni lecture du test."""

import numpy as np
from scipy.sparse import csc_matrix

from src.classement_moteurs_1_2 import InsufficientData
from src.flux_aval import graph_inputs
from src.flux_integration import TOL
from src.moteur3_reference_graphe import reachable_metabolites
from src.precontrole_moteur_1_3 import scenarios


def local_ceiling(rows, limits, target, direction):
    """Majore le flux orienté par chaque bilan touché, indépendamment des autres."""
    ceiling = limits[target, 1] if direction == 1 else -limits[target, 0]
    for row in rows:
        j = row.indices
        values = row.data
        is_target = j == target
        coefficient = direction * values[is_target].item()
        # Si la cible consomme, sommer les apports maximaux des autres
        # colonnes. Si elle produit, sommer leurs capacités d'évacuation.
        others = j[~is_target]
        weights = -values[~is_target] / coefficient
        possible = np.maximum(weights * limits[others, 0], weights * limits[others, 1])
        ceiling = min(ceiling, float(possible.sum()))
    return float(ceiling)


def reference_profile(stoich, bounds, rules, gene, target, *, established_loss, reverse=False):
    """Les colonnes suivent l'ordre de bounds. La cible reste intacte dans le bilan."""
    try:
        changes = scenarios(gene, rules, bounds, established_loss=established_loss)
        cut = set(changes["bornes_initiales"])
        if target in cut:
            raise ValueError("La réaction observée est directement contrainte.")
        if target not in bounds or type(reverse) is not bool:
            raise InsufficientData("Cible ou sens absent.")
        matrix = csc_matrix(stoich, dtype=float, copy=True)
        matrix.sum_duplicates()
        matrix.eliminate_zeros()
        limits = np.asarray(list(bounds.values()), dtype=float)
        if (matrix.shape[1] != len(bounds) or limits.shape != (len(bounds), 2)
                or not np.isfinite(matrix.data).all() or not np.isfinite(limits).all()
                or (limits[:, 0] > limits[:, 1]).any()):
            raise ValueError("Matrice ou bornes incohérentes.")
        if (limits[:, 0] > 0).any() or (limits[:, 1] < 0).any():
            raise InsufficientData("Flux obligatoire hors périmètre.")
        reactions, seeds = graph_inputs(matrix, bounds)
        if not seeds or not (cut | {target}) <= reactions.keys():
            raise InsufficientData("Entrée ou réaction interne absente.")
        low, high = bounds[target]
        if (reverse and low >= 0) or (not reverse and high <= 0):
            raise InsufficientData("Sens indisponible.")
    except InsufficientData:
        return {"statut": "données insuffisantes"}

    positions = {rid: j for j, rid in enumerate(bounds)}
    column = positions[target]
    direction = -1 if reverse else 1
    observed = matrix[:, column]
    substrates = set(observed.indices[observed.data * direction < 0])
    rows = matrix[observed.indices, :].tocsr()
    pool = [reaction for rid, reaction in reactions.items() if rid != target]
    intact = substrates <= reachable_metabolites(pool, seeds)
    blocked = substrates <= reachable_metabolites(pool, seeds, blocked=cut)
    profile = []
    for step in [{"activite_pct": 100, "bornes": {}}] + changes["scenarios"]:
        changed = limits.copy()
        for rid, pair in step["bornes"].items():
            changed[positions[rid]] = pair
        pct = step["activite_pct"]
        profile.append({
            "activite_pct": pct,
            "acces_sans_cible": blocked if pct == 0 else intact,
            "plafond_local": local_ceiling(rows, changed, column, direction),
        })
    return {
        "statut": "références calculées",
        "profil": profile,
        "perte_graphe": not blocked if intact else None,
        "plafond_nul_apres_coupure": (
            profile[1]["plafond_local"] <= TOL if profile[0]["plafond_local"] > TOL else None
        ),
    }
