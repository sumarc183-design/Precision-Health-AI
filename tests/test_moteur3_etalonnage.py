import unittest

import numpy as np

from src import moteur3_etalonnage as etal
from src import q4_cellgemma as q4


def synthetic_responses(perturbations, batches, rng):
    """Deux lots par perturbation, bruit propre à chaque lot."""
    base = {p: rng.normal(size=12) for p in perturbations}
    return {
        (batch, p): base[p] + 0.05 * rng.normal(size=12)
        for p in perturbations
        for batch in batches
    }


class LeaveOneOutTests(unittest.TestCase):
    def setUp(self):
        self.batches = ("batch1", "batch2")
        self.perturbations = [f"G{i}" for i in range(6)]
        self.responses = synthetic_responses(
            self.perturbations, self.batches, np.random.default_rng(42)
        )
        stacked = np.vstack(
            [self.responses[(b, p)] for b in self.batches for p in self.perturbations]
        )
        self.total, self.count = stacked.sum(axis=0), stacked.shape[0]

    def test_the_subtraction_gives_the_mean_of_the_kept_responses(self):
        held = [self.responses[(b, "G3")] for b in self.batches]
        explicit = np.mean(
            np.vstack(
                [self.responses[(b, p)] for b in self.batches for p in self.perturbations if p != "G3"]
            ),
            axis=0,
        )
        np.testing.assert_allclose(
            etal.leave_one_out_reference(self.total, self.count, held), explicit
        )

    def test_removing_everything_is_a_gap_of_evidence(self):
        held = [self.responses[(b, p)] for b in self.batches for p in self.perturbations]
        with self.assertRaises(q4.InsufficientData):
            etal.leave_one_out_reference(self.total, self.count, held)

    def test_an_empty_reference_is_a_gap_of_evidence(self):
        with self.assertRaises(q4.InsufficientData):
            etal.reference_performance({}, [], self.batches, np.arange(12))


class ReferencePerformanceTests(unittest.TestCase):
    def setUp(self):
        self.batches = ("batch1", "batch2")
        self.evaluated = np.arange(12)
        rng = np.random.default_rng(7)
        self.perturbations = [f"G{i}" for i in range(8)]
        self.responses = synthetic_responses(self.perturbations, self.batches, rng)

    def test_a_typical_perturbation_scores_above_an_atypical_one(self):
        shared = np.mean(
            np.vstack([self.responses[(b, p)] for b in self.batches for p in self.perturbations]),
            axis=0,
        )
        responses = dict(self.responses)
        for batch in self.batches:
            responses[(batch, "TYPIQUE")] = shared.copy()
            responses[(batch, "ATYPIQUE")] = -shared
        perturbations = self.perturbations + ["TYPIQUE", "ATYPIQUE"]
        scores = etal.reference_performance(responses, perturbations, self.batches, self.evaluated)
        self.assertGreater(scores["TYPIQUE"], scores["ATYPIQUE"])
        self.assertLess(scores["ATYPIQUE"], 0.0)

    def test_an_undefined_correlation_is_dropped_and_not_counted_as_zero(self):
        responses = dict(self.responses)
        for batch in self.batches:
            responses[(batch, "PLATE")] = np.zeros(12)
        perturbations = self.perturbations + ["PLATE"]
        scores = etal.reference_performance(responses, perturbations, self.batches, self.evaluated)
        self.assertNotIn("PLATE", scores)
        self.assertEqual(len(scores), len(self.perturbations))


class ThresholdTests(unittest.TestCase):
    def setUp(self):
        self.scores = {f"G{i}": i / 100.0 for i in range(101)}

    def test_the_threshold_is_the_quantile_of_the_development_distribution(self):
        self.assertAlmostEqual(etal.stratification_threshold(self.scores, 0.5), 0.5)
        self.assertAlmostEqual(etal.stratification_threshold(self.scores, 0.25), 0.25)

    def test_a_quantile_outside_zero_and_one_is_refused(self):
        for quantile in (0.0, 1.0, -0.1, 1.5):
            with self.subTest(quantile=quantile):
                with self.assertRaises(ValueError):
                    etal.stratification_threshold(self.scores, quantile)

    def test_no_score_is_a_gap_of_evidence(self):
        with self.assertRaises(q4.InsufficientData):
            etal.stratification_threshold({})

    def test_the_threshold_belongs_to_the_strong_stratum_and_nothing_is_lost(self):
        weak, strong = etal.split_strata(self.scores, 0.25)
        self.assertEqual(len(weak) + len(strong), len(self.scores))
        self.assertEqual(set(weak) & set(strong), set())
        self.assertIn("G25", strong)
        self.assertNotIn("G25", weak)
        self.assertTrue(all(self.scores[p] < 0.25 for p in weak))

    def test_a_stratum_below_the_minimum_makes_the_measure_unmeasurable(self):
        self.assertTrue(etal.strata_are_measurable(["a"] * 10, ["b"] * 10))
        self.assertFalse(etal.strata_are_measurable(["a"] * 9, ["b"] * 10))
        self.assertFalse(etal.strata_are_measurable(["a"] * 10, ["b"] * 9))


class DescribeTests(unittest.TestCase):
    def test_the_two_strata_add_up_to_the_perturbations_counted(self):
        scores = {f"G{i}": i / 60.0 for i in range(61)}
        described = etal.describe(scores)
        self.assertEqual(
            described["reference_faible"] + described["reference_forte"], described["perturbations"]
        )
        self.assertEqual(described["perturbations"], 61)
        self.assertAlmostEqual(described["minimum"], 0.0)
        self.assertAlmostEqual(described["maximum"], 1.0)
        self.assertAlmostEqual(described["quantile"], 1.0 / 3.0)
        self.assertTrue(described["mesurable"])


if __name__ == "__main__":
    unittest.main()
