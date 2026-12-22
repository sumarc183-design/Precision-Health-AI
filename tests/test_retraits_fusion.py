import unittest
from copy import deepcopy

from src.retraits_fusion import audit, withdrawals

if __package__:
    from .test_fusion_preuves import example
else:
    from test_fusion_preuves import example


class WithdrawalTests(unittest.TestCase):
    def test_isolated_removals(self):
        report = {"a": {"b": 1, "c": [2, 3]}, "d": None}
        results = dict(withdrawals(report))
        self.assertEqual(len(results), 3)
        self.assertEqual(results["a", "c"], {"a": {"b": 1}, "d": None})
        self.assertEqual(results["d", ], {"a": report["a"]})

    def test_no_interpretable_baseline(self):
        for report in (None, {}, dict(example(), niveau_de_preuve=None)):
            self.assertEqual(audit("HBB", report)["statut"], "données insuffisantes")

    def test_missing_simulation_does_not_mask_losses(self):
        report = example()
        report["piste"] = "description fictive"
        report["contexte_gene_maladie"]["disease"]["name"] = "libellé fictif"
        before = deepcopy(report)
        groups = audit("HBB", report)["champs"]
        self.assertEqual(report, before)
        self.assertCountEqual(groups["jointure"], ["statut", "allele"])
        self.assertCountEqual(groups["sans_effet_sur_statut"],
                              ["piste", "contexte_gene_maladie.disease.name"])
        self.assertIn("niveau_de_preuve.statut_de_revue", groups["m1"])
        self.assertIn("contexte_gene_maladie.datasourceScores", groups["m2"])
        self.assertEqual(len(groups["m1"]), 10)
        self.assertEqual(len(groups["m2"]), 7)
