"""Tests de l'assemblage de la mesure de l'objectif B.

Les tests portent sur les règles qui fausseraient la mesure sans la faire
échouer : l'appariement cas–rapport, le traitement des abstentions, le choix du
meilleur rang quand la vérité porte plusieurs identifiants, et les deux causes
d'inertie comptées séparément.
"""

from __future__ import annotations

import unittest

from src.classement_moteurs_1_2 import InsufficientData
from src.mesure_objectif_b import (
    ARMS,
    diagnostics,
    measure,
    reciprocal_ranks,
    usable_cases,
)


def case(gene: str, variant: str, verite: tuple[str, ...]) -> dict[str, object]:
    return {"gene": gene, "variant": variant, "verite": verite}


def report(
    gene: str, variant: str, candidates: tuple[str, ...], conditions: tuple[str, ...] = ()
) -> dict[str, object]:
    return {
        "gene": gene,
        "variant": variant,
        "candidates": [{"id": identifier} for identifier in candidates],
        "conditions": list(conditions),
    }


class PairingTests(unittest.TestCase):
    def test_cases_are_paired_by_gene_and_variant_not_by_position(self) -> None:
        """Un rapport manquant décalerait toutes les vérités d'un cran."""
        cases = [case("A", "V1", ("MONDO:0000001",)), case("B", "V2", ("MONDO:0000002",))]
        reports = [report("B", "V2", ("MONDO:0000002", "MONDO:0000009"))]
        pairs = usable_cases(cases, reports)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][0]["gene"], "B")

    def test_an_abstained_report_is_excluded(self) -> None:
        cases = [case("A", "V1", ("MONDO:0000001",))]
        reports = [{"gene": "A", "variant": "V1", "abstention": "conditions : rien"}]
        self.assertEqual(usable_cases(cases, reports), [])

    def test_a_report_without_candidates_is_excluded(self) -> None:
        cases = [case("A", "V1", ("MONDO:0000001",))]
        self.assertEqual(usable_cases(cases, [report("A", "V1", ())]), [])

    def test_a_case_without_truth_is_excluded(self) -> None:
        cases = [{"gene": "A", "variant": "V1", "verite": ()}]
        self.assertEqual(usable_cases(cases, [report("A", "V1", ("MONDO:0000001",))]), [])


class RankTests(unittest.TestCase):
    def test_the_four_arms_are_scored_on_the_same_cases(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000002",))], [report("A", "V1", ("MONDO:0000001", "MONDO:0000002", "MONDO:0000003"))]
        )
        scores = reciprocal_ranks(pairs)
        self.assertEqual(set(scores), set(ARMS))
        self.assertTrue(all(len(scores[arm]) == 1 for arm in ARMS))

    def test_engine_one_lifts_the_named_condition_to_the_front(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000003",))],
            [report("A", "V1", ("MONDO:0000001", "MONDO:0000002", "MONDO:0000003"), conditions=("MONDO:0000003",))],
        )
        scores = reciprocal_ranks(pairs)
        self.assertEqual(scores["A"][0], 1.0)
        self.assertAlmostEqual(scores["B"][0], 1 / 3)

    def test_the_best_rank_is_kept_when_the_truth_has_several_identifiers(self) -> None:
        """Moyenner pénaliserait un cas dont la maladie porte deux identifiants."""
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000003", "MONDO:0000001"))], [report("A", "V1", ("MONDO:0000001", "MONDO:0000002", "MONDO:0000003"))]
        )
        self.assertEqual(reciprocal_ranks(pairs)["B"][0], 1.0)

    def test_a_truth_outside_the_candidate_list_scores_zero(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0008888",))], [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"))]
        )
        self.assertEqual(reciprocal_ranks(pairs)["B"][0], 0.0)


class DiagnosticTests(unittest.TestCase):
    def test_no_matchable_condition_is_counted_apart(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000001",))],
            [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"), conditions=("MONDO:0009999",))],
        )
        state = diagnostics(pairs)
        self.assertEqual(state["sans_condition_appariable"], 1)
        self.assertEqual(state["condition_deja_premiere"], 0)

    def test_a_condition_already_first_is_counted_apart(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000001",))],
            [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"), conditions=("MONDO:0000001",))],
        )
        state = diagnostics(pairs)
        self.assertEqual(state["condition_deja_premiere"], 1)
        self.assertEqual(state["sans_condition_appariable"], 0)

    def test_contamination_is_counted_when_clinvar_already_names_the_truth(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000002",))],
            [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"), conditions=("MONDO:0000002",))],
        )
        self.assertEqual(diagnostics(pairs)["verite_deja_nommee_par_clinvar"], 1)

    def test_no_contamination_when_clinvar_names_another_disease(self) -> None:
        pairs = usable_cases(
            [case("A", "V1", ("MONDO:0000002",))],
            [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"), conditions=("MONDO:0000001",))],
        )
        self.assertEqual(diagnostics(pairs)["verite_deja_nommee_par_clinvar"], 0)


class MeasureTests(unittest.TestCase):
    def test_one_measurable_case_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            measure([case("A", "V1", ("MONDO:0000001",))], [report("A", "V1", ("MONDO:0000001", "MONDO:0000002"))])

    def test_abstentions_are_counted_not_scored_zero(self) -> None:
        cases = [case(f"G{i}", "V", ("MONDO:0000001",)) for i in range(4)]
        reports = [report("G0", "V", ("MONDO:0000001", "MONDO:0000002")), report("G1", "V", ("MONDO:0000002", "MONDO:0000001"))]
        reports.append({"gene": "G2", "variant": "V", "abstention": "conditions : rien"})
        result = measure(cases, reports)
        self.assertEqual(result["cas_tires"], 4)
        self.assertEqual(result["cas_mesurables"], 2)
        self.assertEqual(result["abstentions"], 2)
        self.assertGreater(result["bras"]["B"]["mrr"], 0.0)

    def test_the_four_comparisons_are_all_published(self) -> None:
        cases = [case(f"G{i}", "V", ("MONDO:0000001",)) for i in range(3)]
        reports = [report(f"G{i}", "V", ("MONDO:0000001", "MONDO:0000002", "MONDO:0000003")) for i in range(3)]
        result = measure(cases, reports)
        self.assertEqual(set(result["comparaisons"]), {"C-B", "A-P", "B-P", "C-A"})


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
