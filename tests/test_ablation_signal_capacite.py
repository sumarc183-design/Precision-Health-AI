import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    from src import ablation_signal_capacite as ablation


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class AblationTests(unittest.TestCase):
    def test_fixed_rule_preserves_ties_and_refuses_incomplete_profiles(self):
        axis = ablation.AXIS
        profiles = {k: {axis: v} for k, v in zip("abc", (1, -1, -1))}
        self.assertEqual(ablation.fixed_order(["c", "a", "b"], profiles), ["c", "b", "a"])
        for value in (True, None, 0, "1"):
            profiles["a"][axis] = value
            self.assertIsNone(ablation.fixed_order(["a", "b", "c"], profiles))

    def test_abstentions_never_count_as_identical_rankings(self):
        rows = ablation.audit()["reseaux"]
        self.assertEqual(len(rows), 4)
        for name, row in rows.items():
            self.assertEqual(row["configurations"], 6 * 8 * 27)
            self.assertEqual(row["abstentions_communes"], 6 * 8 * 19)
            self.assertEqual(row["abstentions_fixe_seul"], 0)
            self.assertEqual(row["ordres_differents"], 0)
            if name == "complet":
                self.assertEqual(row["comparables"], 0)
                self.assertEqual(row["abstentions_d_seul"], 384)
            else:
                self.assertEqual(row["comparables"], 384)
                self.assertEqual(row["abstentions_d_seul"], 0)
                self.assertGreater(row["d_modifie_c"], 0)

    def test_detects_an_actual_change_in_order(self):
        with patch.object(ablation, "demo", return_value={"cas": {"test": {}}}), \
                patch.object(ablation, "rank_from_capacity", return_value={"ordre": list(ablation.ITEMS)}):
            row = ablation.audit()["reseaux"]["test"]
        self.assertGreater(row["ordres_differents"], 0)
        self.assertEqual(row["abstentions_fixe_seul"], 912)
