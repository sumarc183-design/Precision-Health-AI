import copy
import unittest
from unittest.mock import patch

from src import sources_candidats_ot as audit


class CandidateSources(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(score=0.8, disease=dict(id="DEMO_2", name="A"), datasourceScores=[
                dict(id="uniprot_literature", score=.2), dict(id="uniprot_variants", score=.3),
                dict(id="eva", score=.5)]),
            dict(score=0.4, disease=dict(id="DEMO_1", name="B"), datasourceScores=[
                dict(id="eva_somatic", score=1), dict(id="uniprot_variants", score=0)]),
        ]
        self.payload = dict(data=dict(meta=dict(dataVersion=dict(year="26", month="09")),
            target=dict(id=audit.TARGETS["PAH"][0], approvedSymbol="PAH",
                        associatedDiseases=dict(count=2, rows=self.rows))))

    def test_order_and_source_categories(self):
        before = copy.deepcopy(self.payload)
        report = audit.describe(self.payload, "PAH")
        self.assertEqual(self.payload, before)
        self.assertEqual([r["id"] for r in report["candidates"]], ["DEMO:2", "DEMO:1"])
        self.assertEqual([report[k] for k in ("uniprot", "eva", "les_deux", "aucune_des_deux")],
                         [1, 1, 1, 1])

    def test_missing_evidence_is_not_a_zero_score(self):
        for sources in ([], None, [None], [dict(id="eva", score=True)]):
            self.rows[0]["datasourceScores"] = sources
            with self.assertRaises(audit.InsufficientData):
                audit.describe(self.payload, "PAH")

    def test_duplicated_source_and_wrong_target_fail(self):
        self.rows[0]["datasourceScores"] *= 2
        with self.assertRaisesRegex(ValueError, "répétée"):
            audit.describe(self.payload, "PAH")
        self.payload["data"]["target"]["approvedSymbol"] = "HBB"
        with self.assertRaisesRegex(ValueError, "Symbole"):
            audit.describe(self.payload, "PAH")

    def test_hash_failure_precedes_analysis(self):
        with patch.object(audit.Path, "read_bytes", return_value=b"{}"), \
                patch.object(audit, "describe") as describe:
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                audit.audit()
            describe.assert_not_called()
