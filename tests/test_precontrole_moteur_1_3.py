import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import precontrole_moteur_1_3 as pc


class ConstraintTests(unittest.TestCase):
    def setUp(self):
        self.rules = {"R1": "X", "R2": "X", "R3": "XX"}
        self.bounds = {"R1": (-200, 400), "R2": (0, 1000), "R3": (0, 70)}

    def test_six_independent_changes_cover_both_directions_and_all_reactions(self):
        before = self.bounds.copy()
        result = pc.scenarios("X", self.rules, self.bounds, established_loss=True)
        steps = result["scenarios"]
        self.assertEqual([s["activite_pct"] for s in steps], [0, 1, 5, 10, 25, 50])
        self.assertEqual(steps[0]["bornes"], {"R1": (0, 0), "R2": (0, 0)})
        self.assertEqual(steps[1]["bornes"], {"R1": (-2, 4), "R2": (0, 10)})
        self.assertEqual(steps[-1]["bornes"], {"R1": (-100, 200), "R2": (0, 500)})
        self.assertEqual(before, self.bounds)
        self.assertNotIn("R3", result["bornes_initiales"])

    def test_a_score_cannot_replace_the_functional_evidence(self):
        for value in (False, None, "pathogenic", 1, .99):
            with self.subTest(value=value), self.assertRaises(pc.InsufficientData):
                pc.scenarios("X", self.rules, self.bounds, established_loss=value)

    def test_a_single_ambiguous_reaction_blocks_the_entire_case(self):
        for rule in ("X and Y", "X or Y"):
            self.rules["R2"] = rule
            with self.assertRaises(pc.InsufficientData):
                pc.scenarios("X", self.rules, self.bounds, established_loss=True)

    def test_unknown_gene_and_invalid_bounds(self):
        with self.assertRaises(pc.InsufficientData):
            pc.scenarios("Y", self.rules, self.bounds, established_loss=True)
        for pair in (None, (), (0, False), (0, float("inf")), (float("nan"), 1),
                     (1, 100), (0, 0), (-1, -2)):
            self.bounds["R1"] = pair
            with self.subTest(pair=pair), self.assertRaises(pc.InsufficientData):
                pc.scenarios("X", self.rules, self.bounds, established_loss=True)

    def test_digest_checked_before_parsing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "modele.yml"
            path.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                pc.load_bounds(path)

    def test_protocol_mismatch_is_not_an_abstention(self):
        gene = pc.CASES["PAH"][0]
        with patch.object(pc, "load_bounds", return_value=({"other": gene}, {"other": (0, 1)})):
            with self.assertRaisesRegex(ValueError, "PAH"):
                pc.preflight(None)

    def test_missing_evidence_is_visible_in_the_report(self):
        with patch.object(pc, "load_bounds", return_value=({}, {})):
            report = pc.preflight(None)
        self.assertFalse(report["flux_calcules"])
        self.assertEqual(len(report["cas"]), 6)
        self.assertTrue(all(c["statut"] == "données insuffisantes" for c in report["cas"].values()))
