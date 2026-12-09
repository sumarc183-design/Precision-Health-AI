import unittest

from src.check_pharmcat_demo import check_clinpgx_variant, check_contrast


class PharmcatContrastTests(unittest.TestCase):
    def test_clinpgx_requires_matching_reference_assembly_and_alleles(self):
        location = {
            "assembly": "GRCh38",
            "begin": 99672916,
            "end": 99672916,
            "sequence": {"name": "[GRCh38]chr7"},
            "referenceAllele": "T",
            "variantAlleles": ["C"],
        }
        variant = {
            "id": "PA166157267",
            "version": 7,
            "symbol": "rs776746",
            "relatedGenes": [{"symbol": "CYP3A5"}],
            "locations": [location],
        }
        check_clinpgx_variant({"data": variant})
        for field, value in (("assembly", "GRCh37"), ("referenceAllele", "C")):
            with self.subTest(field=field):
                variant["locations"] = [{**location, field: value}]
                with self.assertRaisesRegex(ValueError, "GRCh38 incompatible"):
                    check_clinpgx_variant({"data": variant})

    def test_requires_an_observed_call_and_an_observed_abstention(self):
        called = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*1"}],
            "matchData": {"missingPositions": []},
        }]}
        missing = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [],
            "matchData": {"missingPositions": [{"position": 101}]},
        }]}

        variant = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*3"}],
            "matchData": {"missingPositions": []},
        }]}
        check_contrast(called, missing, variant)
        with self.assertRaisesRegex(ValueError, "positions manquantes"):
            check_contrast(missing, missing, variant)
        with self.assertRaisesRegex(ValueError, "abstention non démontrée"):
            check_contrast(called, called, variant)
        with self.assertRaisesRegex(ValueError, r"diplotype attendu \*1/\*3"):
            check_contrast(called, missing, called)
