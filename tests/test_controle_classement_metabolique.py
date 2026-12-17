import unittest

from src.controle_classement_metabolique import (
    InsufficientData, control_differences, rank_with_mechanism,
)


class SyntheticRanking(unittest.TestCase):
    def setUp(self):
        self.items = ["DEMO:1", "DEMO:2", "DEMO:3"]
        self.profiles = {"DEMO:1": {"x": -1}, "DEMO:2": {"x": 1}, "DEMO:3": {"x": -1}}

    def test_same_prediction_can_help_or_harm_without_changing_the_inputs(self):
        args = (self.items, [], {"x": 1}, self.profiles)
        self.assertEqual(control_differences(*args, "DEMO:2")["D-C"], .5)
        self.assertEqual(control_differences(*args, "DEMO:1")["D-C"], -.5)
        self.assertEqual(control_differences(*args, "DEMO:4")["D-C"], 0)

    def test_ties_preserve_the_clinvar_order(self):
        ranking = rank_with_mechanism(self.items, ["DEMO:3"], {"x": -1}, self.profiles)
        self.assertEqual(ranking, ["DEMO:3", "DEMO:1", "DEMO:2"])

    def test_unknown_direction_or_missing_profile_abstains(self):
        for value in (None, 0, False, 2, "1"):
            with self.assertRaises(InsufficientData):
                rank_with_mechanism(self.items, [], {"x": value}, self.profiles)
        del self.profiles["DEMO:2"]
        with self.assertRaises(InsufficientData):
            rank_with_mechanism(self.items, [], {"x": 1}, self.profiles)

    def test_additional_information_is_compared_to_both_references(self):
        differences = control_differences(self.items, ["DEMO:3"], {"x": 1}, self.profiles, "DEMO:2")
        self.assertAlmostEqual(differences["D-C"], 1 - 1 / 3)
        self.assertEqual(differences["D-B"], .5)
