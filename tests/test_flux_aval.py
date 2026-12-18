import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    from src.flux_aval import downstream


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class DownstreamTests(unittest.TestCase):
    def setUp(self):
        # A entre, deux voies A → B alimentent la réaction observée B → C.
        self.matrix = [[1, -1, -1, 0, 0],
                       [0,  1,  1, -1, 0],
                       [0,  0,  0, 1, -1]]
        self.bounds = {"in": (0, 10), "main": (0, 8), "other": (0, 2),
                       "readout": (0, 10), "out": (0, 10)}

    def run_case(self, target="readout", loss=True, reverse=False):
        return downstream(self.matrix, self.bounds, {"main": "X"}, "X", target,
                          established_loss=loss, reverse=reverse)

    def test_partial_bypass_preserves_access_but_limits_capacity(self):
        result = self.run_case()
        self.assertEqual(result["statut"], "mesurable")
        self.assertFalse(result["perte_graphe"])
        self.assertFalse(result["perte_flux"])
        self.assertAlmostEqual(result["baisse_relative_a_zero"], 0.8)
        for row in result["profil"]:
            self.assertTrue(row["graphe_accessible"])
            self.assertAlmostEqual(row["capacite"], 2 + 8 * row["activite_pct"] / 100)

    def test_full_bypass_no_change(self):
        self.bounds["other"] = (0, 10)
        result = self.run_case()
        self.assertFalse(result["perte_graphe"])
        self.assertEqual(result["baisse_relative_a_zero"], 0)

    def test_dead_end_byproduct_prevents_use_of_apparent_bypass(self):
        # La voie de secours produit aussi D, sans aucune sortie pour D.
        self.matrix.append([0, 0, 1, 0, 0])
        result = self.run_case()
        self.assertFalse(result["perte_graphe"])
        self.assertTrue(result["perte_flux"])
        self.assertEqual(result["profil"][0]["capacite"], 8)
        self.assertEqual(result["profil"][1]["capacite"], 0)

    def test_export_only_is_not_a_source(self):
        self.bounds["in"] = (-10, 0)
        self.assertEqual(self.run_case(), {"statut": "données insuffisantes"})

    def test_non_finite_model_is_rejected(self):
        self.matrix[0][0] = float("nan")
        with self.assertRaisesRegex(ValueError, "Matrice"):
            self.run_case()

    def test_no_bypass_both_detect_loss(self):
        self.bounds["other"] = (0, 0)
        result = self.run_case()
        self.assertTrue(result["perte_flux"])
        self.assertTrue(result["perte_graphe"])
        self.assertTrue(result["profil"][2]["graphe_accessible"])

    def test_reverse_direction(self):
        self.matrix[1][3], self.matrix[2][3] = 1, -1
        for high in (0, 10):
            self.bounds["readout"] = (-10, high)
            self.assertAlmostEqual(self.run_case(reverse=True)["baisse_relative_a_zero"], 0.8)

    def test_invalid_or_missing_observation(self):
        with self.assertRaisesRegex(ValueError, "directement"):
            self.run_case("main")
        for result in (self.run_case(loss=False), self.run_case("missing"),
                       self.run_case("out"), self.run_case(reverse=True)):
            self.assertEqual(result, {"statut": "données insuffisantes"})

    def test_no_initial_flux_is_not_a_loss(self):
        self.bounds["out"] = (0, 0)
        result = self.run_case()
        self.assertEqual(result["statut"], "non informatif")
        self.assertNotIn("perte_flux", result)

    def test_solver_failure_is_not_a_loss(self):
        with patch("src.flux_aval.interval", return_value={"erreur": "échec"}):
            result = self.run_case()
        self.assertEqual(result["statut"], "non mesurable")
        self.assertEqual(len(result["profil"]), 7)
        self.assertNotIn("perte_flux", result)
