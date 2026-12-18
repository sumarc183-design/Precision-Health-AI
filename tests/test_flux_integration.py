import unittest
from unittest.mock import patch
from importlib.util import find_spec

if find_spec("scipy") is not None:
    import numpy as np
    from src import flux_integration as flux


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt pour les tests du solveur")
class FluxTests(unittest.TestCase):
    def test_matrix_preserves_exchange_and_signs(self):
        section = """    - id: MAR1
    - metabolites: !!omap
      - MAM1: 1.0
    - lower_bound: 0
    - id: MAR2
    - metabolites: !!omap
      - MAM1: -2
      - MAM2: 1
    - lower_bound: 0
"""
        matrix = flux.matrix(section, ["MAR1", "MAR2"])
        np.testing.assert_array_equal(matrix.toarray(), [[1, -2], [0, 1]])
        with self.assertRaises(ValueError):
            flux.matrix(section, ["MAR2", "MAR1"])
        with self.assertRaises(ValueError):
            flux.matrix(section.replace("MAM2", "MAM1"), ["MAR1", "MAR2"])

    def test_capacity_is_limited_by_the_network(self):
        bounds = {"in": (0, 3), "r": (0, 100), "out": (0, 10)}
        change = flux.scenarios("X", {"r": "X"}, bounds, established_loss=True)
        report = flux.evaluate(np.array([[1, -1, 0], [0, 1, -1]]), bounds, change, False)
        self.assertEqual(report["statut"], "blocage vérifié")
        self.assertTrue(report["uniquement_a_zero"])
        self.assertEqual([row["intervalles"]["r"]["maximum"] for row in report["courbe"]],
                         [3, 0, 1, 3, 3, 3, 3])

    def test_reverse_direction_and_inactive_reference(self):
        bounds = {"in": (0, 3), "r": (-100, 100)}
        change = flux.scenarios("X", {"r": "X"}, bounds, established_loss=True)
        network = np.array([[1, 1]])
        report = flux.evaluate(network, bounds, change, True)
        self.assertEqual(report["courbe"][0]["intervalles"]["r"]["minimum"], -3)
        self.assertEqual(report["statut"], "blocage vérifié")
        self.assertEqual(flux.evaluate(network, bounds, change, False)["statut"], "non informatif")

    def test_both_constraints_apply_in_the_same_scenario(self):
        bounds = {"r1": (0, 100), "r2": (0, 10)}
        change = flux.scenarios("X", {"r1": "X", "r2": "X"}, bounds, established_loss=True)
        report = flux.evaluate(np.array([[1, -1]]), bounds, change, False)
        self.assertEqual(report["courbe"][-1]["intervalles"]["r1"]["maximum"], 5)
        self.assertEqual(report["sens_impossible_pct"], {"r1": [0], "r2": [0]})

    def test_infeasible_and_invalid_solutions_are_reported(self):
        bounds = {"r": (0, 1), "fixed": (1, 1)}
        change = flux.scenarios("X", {"r": "X"}, bounds, established_loss=True)
        report = flux.evaluate(np.array([[1, -1]]), bounds, change, False)
        self.assertEqual(report["statut"], "non mesurable")
        self.assertEqual(len(report["courbe"]), 7)
        with patch.object(flux, "linprog") as solve:
            solve.return_value.success = True
            for vector in ([1, 0], [2, 2], [float("nan"), 1]):
                solve.return_value.x = np.array(vector)
                self.assertIn("erreur", flux.interval(np.array([[1, -1]]), np.array([[0, 1], [0, 1]]), 0))
