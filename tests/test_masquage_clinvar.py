import unittest
from itertools import combinations

from src.masquage_clinvar import compare


class MaskingTests(unittest.TestCase):
    def test_mask_every_spelling_without_mutating_inputs(self):
        candidates = ["MONDO:1", "MONDO:2", "MONDO:3"]
        conditions = ["MONDO:3", "mondo_2", "MONDO:2"]
        result = compare(candidates, conditions, "MONDO_2")
        self.assertEqual((result["rang_B"], result["rang_C"], result["rang_C_masque"]),
                         (2, 1, 3))
        self.assertEqual(result["autres_conditions_appariees"], 1)
        self.assertEqual(conditions, ["MONDO:3", "mondo_2", "MONDO:2"])
        self.assertEqual(candidates, ["MONDO:1", "MONDO:2", "MONDO:3"])

    def test_no_other_match_returns_baseline(self):
        result = compare(["X:1", "X:2"], ["X:2", "X:3"], "X:2")
        self.assertEqual(result["rang_C_masque"], 2)
        self.assertEqual(result["rang_C"], 1)

    def test_invalid_controls_do_not_count_as_ties(self):
        for candidates, conditions in ((["X:1"], []), (["X:2"], ["X:1"]),
                                       (["X:1", "x_1"], ["X:1"])):
            self.assertEqual(compare(candidates, conditions, "X:1")["statut"],
                             "données insuffisantes")

    def test_masked_target_cannot_gain_under_current_rule(self):
        candidates = [f"X:{i}" for i in range(6)]
        for size in range(1, len(candidates) + 1):
            for conditions in combinations(candidates, size):
                for target in conditions:
                    result = compare(candidates, conditions, target)
                    self.assertGreaterEqual(result["rang_C_masque"], result["rang_B"])
