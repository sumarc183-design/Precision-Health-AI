"""Comparer graphe et capacité d'une réaction distincte de celles contraintes."""

import numpy as np
from scipy.sparse import csc_matrix

from src.classement_moteurs_1_2 import InsufficientData
from src.flux_integration import TOL, interval
from src.moteur3_reference_graphe import Reaction, reachable_metabolites
from src.precontrole_moteur_1_3 import scenarios


def graph_inputs(matrix, bounds):
    """Utilise les mêmes colonnes pour le graphe orienté et le solveur."""
    seeds, reactions = set(), {}
    for j, (rid, (low, high)) in enumerate(bounds.items()):
        col = matrix[:, j]
        left = set(col.indices[col.data < 0].tolist())
        right = set(col.indices[col.data > 0].tolist())
        if not left and not right:
            raise ValueError("Réaction vide.")
        if not left or not right:
            if len(left | right) != 1:
                raise InsufficientData("Échange ambigu.")
            if (right and high > 0) or (left and low < 0):
                seeds.update(left | right)
        elif high > 0:
            reactions[rid] = Reaction(rid, left, right, reversible=low < 0)
        elif low < 0:
            reactions[rid] = Reaction(rid, right, left)
    return reactions, seeds


def downstream(stoich, bounds, rules, gene, target, *, established_loss, reverse=False):
    """La colonne j correspond à la j-ième entrée de bounds, comme dans flux_integration."""
    try:
        changes = scenarios(gene, rules, bounds, established_loss=established_loss)
        cut = changes["bornes_initiales"]
        if target in cut:
            raise ValueError("La réaction observée est directement contrainte.")
        if target not in bounds or type(reverse) is not bool:
            raise InsufficientData("Réaction ou sens absent.")
        matrix = csc_matrix(stoich, dtype=float, copy=True)
        matrix.sum_duplicates()
        matrix.eliminate_zeros()
        original = np.asarray(list(bounds.values()), dtype=float)
        if (matrix.shape[1] != len(bounds) or original.shape != (len(bounds), 2)
                or not np.isfinite(matrix.data).all() or not np.isfinite(original).all()
                or (original[:, 0] > original[:, 1]).any()):
            raise ValueError("Matrice ou bornes incohérentes.")
        reactions, seeds = graph_inputs(matrix, bounds)
        if target not in reactions or not seeds or not set(cut) <= reactions.keys():
            raise InsufficientData("Réaction interne ou entrée indisponible.")
        low, high = bounds[target]
        if (reverse and low >= 0) or (not reverse and high <= 0):
            raise InsufficientData("Sens indisponible.")
    except InsufficientData:
        return {"statut": "données insuffisantes"}

    reaction = reactions[target]
    substrates = reaction.products if reverse and high > 0 else reaction.substrates
    pool = list(reactions.values())
    accessible = substrates <= reachable_metabolites(pool, seeds)
    after_cut = substrates <= reachable_metabolites(pool, seeds, blocked=cut)
    columns = {rid: j for j, rid in enumerate(bounds)}
    profile = []
    for step in [{"activite_pct": 100, "bornes": {}}] + changes["scenarios"]:
        limits = original.copy()
        for rid, pair in step["bornes"].items():
            limits[columns[rid]] = pair
        span = interval(matrix, limits, columns[target])
        pct = step["activite_pct"]
        row = {"activite_pct": pct, "graphe_accessible": after_cut if pct == 0 else accessible}
        if "erreur" in span:
            row.update(span)
        else:
            row["capacite"] = max(0.0, -span["minimum"] if reverse else span["maximum"])
        profile.append(row)

    report = {"gene": gene, "reaction": target, "sens": "inverse" if reverse else "direct",
              "contraintes": sorted(cut), "profil": profile}
    if any("erreur" in row for row in profile):
        return dict(report, statut="non mesurable")
    initial = profile[0]["capacite"]
    if initial <= TOL or not accessible:
        return dict(report, statut="non informatif")
    return dict(report, statut="mesurable", perte_graphe=not after_cut,
                perte_flux=profile[1]["capacite"] <= TOL,
                baisse_relative_a_zero=1 - profile[1]["capacite"] / initial)
