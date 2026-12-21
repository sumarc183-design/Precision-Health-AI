import unittest
from importlib.util import find_spec

if find_spec("scipy"):
    from src.flux_aval import downstream
    from src.reference_aval import reference_profile


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class ReferenceTests(unittest.TestCase):
    def setUp(self):
        # A → 2 B, puis 2 B → C. Une entrée indépendante fournit aussi C.
        self.matrix = [[1, -1, 0, 0, 0],
                       [0, 2, -2, 0, 0],
                       [0, 0, 1, 1, -1]]
        self.bounds = {"in": (0, 10), "main": (0, 8), "read": (-10, 10),
                       "second": (0, 10), "out": (0, 10)}

    def run_model(self, method=reference_profile, reverse=False, loss=True):
        return method(self.matrix, self.bounds, {"main": "X"}, "X", "read",
                      established_loss=loss, reverse=reverse)

    def test_reverse_path_cannot_supply_own_substrate(self):
        original = self.run_model(downstream)
        result = self.run_model()
        self.assertFalse(original["perte_graphe"])
        self.assertTrue(result["perte_graphe"])
        self.assertTrue(result["plafond_nul_apres_coupure"])
        for ref, flux in zip(result["profil"], original["profil"], strict=True):
            self.assertAlmostEqual(ref["plafond_local"], flux["capacite"])
            self.assertEqual(ref["acces_sans_cible"], ref["activite_pct"] != 0)

    def test_inverse_target_and_asymmetric_coefficients(self):
        self.matrix[1][2], self.matrix[2][2] = 4, -1
        self.bounds["read"] = (-10, 0)
        result = self.run_model(reverse=True)
        self.assertTrue(result["perte_graphe"])
        self.assertEqual(result["profil"][0]["plafond_local"], 4)
        self.assertEqual(result["profil"][1]["plafond_local"], 0)

    def test_product_disposal_and_target_limits(self):
        self.bounds["out"] = (0, 3)
        self.assertEqual(self.run_model()["profil"][0]["plafond_local"], 3)
        self.bounds["read"] = (-10, 2)
        self.assertEqual(self.run_model()["profil"][0]["plafond_local"], 2)

    def test_independent_supply_with_negative_sign(self):
        self.matrix[2][3], self.matrix[1][3] = 0, -1
        self.bounds["second"] = (-4, 0)
        result = self.run_model()
        self.assertFalse(result["perte_graphe"])
        self.assertEqual(result["profil"][1]["plafond_local"], 2)

    def test_positive_ceiling_is_not_a_feasibility_claim(self):
        self.matrix.append([0, 1, 0, 0, 0])
        self.assertEqual(self.run_model()["profil"][0]["plafond_local"], 8)
        self.assertEqual(self.run_model(downstream)["statut"], "non informatif")

    def test_no_initial_supply_is_not_a_loss(self):
        self.bounds["in"] = (0, 0)
        self.assertIsNone(self.run_model()["perte_graphe"])
        self.bounds["out"] = (0, 0)
        self.assertIsNone(self.run_model()["plafond_nul_apres_coupure"])

    def test_abstention_and_invalid_model(self):
        missing = {"statut": "données insuffisantes"}
        self.assertEqual(self.run_model(loss=False), missing)
        self.bounds["in"] = (1, 10)
        self.assertEqual(self.run_model(), missing)
        self.matrix[0][0] = float("nan")
        with self.assertRaises(ValueError):
            self.run_model()
