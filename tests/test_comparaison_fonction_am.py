import hashlib
import unittest
from unittest.mock import patch

from src import comparaison_fonction_am as am


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.rows = {("A", 1, "D"): 2, ("A", 1, "V"): 1, ("A", 1, "K"): 2}

    def test_tied_ranks_and_join_by_identity(self):
        predicted = {("A", 1, "K"): 0.1, ("A", 1, "D"): 0.1, ("A", 1, "V"): 0.9}
        result = am.compare(self.rows, predicted)
        self.assertAlmostEqual(result["rho_am"], -1)
        self.assertAlmostEqual(result["rho_reference"], 1)

    def test_missing_and_constant_inputs(self):
        with self.assertRaises(ValueError):
            am.compare(self.rows, {})
        for value in (0.1, float("nan")):
            result = am.compare(self.rows, dict.fromkeys(self.rows, value))
            self.assertEqual(result["statut"], "données insuffisantes")

    def test_protein_identity_and_offset(self):
        header = "protein_variant,am_pathogenicity,am_class"
        rows = [f"A854{aa},0.3,Amb" for aa in am.AMINO.values() if aa != "A"]

        def parse(lines):
            raw = "\n".join([header, *lines]).encode()
            with patch.dict(am.DIGESTS, {"demo": hashlib.sha256(raw).hexdigest()}):
                return am.predictions(raw, "demo", "A", 853)

        self.assertEqual(len(parse(rows)), 19)
        for invalid in (rows[:-1], [*rows, rows[0]], ["T854D,0.2,Amb", *rows[1:]]):
            with self.assertRaises(ValueError):
                parse(invalid)

    def test_bad_digest_precedes_decode(self):
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            am.predictions(b"invalid", "P22681", "A", 0)

    def test_old_position_excluded_and_duplicate_measure_rejected(self):
        name = "00001319-a-1"
        text = ("accession,hgvs_pro,score\n"
                "urn:mavedb:00001319-a-1#1,p.Ala178Val,0.1\n"
                "urn:mavedb:00001319-a-1#2,p.Ala1Val,0.3\n")
        self.assertEqual(am.observations(name, text, 2, "A" * 178), {("A", 1, "V"): 0.3})
        with self.assertRaises(ValueError):
            am.observations(name, text.replace("178", "1"), 2, "A" * 178)
