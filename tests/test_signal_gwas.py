import unittest
from unittest.mock import patch

from src import signal_gwas as gwas


def page(**changes):
    item = dict(association_id=1, snp_interaction=False, multi_snp_haplotype=False,
                snp_allele=[{"rs_id": "rs1", "effect_allele": "A"}],
                efo_traits=[{"efo_id": "X_3"}], pubmed_id="123")
    item.update(changes)
    return {"page": {"number": 0, "totalPages": 1, "totalElements": 1},
            "_embedded": {"associations": [item]}}


class SignalTests(unittest.TestCase):
    def test_promote_without_expected_label_or_clinvar(self):
        candidates = ["X:1", "X:2", "X:3", "X:4"]
        result = gwas.rank(candidates, [page()], "rs1", "A")
        self.assertEqual(result["ordre"], ["X:3", "X:1", "X:2", "X:4"])
        self.assertEqual(candidates, ["X:1", "X:2", "X:3", "X:4"])

    def test_missing_ambiguous_or_foreign_evidence(self):
        for changes in (dict(snp_interaction=True), dict(multi_snp_haplotype=True),
                        dict(pubmed_id=""), dict(efo_traits=[{"efo_id": "X_30"}]),
                        dict(snp_allele=[{"rs_id": "rs2", "effect_allele": "A"}]),
                        dict(snp_allele=[{"rs_id": "rs1", "effect_allele": "G"}])):
            with self.subTest(changes=changes):
                result = gwas.rank(["X:3"], [page(**changes)], "rs1", "A")
                self.assertEqual(result["statut"], "données insuffisantes")
                self.assertNotIn("ordre", result)

    def test_two_pages_required_once_each(self):
        pages = [page(), page(association_id=2)]
        for i, part in enumerate(pages):
            part["page"].update(number=i, totalPages=2, totalElements=2)
        self.assertEqual(len(gwas.combine(pages)), 2)
        self.assertFalse(gwas.combine(pages[:1]))
        self.assertFalse(gwas.combine(pages[::-1]))
        pages[1]["_embedded"]["associations"][0]["association_id"] = "1"
        self.assertFalse(gwas.combine(pages))

    def test_abstention_is_not_zero_gain(self):
        result = gwas.evaluate({"PAH": (["MONDO:0009861"], gwas.abstention("absent"))})
        self.assertNotIn("gain", result["PAH"])
        self.assertEqual(result["PAH"]["rang_initial"], 1)

    def test_modified_bytes_rejected_before_decode(self):
        reports = {key: {"candidates": [{"id": "X:1"}]} for key in gwas.ARCHIVES}
        with patch.object(gwas, "audit", return_value=reports), patch.object(
                gwas.Path, "read_bytes", return_value=b"invalid"):
            with self.assertRaisesRegex(ValueError, "Archive modifiée"):
                gwas.replay()
