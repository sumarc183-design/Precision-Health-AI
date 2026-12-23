import unittest
from unittest.mock import patch

from src import fonction_voies as app


class EvidenceTests(unittest.TestCase):
    def test_empty_is_distinct_from_incomplete(self):
        meta = dict(symbol="PAH", hgncId="HGNC:8582", total=0, scoreSets=[], offset=0)
        self.assertEqual(app.published_count(meta, "PAH"), 0)
        for changes in (dict(total=1), dict(offset=1), dict(total=False), dict(scoreSets=None)):
            with self.assertRaises(app.InsufficientData):
                app.published_count(dict(meta, **changes), "PAH")
        with self.assertRaises(ValueError):
            app.published_count(meta, "HBB")

    def test_counts_only_strictly_positive_contributions(self):
        rows = [dict(score=0.5, disease=dict(id=f"DEMO_{i}", name="D"), datasourceScores=[
            dict(id="reactome", score=0.1 if i in (0, 4) else 0),
            dict(id="uniprot_literature", score=0.2 if i == 0 else 0),
            dict(id="eva", score=0.3)]) for i in range(20)]
        payload = dict(data=dict(meta=dict(dataVersion=dict(year="26", month="09")),
            target=dict(id=app.TARGETS["PAH"][0], approvedSymbol="PAH",
                        associatedDiseases=dict(count=20, rows=rows))))
        self.assertEqual(app.pathways(payload, "PAH"), {
            "candidates": 20, "reactome": 2, "rangs_reactome": [1, 5],
            "dont_uniprot": 1, "dont_eva": 2})
        rows[0]["datasourceScores"] = []
        with self.assertRaises(app.InsufficientData):
            app.pathways(payload, "PAH")

    def test_wrong_publication_rejected(self):
        with patch.object(app, "verified", return_value={"result": {"uids": ["2"]}}):
            with self.assertRaises(ValueError):
                app.check_publication()

    def test_absence_from_both_lists_does_not_establish_independence(self):
        notice = {"result": {"uids": ["19036622"], "19036622": {"uid": "19036622"}}}
        with patch.object(app, "verified", return_value=notice), patch.object(
                app, "publications", return_value=({"42"}, {"43"})):
            result = app.check_publication()
        self.assertFalse(result["cite_uniprot"] or result["lie_clinvar"])
        self.assertFalse(result["independance_etablie"])

    def test_failed_digest_is_not_an_empty_search(self):
        with patch.object(app, "verified", side_effect=ValueError("empreinte")):
            with self.assertRaisesRegex(ValueError, "empreinte"):
                app.audit()
