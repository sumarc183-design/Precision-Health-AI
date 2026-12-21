import json
import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    from src import comparaison_aval as comparison


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class ComparisonTests(unittest.TestCase):
    def case(self, loss=True):
        return comparison.compare([[1, -1, 0, 0], [0, 1, -1, 0], [0, 0, 1, -1]],
                                  {"in": (0, 1), "x": (0, 1), "r": (0, 2), "out": (0, 2)},
                                  {"x": "X"}, "X", "r", established_loss=loss)

    def test_synthetic_contrasts(self):
        report = comparison.demo()
        json.dumps(report, allow_nan=False)
        expected = {"sans_secours": (True, 0, 0), "partiel": (False, 2, 2),
                    "complet": (False, 10, 10), "sans_sortie": (False, 2, 0)}
        self.assertEqual(set(report["cas"]), set(expected))
        for name, (loss, ceiling, capacity) in expected.items():
            case = report["cas"][name]
            self.assertEqual(case["statut"], "mesurable")
            self.assertFalse(case["perte_graphe"])
            self.assertEqual(case["perte_graphe_sans_cible"], loss)
            self.assertEqual([row["activite_pct"] for row in case["profil"]], [100, 0, 1, 5, 10, 25, 50])
            self.assertEqual(case["profil"][1]["plafond_local"], ceiling)
            self.assertEqual(case["profil"][1]["capacite"], capacity)

    def test_abstain_before_solving(self):
        with patch.object(comparison, "downstream") as solver:
            self.assertEqual(self.case(False), {"statut": "données insuffisantes"})
            solver.assert_not_called()

    def test_solver_error_is_preserved(self):
        with patch("src.flux_aval.interval", return_value={"erreur": "échec"}):
            report = self.case()
        self.assertEqual(report["statut"], "non mesurable")
        self.assertNotIn("perte_flux", report)
        self.assertEqual(report["profil"][1]["erreur"], "échec")

    def test_impossible_capacity_and_wrong_order_are_rejected(self):
        for change in ({"capacite": 2}, {"activite_pct": 5}, {"capacite": float("nan")}):
            result = self.case()
            result["profil"][0].update(change)
            with patch.object(comparison, "downstream", return_value=result):
                with self.assertRaises(ValueError):
                    self.case()
