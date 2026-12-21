"""Vérifie si le tri D diffère d'une règle sans solveur à axe fixé."""

import json
from itertools import permutations, product

from src.classement_moteurs_1_2 import rank_combined
from src.comparaison_aval import demo
from src.signal_capacite import rank_from_capacity

AXIS = "capacite/observee/direct"
ITEMS = ("DEMO:1", "DEMO:2", "DEMO:3")


def fixed_order(base, profiles):
    """Partition stable de C, sans accès à la simulation ou à la vérité."""
    signs = [profiles.get(item, {}).get(AXIS) for item in base]
    if not all(type(sign) is int and sign in (-1, 1) for sign in signs):
        return None
    return [item for sign in (-1, 1) for item in base if profiles[item][AXIS] == sign]


def audit():
    networks = demo()["cas"]
    counts = {
        name: dict(configurations=0, comparables=0, ordres_differents=0,
                   d_modifie_c=0, abstentions_d_seul=0, abstentions_fixe_seul=0,
                   abstentions_communes=0)
        for name in networks
    }
    for candidates in permutations(ITEMS):
        for present in product((False, True), repeat=len(ITEMS)):
            conditions = [item for item, keep in zip(ITEMS, present) if keep]
            base = rank_combined(candidates, conditions)
            for signs in product((-1, 1, None), repeat=len(ITEMS)):
                profiles = {item: {AXIS: sign} for item, sign in zip(ITEMS, signs)
                            if sign is not None}
                fixed = fixed_order(base, profiles)
                for name, simulation in networks.items():
                    row = counts[name]
                    row["configurations"] += 1
                    result = rank_from_capacity(candidates, conditions, profiles, simulation, "X")
                    order = result.get("ordre")
                    if order is None:
                        if result.get("statut") != "données insuffisantes":
                            raise ValueError("Sortie D inattendue.")
                        row["abstentions_communes" if fixed is None else "abstentions_d_seul"] += 1
                    elif fixed is None:
                        row["abstentions_fixe_seul"] += 1
                    else:
                        row["comparables"] += 1
                        row["ordres_differents"] += order != fixed
                        row["d_modifie_c"] += order != base
    return {"origine": "développement synthétique", "axe": AXIS, "reseaux": counts}


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
