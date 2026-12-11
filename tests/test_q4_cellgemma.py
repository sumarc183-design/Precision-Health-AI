import math
import unittest

import numpy as np

from src import q4_cellgemma as q4


class SampleTests(unittest.TestCase):
    def setUp(self):
        self.counts = {}
        for batch in ("batch1", "batch2", "batch3", "batch4"):
            for i in range(80):
                self.counts[(batch, f"G{i:02d}")] = 60
            self.counts[(batch, q4.CONTROL_LABEL)] = 5000
        self.counts[("batch3", "G00")] = 49
        self.batches = ("batch1", "batch2", "batch3", "batch4")
        self.sentences = {f"G{i:02d}" for i in range(80)} - {"G01"}

    def test_eligibility_needs_cells_in_every_batch_and_a_sentence(self):
        eligible = q4.eligible_perturbations(self.counts, self.batches, self.sentences)
        self.assertNotIn("G00", eligible)
        self.assertNotIn("G01", eligible)
        self.assertNotIn(q4.CONTROL_LABEL, eligible)
        self.assertEqual(len(eligible), 78)

    def test_draw_is_reproducible_and_ignores_input_order(self):
        eligible = q4.eligible_perturbations(self.counts, self.batches, self.sentences)
        first = q4.draw_sample(eligible, 40, 42)
        second = q4.draw_sample(list(reversed(eligible)), 40, 42)
        self.assertEqual(first, second)
        self.assertEqual(len(set(first)), 40)

    def test_dev_sample_is_disjoint_from_test_sample(self):
        eligible = q4.eligible_perturbations(self.counts, self.batches, self.sentences)
        test, dev = q4.protocol_samples(eligible)
        self.assertEqual(len(test), 40)
        self.assertEqual(len(dev), 10)
        self.assertFalse(set(test) & set(dev))

    def test_too_few_candidates_is_insufficient_data(self):
        with self.assertRaises(q4.InsufficientData):
            q4.draw_sample(["A", "B"], 3, 42)


class ResponseTests(unittest.TestCase):
    def test_normalization_targets_ten_thousand_counts(self):
        counts = np.array([[1, 9], [5, 5]])
        result = q4.normalized_log(counts, totals=np.array([10, 10]))
        np.testing.assert_allclose(result, np.log1p([[1000, 9000], [5000, 5000]]))

    def test_zero_total_is_insufficient_data(self):
        with self.assertRaises(q4.InsufficientData):
            q4.normalized_log(np.array([[0, 0]]), totals=np.array([0]))

    def test_observed_response_and_mean_reference(self):
        response = q4.observed_response(np.array([2.0, 1.0]), np.array([1.0, 1.0]))
        np.testing.assert_allclose(response, [1.0, 0.0])
        reference = q4.mean_reference([np.array([1.0, 0.0]), np.array([3.0, 2.0])])
        np.testing.assert_allclose(reference, [2.0, 1.0])

    def test_empty_reference_is_insufficient_data(self):
        with self.assertRaises(q4.InsufficientData):
            q4.mean_reference([])

    def test_evaluated_genes_skip_genes_unknown_to_the_model(self):
        means = np.array([5.0, 4.0, 3.0, 2.0])
        chosen = q4.select_evaluated_genes(means, ["A", "B", "C", "D"], {"A", "C", "D"}, count=2)
        self.assertEqual(chosen, [0, 2])
        with self.assertRaises(q4.InsufficientData):
            q4.select_evaluated_genes(means, ["A", "B", "C", "D"], {"A"}, count=2)


class PromptTests(unittest.TestCase):
    def test_ranked_genes_keep_positive_values_in_decreasing_order(self):
        text = q4.ranked_genes(np.array([0.5, 0.0, 2.0, 1.0]), ["a", "b", "c", "d"], k=2)
        self.assertEqual(text, "C D")

    def test_prompt_follows_the_model_card_template(self):
        prompt = q4.build_prompt(
            " KRAS functional BRAF\n",
            control_expression=np.array([3.0, 1.0, 0.0]),
            reference_response=np.array([-3.0, 0.5, 2.0]),
            gene_symbols=["A", "B", "C"],
        )
        self.assertTrue(prompt.startswith(q4.PREAMBLE + "\n\nGene knockdown: KRAS functional BRAF\n\n"))
        self.assertIn("Source: A B\n\n", prompt)
        self.assertIn("Mean Global prediction: C B\n", prompt)
        self.assertTrue(prompt.endswith("Target: "))
        self.assertTrue(q4.chat_wrap(prompt).endswith("<turn|>\n<|turn>model\n"))


class OutputTests(unittest.TestCase):
    def test_parse_keeps_known_signed_genes_once_in_order(self):
        up, down = q4.parse_signed_genes("+a -B +zz +A -c text - +", {"A", "B", "C"})
        self.assertEqual(up, ["A"])
        self.assertEqual(down, ["B", "C"])

    def test_decoder_features_match_the_published_layout(self):
        rows = q4.decoder_features(["A", "B"], ["C"])
        self.assertEqual(rows[0], ("A", [1.0, 0.0, 2.0, 1.0] + [0.0] * 7 + [1.0]))
        self.assertEqual(rows[2], ("C", [0.0, 0.0, 2.0, 1.0] + [0.0] * 7 + [1.0]))
        self.assertEqual(len(rows[0][1]), 12)


class MetricTests(unittest.TestCase):
    def test_pearson_known_values(self):
        self.assertAlmostEqual(q4.pearson(np.array([1, 2, 3]), np.array([2, 4, 6])), 1.0)
        self.assertAlmostEqual(q4.pearson(np.array([1, 2, 3]), np.array([3, 2, 1])), -1.0)
        self.assertTrue(math.isnan(q4.pearson(np.array([1, 1, 1]), np.array([1, 2, 3]))))

    def test_gap_is_averaged_over_test_batches(self):
        observed = [np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 3.0])]
        model = [np.array([1.0, 2.0, 3.0]), np.array([3.0, 2.0, 1.0])]
        reference = np.array([1.0, 3.0, 2.0])
        expected = ((1.0 - 0.5) + (-1.0 - 0.5)) / 2
        self.assertAlmostEqual(q4.perturbation_gap(observed, model, reference), expected)

    def test_bootstrap_is_reproducible_and_brackets_the_mean(self):
        gaps = [0.1, 0.2, 0.05, 0.3, 0.15]
        first = q4.bootstrap_interval(gaps)
        self.assertEqual(first, q4.bootstrap_interval(gaps))
        mean, low, high = first
        self.assertAlmostEqual(mean, 0.16)
        self.assertLessEqual(low, mean)
        self.assertGreaterEqual(high, mean)

    def test_bootstrap_refuses_missing_gaps(self):
        with self.assertRaises(q4.InsufficientData):
            q4.bootstrap_interval([0.1, float("nan")])

    def test_decision_applies_the_sprint_rule(self):
        self.assertEqual(q4.decision(0.01, True, 40), "go")
        self.assertEqual(q4.decision(0.0, True, 40), "pivot")
        self.assertEqual(q4.decision(0.5, True, 19), "pivot (Q4 non mesurable)")
        self.assertEqual(q4.decision(0.5, False, 40), "stop")


class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.sums = np.array([[4.0, 2.0], [6.0, 6.0], [2.0, 2.0], [9.0, 3.0]])
        self.cells = np.array([2, 2, 1, 3])
        self.batches = ["batch1", "batch1", "batch2", "batch2"]
        self.perts = [q4.CONTROL_LABEL, "A", q4.CONTROL_LABEL, "A"]

    def test_group_means_divide_sums_by_cells(self):
        means = q4.group_means(self.sums, self.cells, self.batches, self.perts)
        np.testing.assert_allclose(means[("batch2", "A")], [3.0, 1.0])

    def test_reference_averages_responses_within_each_batch(self):
        means = q4.group_means(self.sums, self.cells, self.batches, self.perts)
        reference = q4.development_reference(means, q4.DEV_BATCHES, ["A"])
        # batch1 : [3,3]-[2,1] = [1,2] ; batch2 : [3,1]-[2,2] = [1,-1]
        np.testing.assert_allclose(reference, [1.0, 0.5])

    def test_control_mean_is_weighted_by_cells(self):
        means = q4.group_means(self.sums, self.cells, self.batches, self.perts)
        counts = {(b, p): int(c) for b, p, c in zip(self.batches, self.perts, self.cells)}
        control = q4.development_control_mean(means, counts, q4.DEV_BATCHES)
        np.testing.assert_allclose(control, [(2 * 2 + 1 * 2) / 3, (2 * 1 + 1 * 2) / 3])

    def test_empty_group_is_insufficient_data(self):
        with self.assertRaises(q4.InsufficientData):
            q4.group_means(self.sums, np.array([2, 0, 1, 3]), self.batches, self.perts)


class TestSignatureScores(unittest.TestCase):
    def test_signe_rang_et_absence(self):
        scores = q4.signature_scores(["A", "B"], ["C"], ["a", "B", "C", "D"])
        self.assertEqual(scores.tolist(), [1.0, 0.5, -1.0, 0.0])

    def test_sortie_vide(self):
        self.assertEqual(q4.signature_scores([], [], ["A", "B"]).tolist(), [0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
