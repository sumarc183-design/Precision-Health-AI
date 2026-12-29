"""Contrôle de méthode sur identifiants fictifs. Aucun raccord au passage unique."""

from src.classement_moteurs_1_2 import (
    InsufficientData, rank_combined, reciprocal_rank,
)


def fixed_order_on_axis(base, profiles, axis):
    """Partition stable de C, sans accès à la simulation ou à la vérité."""
    if not isinstance(profiles, dict) or not all(isinstance(profiles.get(i), dict) for i in base):
        return None
    signs = [profiles[item].get(axis) for item in base]
    if not all(type(sign) is int and sign in (-1, 1) for sign in signs):
        return None
    return [item for sign in (-1, 1) for item in base if profiles[item][axis] == sign]


def rank_with_mechanism(candidates, conditions, consequences, profiles):
    """Priorité aux profils concordants. L'ordre C départage les égalités.

    Les directions sont celles que les scénarios d'activité jugent stables.
    Une direction absente ou indéterminée ne doit pas compter comme un accord.
    Aucun nom de maladie attendue ni rang de vérité ne sert au classement.
    """
    if not candidates or len(candidates) != len(set(candidates)):
        raise InsufficientData("Liste absente ou ambiguë.")
    if not consequences or not profiles:
        raise InsufficientData("données insuffisantes")
    common = set(consequences)
    for candidate in candidates:
        common.intersection_update(profiles.get(candidate) or {})
    signals = []
    for key in sorted(common):
        values = [consequences[key], *(profiles[c][key] for c in candidates)]
        if all(type(value) is int and value in (-1, 1) for value in values):
            signals.append(key)
    if not signals:
        raise InsufficientData("données insuffisantes")
    base = rank_combined(candidates, conditions)
    matches = {
        candidate: sum(profiles[candidate][s] == consequences[s] for s in signals)
        for candidate in candidates
    }
    return sorted(base, key=matches.get, reverse=True)


def control_differences(candidates, conditions, consequences, profiles, truth):
    """Le contrôle ne consulte la cible qu'une fois les classements établis."""
    combined = rank_combined(candidates, conditions)
    augmented = rank_with_mechanism(candidates, conditions, consequences, profiles)
    score = reciprocal_rank(augmented, truth)
    return {
        "D-C": score - reciprocal_rank(combined, truth),
        "D-B": score - reciprocal_rank(candidates, truth),
    }
