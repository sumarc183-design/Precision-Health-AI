import unittest

from src.check_pharmcat_demo import check_contrast


class PharmcatContrastTests(unittest.TestCase):
    def test_requires_an_observed_call_and_an_observed_abstention(self):
        called = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [{"name": "appel simulé"}],
            "matchData": {"missingPositions": []},
        }]}
        missing = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [],
            "matchData": {"missingPositions": [{"position": 101}]},
        }]}

        check_contrast(called, missing)
        with self.assertRaisesRegex(ValueError, "positions manquantes"):
            check_contrast(missing, missing)
        with self.assertRaisesRegex(ValueError, "abstention non démontrée"):
            check_contrast(called, called)
