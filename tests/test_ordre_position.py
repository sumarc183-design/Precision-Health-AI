import unittest

from src.ordre_position import agreement


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.keys = [("A", 1, t) for t in "BCD"] + [("D", 2, t) for t in "AF"]
        self.values = dict(zip(self.keys, [1, 2, 3, 5, 6]))

    def test_equal_site_weights_not_equal_pair_weights(self):
        model = dict(zip(self.keys, [1, 2, 3, 2, 1]))
        result = agreement(self.values, {"test": model})
        self.assertEqual(result["paires"], 4)
        self.assertEqual(result["bras"]["test"]["accord"], 0.5)
        self.assertEqual(result["bras"]["test"]["inversions"], 1)

    def test_tied_measurements_and_predictions(self):
        self.values[self.keys[3]] = 6
        model = dict.fromkeys(self.keys, 0)
        result = agreement(self.values, {"model": model})
        self.assertEqual(result["comparables"], 1)
        self.assertEqual(result["bras"]["model"]["egalites"], 3)
        self.assertEqual(result["bras"]["model"]["accord"], 0.5)

    def test_missing_data_or_non_finite(self):
        for model in ({}, dict.fromkeys(self.keys, float("nan")), dict.fromkeys(self.keys, True)):
            self.assertEqual(agreement(self.values, {"a": model})["statut"], "données insuffisantes")

    def test_no_pair_is_not_zero_agreement(self):
        result = agreement(dict.fromkeys(self.keys, 1), {"a": self.values})
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertNotIn("bras", result)
