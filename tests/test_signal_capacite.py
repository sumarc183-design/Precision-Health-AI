import unittest
from copy import deepcopy
from importlib.util import find_spec

if find_spec("scipy"):
    from src.comparaison_aval import demo
    from src.signal_capacite import rank_from_capacity


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class SignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = demo()["cas"]

    def rank(self, report, axis="capacite/observee/direct", gene="X"):
        profiles = {"DEMO:1": {axis: 1}, "DEMO:2": {axis: -1}}
        return rank_from_capacity(list(profiles), [], profiles, report, gene)

    def test_computed_capacity_changes_the_order_without_truth(self):
        for name in ("sans_secours", "partiel", "sans_sortie"):
            result = self.rank(self.cases[name])
            self.assertEqual(result["ordre"], ["DEMO:2", "DEMO:1"])
            self.assertEqual(result["signal"], {"capacite/observee/direct": -1})

    def test_full_bypass_or_only_zero_has_no_signal(self):
        report = deepcopy(self.cases["complet"])
        self.assertEqual(self.rank(report)["statut"], "données insuffisantes")
        report["profil"][1]["capacite"] = 0
        self.assertNotIn("ordre", self.rank(report))

    def test_gene_direction_and_quantity_must_match(self):
        report = self.cases["partiel"]
        for result in (self.rank(report, gene="Y"), self.rank(report, "capacite/observee/inverse"),
                       self.rank(report, "concentration/observee/direct"),
                       self.rank(dict(report, contraintes=["observee"]))):
            self.assertEqual(result["statut"], "données insuffisantes")

    def test_missing_duplicate_or_inconsistent_rows_abstain(self):
        for change in ({"capacite": True}, {"capacite": float("nan")}, {"capacite": 7},
                       {"activite_pct": 5}, {"erreur": "solveur"}):
            report = deepcopy(self.cases["partiel"])
            report["profil"][2].update(change)
            self.assertNotIn("ordre", self.rank(report))
        report["profil"].pop()
        self.assertNotIn("ordre", self.rank(report))

    def test_order_of_levels_is_irrelevant(self):
        report = deepcopy(self.cases["partiel"])
        expected = self.rank(report)
        report["profil"].reverse()
        self.assertEqual(self.rank(report), expected)
