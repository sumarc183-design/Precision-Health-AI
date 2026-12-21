"""Comparaison de développement sur réseaux fictifs, sans accès aux jeux scellés."""

import json
import math

from src.flux_aval import downstream
from src.flux_integration import TOL
from src.precontrole_moteur_1_3 import ACTIVITIES
from src.reference_aval import reference_profile


def compare(stoich, bounds, rules, gene, target, *, established_loss, reverse=False):
    """Calculer chaque profil une fois, avec exactement les mêmes entrées."""
    args = (stoich, bounds, rules, gene, target)
    options = dict(established_loss=established_loss, reverse=reverse)
    reference = reference_profile(*args, **options)
    if reference["statut"] == "données insuffisantes":
        return reference
    result = downstream(*args, **options)
    if result["statut"] == "données insuffisantes":
        return result
    rows = []
    for pct, ref, flux in zip((100, *ACTIVITIES), reference["profil"], result["profil"], strict=True):
        if pct != ref["activite_pct"] or pct != flux["activite_pct"]:
            raise ValueError("Scénarios d’activité désalignés.")
        ceiling = ref["plafond_local"]
        if not math.isfinite(ceiling) or ceiling < 0:
            raise ValueError("Plafond local invalide.")
        if "erreur" not in flux:
            capacity = flux["capacite"]
            if not math.isfinite(capacity) or capacity < 0 or capacity > ceiling + TOL:
                raise ValueError("Capacité incompatible avec le bilan local.")
        rows.append({**ref, **flux})
    report = {**result, "profil": rows, "perte_graphe_sans_cible": reference["perte_graphe"],
              "plafond_nul_apres_coupure": reference["plafond_nul_apres_coupure"]}
    if result["statut"] == "mesurable" and reference["perte_graphe"] is None:
        report["statut"] = "non informatif"
    return report


def demo():
    """A → B → C. Une entrée de C permet à la réaction observée de tourner à rebours."""
    cases = {}
    for name, bypass, dead_end in (("sans_secours", 0, False), ("partiel", 2, False),
                                   ("complet", 10, False), ("sans_sortie", 2, True)):
        matrix = [[1, -1, -1, 0, 0, 0],
                  [0, 1, 1, -1, 0, 0],
                  [0, 0, 0, 1, 1, -1]]
        if dead_end:
            matrix.append([0, 0, 1, 0, 0, 0])
        bounds = {"entree_A": (0, 10), "principale": (0, 8), "secours": (0, bypass),
                  "observee": (-10, 10), "entree_C": (0, 10), "sortie_C": (0, 10)}
        cases[name] = compare(matrix, bounds, {"principale": "X"}, "X", "observee",
                              established_loss=True)
    return {"origine": "réseaux synthétiques", "cas": cases}


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, allow_nan=False, indent=2))
