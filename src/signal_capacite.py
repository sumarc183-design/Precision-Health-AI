"""Passage expérimental des capacités simulées au bras D sur données fictives."""

import math

from src.classement_moteurs_1_2 import InsufficientData
from src.controle_classement_metabolique import rank_with_mechanism
from src.precontrole_moteur_1_3 import ACTIVITIES

# Même seuil que le calcul archivé, sans charger le solveur pour lire un profil.
TOL = 1e-7


def capacity_signal(report, gene):
    """Un axe désigne une capacité orientée, jamais une concentration."""
    if not isinstance(report, dict) or report.get("statut") != "mesurable":
        raise InsufficientData("simulation indisponible")
    target, direction = report.get("reaction"), report.get("sens")
    cut = report.get("contraintes")
    if (not isinstance(gene, str) or not gene.strip() or report.get("gene") != gene
            or not isinstance(target, str) or not target.strip()
            or direction not in ("direct", "inverse") or not isinstance(cut, list)
            or not cut or target in cut
            or any(not isinstance(key, str) or not key.strip() for key in cut)):
        raise InsufficientData("attribution de la réaction ambiguë")
    rows = report.get("profil")
    if not isinstance(rows, list) or len(rows) != len(ACTIVITIES) + 1:
        raise InsufficientData("profil incomplet")
    capacities = {}
    for row in rows:
        if not isinstance(row, dict) or "erreur" in row:
            raise InsufficientData("scénario indisponible")
        pct, value = row.get("activite_pct"), row.get("capacite")
        if (type(pct) is not int or pct not in (100, *ACTIVITIES) or pct in capacities
                or type(value) not in (float, int) or not math.isfinite(value) or value < 0):
            raise InsufficientData("niveau ou capacité invalide")
        capacities[pct] = value
    ordered = [capacities[p] for p in sorted(capacities)]
    if any(a > b + TOL for a, b in zip(ordered, ordered[1:])):
        raise InsufficientData("capacités incompatibles avec des bornes emboîtées")
    if any(capacities[100] - capacities[p] <= TOL for p in ACTIVITIES):
        raise InsufficientData("aucune baisse commune aux six scénarios")
    return {f"capacite/{target}/{direction}": -1}


def rank_from_capacity(candidates, conditions, profiles, report, gene):
    """Le profil des candidates est distinct de la simulation et des vérités."""
    try:
        signal = capacity_signal(report, gene)
        order = rank_with_mechanism(candidates, conditions, signal, profiles)
    except InsufficientData as error:
        return {"statut": "données insuffisantes", "motif": str(error)}
    return {"statut": "classement expérimental", "signal": signal, "ordre": order}
