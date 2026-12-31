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

from src.provenance_objectif_b import check_provenance
from src.barriere_abstention import check_controls

from src.classement_moteurs_1_2 import (
    InsufficientData,
    normalise_identifier,
    bootstrap_interval,
    combination_is_inert,
    paired_difference,
    rank_combined,
    rank_engine_1,
    rank_engine_2,
    rank_floor,
    reciprocal_rank,
)

MIN_MEASURABLE = 30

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
    def key_of(item):
        if not isinstance(item, Mapping):
            raise InsufficientData("Cas ou rapport illisible.")
        key = (item.get("gene"), item.get("variant"))
        if any(not isinstance(value, str) or not value or value.strip() != value for value in key):
            raise InsufficientData("Couple gène–variant incomplet.")
        return key

    keys = [key_of(case) for case in cases]
    if len({key[0] for key in keys}) != len(keys):
        raise InsufficientData("Un seul cas par gène est permis.")
    by_key = {}
    for report in reports:
        key = key_of(report)
        if key not in keys or key in by_key:
            raise InsufficientData("Rapport étranger au tirage ou dupliqué.")
        by_key[key] = report
    retained = []
    for case, key in zip(cases, keys):
        report = by_key.get(key)
        if report is None:
            continue
        failed = report.get("echec_technique", False)
        if not isinstance(failed, bool):
            raise InsufficientData("Indicateur d’échec technique invalide.")
        if failed or report.get("abstention"):
            continue
        if not report.get("candidates") or not case.get("verite"):
            continue
        # Une condition absente n'est pas une réponse valide sans correspondance.
        if not isinstance(report.get("conditions"), (list, tuple)):
            raise InsufficientData("Liste de conditions manquante.")
        def identifiers(values):
            if not isinstance(values, (list, tuple)):
                raise InsufficientData("Liste de maladies attendue.")
            return [normalise_identifier(v) for v in values]

        rows = report["candidates"]
        if not isinstance(rows, (list, tuple)) or not all(isinstance(row, Mapping) for row in rows):
            raise InsufficientData("Liste de candidates invalide.")
        ids = identifiers([row.get("id") for row in rows])
        if len(set(ids)) != len(ids) or len(ids) > 20:
            raise InsufficientData("Candidates dupliquées ou trop nombreuses.")
        retained.append((
            dict(case, verite=identifiers(case["verite"])),
            dict(report, candidates=[{"id": item} for item in ids],
                 conditions=sorted(set(identifiers(report["conditions"])))),
        ))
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
    cases: Sequence[Mapping[str, object]], reports: Sequence[Mapping[str, object]],
    *, evidence=(),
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
    provenance = check_provenance(pairs, evidence)
    unseen = [(case, report) for case, report in pairs
              if not set(case["verite"]).intersection(report["conditions"])]
    failures = len(cases) - len(reports) + sum(
        bool(r.get("echec_technique")) for r in reports
    )
    return {
        "cas_tires": len(cases),
        "cas_mesurables": len(pairs),
        "abstentions": len(cases) - len(pairs),
        "echecs_recuperation": failures,
        "couverture": len(pairs) / len(cases),
        "provenance": provenance,
        "portee": "reclassement descriptif",
        "decouverte": "non mesurable",
        "sans_reponse_clinvar": _summary(unseen),
        **_summary(pairs),
    }


def _summary(pairs):
    """Le sous-ensemble vide ou réduit à un cas reste visible sans IC fictif."""
    if len(pairs) < 2:
        return {"effectif": len(pairs), "statut": "non mesurable"}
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
    for arm, values in scores.items():
        arms[arm]["rappel_3"] = sum(v >= 1 / 3 for v in values) / len(values)
    details = diagnostics(pairs)
    return {
        "effectif": len(pairs),
        "hors_candidats": scores["B"].count(0.0),
        "part_c_identique_b": (
            details["sans_condition_appariable"] + details["condition_deja_premiere"]
        ) / len(pairs),
        "bras": arms,
        "comparaisons": comparisons,
        "diagnostics": details,
    }


def retrieval_decision(result, *, independent=False, controls=None):
    """Verdict de restitution uniquement. Les contrôles absents bloquent le gain."""
    barrier = check_controls(**controls) if controls is not None else None
    if barrier and barrier["fausses_pistes"]:
        return "échec de la barrière d’abstention"
    if not isinstance(result, Mapping):
        return "non mesurable"
    provenance = result.get("provenance")
    count = result.get("cas_mesurables")
    failures = result.get("echecs_recuperation")
    if (not isinstance(provenance, Mapping)
            or type(count) is not int or count < MIN_MEASURABLE
            or type(failures) is not int or not 0 <= failures <= 5
            or type(provenance.get("effectif")) is not int or provenance["effectif"] != count
            or provenance.get("recouvrements") != [] or provenance.get("lacunes") != []
            or independent is not True or not barrier or not barrier["valide"]):
        return "non mesurable"
    comparisons = result.get("comparaisons")
    delta = comparisons.get("C-B") if isinstance(comparisons, Mapping) else None
    lower = delta.get("borne_basse") if isinstance(delta, Mapping) else None
    if type(lower) not in (int, float) or not -1 <= lower <= 1:
        return "non mesurable"
    return "gain de restitution" if lower > 0 else "gain non démontré"
