"""Comparaison descriptive de développement. Aucune lecture du tirage scellé."""

from collections import Counter
from statistics import mean

from src.classement_moteurs_1_2 import InsufficientData, paired_difference, reciprocal_rank
from src.mesure_objectif_b import ARMS, rank_case, usable_cases
from src.signal_capacite import rank_from_capacity


def describe(cases, reports, profiles):
    """Un profil candidat commun, un rapport par couple, un seul couple par gène."""
    pairs = usable_cases(cases, reports)
    scores = {arm: [] for arm in (*ARMS, "D")}
    excluded = []
    reasons = Counter()
    for case, report in pairs:
        candidates = [row["id"] for row in report["candidates"]]
        rankings = rank_case(candidates, report["conditions"])
        simulation = report.get("simulation")
        if not isinstance(simulation, dict) or simulation.get("variant") != report["variant"]:
            outcome = {"motif": "simulation absente ou variant différent"}
        else:
            outcome = rank_from_capacity(candidates, report["conditions"], profiles,
                                         simulation, report["gene"])
        # La vérité sert uniquement à noter les ordres déjà établis.
        def score(order):
            return max(reciprocal_rank(order, truth) for truth in case["verite"])

        if "ordre" not in outcome:
            reasons[outcome["motif"]] += 1
            excluded.append(score(rankings["C"]))
            continue
        rankings["D"] = outcome["ordre"]
        if sorted(rankings["D"]) != sorted(candidates):
            raise ValueError("Le bras D a changé les candidates.")
        for arm, order in rankings.items():
            scores[arm].append(score(order))
    count = len(scores["D"])
    differences = [d - c for d, c in zip(scores["D"], scores["C"], strict=True)]
    return {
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


def measure_development(cases, reports, profiles):
    try:
        return describe(cases, reports, profiles)
    except InsufficientData as error:
        return {"statut": "données insuffisantes", "motif": str(error)}
