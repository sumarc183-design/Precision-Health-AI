import tempfile
import unittest
from pathlib import Path

from src.precontrole_metabolique import inventory, verified


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(gene="T", variant="v1", dbsnp="rs1"),
            dict(gene="T", variant="v2", dbsnp="rs2"),
            dict(gene="COQ2", variant="v3", dbsnp="rs3"),
            dict(gene="OTC", variant="v4", dbsnp="rs4"),
            dict(gene="X", variant="v5", dbsnp="rs5"),
            dict(gene="X", variant="v6", dbsnp="-"),
            dict(gene="Y", variant="v7", dbsnp="rs7"),
        ]
        self.covered = {row["gene"] for row in self.rows}

    def test_all_variants_of_reserved_genes_and_prior_comparators_are_excluded(self):
        result = inventory(self.rows, {"T"}, self.covered, {"X", "Y"}, size=1)
        self.assertEqual(result["variants_hors_test"], 5)
        self.assertEqual(result["comparateurs_communs"], ["COQ2"])
        self.assertEqual(result["integration_commune"], ["OTC"])
        self.assertEqual(result["genes_apres_exclusions"], 2)
        self.assertEqual(result["esperance_rs_avant_collecte"], .75)
        self.assertFalse(result["effectif_hors_criblage_suffisant"])

    def test_order_and_labels_do_not_change_the_inventory(self):
        other = [dict(row, verite=["FAKE"]) for row in reversed(self.rows)]
        self.assertEqual(inventory(self.rows, {"T"}, self.covered, set(), 1),
                         inventory(other, {"T"}, self.covered, set(), 1))

    def test_shared_identifier_or_missing_reservation_blocks_the_inventory(self):
        with self.assertRaises(ValueError):
            inventory(self.rows, {"missing"}, self.covered, set(), 1)
        self.rows[-1]["dbsnp"] = "rs1"
        with self.assertRaises(ValueError):
            inventory(self.rows, {"T"}, self.covered, set(), 1)

    def test_modified_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "genes.tsv"
            path.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                verified(path)
