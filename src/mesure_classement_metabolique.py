"""Comparaison descriptive de développement. Aucune lecture du tirage scellé."""

from collections import Counter
from statistics import mean

from src.controle_classement_metabolique import fixed_order_on_axis
from src.classement_moteurs_1_2 import InsufficientData, paired_difference, reciprocal_rank
from src.mesure_objectif_b import ARMS, rank_case, usable_cases
from src.signal_capacite import rank_from_capacity


def describe(cases, reports, profiles, *, fixed_axis=None):
    """Un profil candidat commun, un rapport par couple, un seul couple par gène."""
    if fixed_axis is not None:
        parts = fixed_axis.split("/") if isinstance(fixed_axis, str) else []
        if (len(parts) != 3 or parts[0] != "capacite" or not parts[1].strip()
                or parts[2] not in ("direct", "inverse")):
            raise InsufficientData("Axe de référence invalide.")
    shared, fixed_scores, only_fixed = [], [], []
    both_missing = only_d = changes = 0
    pairs = usable_cases(cases, reports)
    scores = {arm: [] for arm in (*ARMS, "D")}
    excluded = []
    reasons = Counter()
    for case, report in pairs:
        candidates = [row["id"] for row in report["candidates"]]
        rankings = rank_case(candidates, report["conditions"])
        fixed = fixed_order_on_axis(rankings["C"], profiles, fixed_axis) if fixed_axis else None
        simulation = report.get("simulation")
        if fixed_axis and isinstance(simulation, dict) and "reaction" in simulation:
            observed = f"capacite/{simulation['reaction']}/{simulation.get('sens')}"
            if observed != fixed_axis:
                raise InsufficientData("Axe simulé différent de la référence fixée.")
        if not isinstance(simulation, dict) or simulation.get("variant") != report["variant"]:
            outcome = {"motif": "simulation absente ou variant différent"}
        else:
            outcome = rank_from_capacity(candidates, report["conditions"], profiles,
                                         simulation, report["gene"])
        # La vérité sert uniquement à noter les ordres déjà établis.
        def score(order):
            return max(reciprocal_rank(order, truth) for truth in case["verite"])

        if "ordre" not in outcome:
            if fixed is None:
                both_missing += 1
            else:
                only_fixed.append(score(fixed) - score(rankings["C"]))
            reasons[outcome["motif"]] += 1
            excluded.append(score(rankings["C"]))
            continue
        rankings["D"] = outcome["ordre"]
        if sorted(rankings["D"]) != sorted(candidates):
            raise ValueError("Le bras D a changé les candidates.")
        if fixed is None:
            only_d += 1
        else:
            shared.append(score(rankings["D"]))
            fixed_scores.append(score(fixed))
            changes += rankings["D"] != fixed
        for arm, order in rankings.items():
            scores[arm].append(score(order))
    count = len(scores["D"])
    differences = [d - c for d, c in zip(scores["D"], scores["C"], strict=True)]
    return {
        "comparaison_fixe": None if fixed_axis is None else {
            "axe": fixed_axis, "comparables": len(shared), "ordres_differents": changes,
            "D-fixe": paired_difference(shared, fixed_scores) if len(shared) >= 2 else None,
            "d_seul": only_d, "fixe_seule": len(only_fixed),
            "abstentions_communes": both_missing,
            "fixe_face_a_c_sur_abstentions_d": {
                "ameliorations": sum(x > 0 for x in only_fixed),
                "degradations": sum(x < 0 for x in only_fixed),
                "egalites": only_fixed.count(0),
            },
        },
        "statut": "descriptif" if count >= 2 else "non mesurable",
        "cas": len(cases), "sans_comparateur_c": len(cases) - len(pairs),
        "comparables": count, "couverture": count / len(cases) if cases else None,
        "abstentions_d_sur_c": dict(reasons),
        "mrr_c_sur_abstentions_d": mean(excluded) if excluded else None,
        "mrr_apparies": {arm: mean(values) if values else None for arm, values in scores.items()},
        "ameliorations": sum(x > 0 for x in differences),
        "degradations": sum(x < 0 for x in differences),
        "egalites": differences.count(0),
        "D-C": paired_difference(scores["D"], scores["C"]) if count >= 2 else None,
        "D-B": paired_difference(scores["D"], scores["B"]) if count >= 2 else None,
    }


def measure_development(cases, reports, profiles, *, fixed_axis=None):
    try:
        return describe(cases, reports, profiles, fixed_axis=fixed_axis)
    except InsufficientData as error:
        return {"statut": "données insuffisantes", "motif": str(error)}
