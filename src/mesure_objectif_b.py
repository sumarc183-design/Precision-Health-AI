"""Mesure de l'objectif B : les quatre bras, leurs intervalles, leurs écarts.

Applique les sections 5, 6, 7 et 12 de
docs/plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md. Ce module assemble ce que les
autres produisent et ne décide rien de nouveau :

- `src.collecte_objectif_b` rend, par cas, les maladies candidates d'Open Targets
  et les conditions que ClinVar nomme pour ce variant ;
- `src.classement_moteurs_1_2` range ces candidates selon les quatre bras et
  calcule les rangs réciproques, les intervalles et les écarts appariés ;
- ici, les cas sont appariés à leur vérité, les abstentions écartées de la
  mesure et comptées à part, et les quatre comparaisons publiées.

**Une abstention n'est pas un zéro.** La section 7 en fait une barrière, pas une
moyenne : un cas abstenu sort de la mesure et est compté séparément. Le noter
zéro reviendrait à punir l'abstention, alors que c'est le comportement voulu
quand la donnée manque ; le noter à la moyenne reviendrait à la récompenser.

**Les quatre bras sont mesurés sur exactement les mêmes cas.** Un cas retenu pour
un bras et pas pour un autre rendrait les écarts incomparables. La sélection est
donc faite une fois, avant de ranger quoi que ce soit.

Ce module ne contient que des fonctions pures. Il ne lit aucun fichier et
n'interroge aucune interface.

Recherche seulement : aucune sortie de ce module n'est une prescription, une dose
ou un diagnostic.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from src.classement_moteurs_1_2 import (
    InsufficientData,
    bootstrap_interval,
    combination_is_inert,
    paired_difference,
    rank_combined,
    rank_engine_1,
    rank_engine_2,
    rank_floor,
    reciprocal_rank,
)

#: Les quatre bras, dans l'ordre où le protocole les nomme.
ARMS = ("P", "A", "B", "C")


def usable_cases(
    cases: Sequence[Mapping[str, object]], reports: Sequence[Mapping[str, object]]
) -> list[tuple[Mapping[str, object], Mapping[str, object]]]:
    """Cas mesurables : collecte complète, vérité présente, candidates non vides.

    L'appariement se fait sur le couple gène–variant, pas sur la position dans la
    liste : un rapport manquant ou réordonné décalerait silencieusement toutes les
    vérités d'un cran, et la mesure serait fausse sans jamais échouer.
    """
    by_key = {
        (str(report.get("gene")), str(report.get("variant"))): report
        for report in reports
    }
    retained = []
    for case in cases:
        key = (str(case.get("gene")), str(case.get("variant")))
        report = by_key.get(key)
        if report is None or report.get("abstention"):
            continue
        if not report.get("candidates") or not case.get("verite"):
            continue
        retained.append((case, report))
    return retained


def rank_case(
    candidates: Sequence[str], conditions: Sequence[str]
) -> dict[str, list[str]]:
    """Les quatre classements d'un cas, sur les mêmes candidates."""
    return {
        "P": rank_floor(candidates),
        "A": rank_engine_1(candidates, conditions),
        "B": rank_engine_2(candidates),
        "C": rank_combined(candidates, conditions),
    }


def reciprocal_ranks(
    pairs: Sequence[tuple[Mapping[str, object], Mapping[str, object]]]
) -> dict[str, list[float]]:
    """Rangs réciproques par bras, un par cas, dans le même ordre pour les quatre.

    Quand la vérité d'un cas nomme plusieurs maladies, le **meilleur** rang est
    retenu. Prendre la moyenne des rangs pénaliserait un cas simplement parce que
    sa maladie est décrite sous plusieurs identifiants, ce qui ne dit rien de la
    qualité du classement.
    """
    scores: dict[str, list[float]] = {arm: [] for arm in ARMS}
    for case, report in pairs:
        candidates = [str(row["id"]) for row in report["candidates"]]  # type: ignore[index]
        conditions = [str(item) for item in (report.get("conditions") or ())]
        rankings = rank_case(candidates, conditions)
        truths = [str(item) for item in case["verite"]]  # type: ignore[index]
        for arm in ARMS:
            scores[arm].append(
                max(reciprocal_rank(rankings[arm], truth) for truth in truths)
            )
    return scores


def diagnostics(
    pairs: Sequence[tuple[Mapping[str, object], Mapping[str, object]]]
) -> dict[str, int]:
    """Les deux causes d'inertie du bras C, comptées séparément.

    La section 12 l'exige : « aucune condition appariable » et « la condition est
    déjà première chez Open Targets » ne disent pas la même chose. La première met
    en cause l'appariement, la seconde dit que l'outil existant suffisait.
    """
    without_condition = 0
    already_first = 0
    contaminated = 0
    for case, report in pairs:
        candidates = [str(row["id"]) for row in report["candidates"]]  # type: ignore[index]
        conditions = [str(item) for item in (report.get("conditions") or ())]
        truths = {str(item) for item in case["verite"]}  # type: ignore[index]
        matchable = [item for item in conditions if item in candidates]
        if not matchable:
            without_condition += 1
        elif combination_is_inert(candidates, conditions):
            already_first += 1
        if truths & set(conditions):
            contaminated += 1
    return {
        "sans_condition_appariable": without_condition,
        "condition_deja_premiere": already_first,
        "verite_deja_nommee_par_clinvar": contaminated,
    }


def measure(
    cases: Sequence[Mapping[str, object]], reports: Sequence[Mapping[str, object]]
) -> dict[str, object]:
    """Mesure complète : les quatre bras, leurs intervalles, les quatre écarts.

    Les comparaisons sont celles de la section 5 et dans son ordre : C − B décide,
    les autres sont publiées pour dire qui apporte quoi. Aucune n'est omise selon
    son résultat.
    """
    pairs = usable_cases(cases, reports)
    if len(pairs) < 2:
        raise InsufficientData(
            f"La mesure demande au moins deux cas mesurables, il y en a {len(pairs)}."
        )
    scores = reciprocal_ranks(pairs)
    arms = {
        arm: {
            "mrr": sum(scores[arm]) / len(scores[arm]),
            "intervalle": bootstrap_interval(scores[arm]),
        }
        for arm in ARMS
    }
    comparisons = {
        "C-B": paired_difference(scores["C"], scores["B"]),
        "A-P": paired_difference(scores["A"], scores["P"]),
        "B-P": paired_difference(scores["B"], scores["P"]),
        "C-A": paired_difference(scores["C"], scores["A"]),
    }
    return {
        "cas_tires": len(cases),
        "cas_mesurables": len(pairs),
        "abstentions": len(cases) - len(pairs),
        "bras": arms,
        "comparaisons": comparisons,
        "diagnostics": diagnostics(pairs),
    }
