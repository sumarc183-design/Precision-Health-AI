import unittest
from unittest.mock import patch

import numpy as np

from src import comparaison_modeles_dp7 as m


class TestModeles(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[-3., 1], [-1, 2], [1, 2], [3, 5], [2, 1], [-2, 3]])
        self.y = np.array([[1., 5], [1, 2], [7, np.nan], [3, 4], [2, 1], [4, 3]])
        self.g = np.repeat([0, 1, 2], 2)

    def test_primal_et_acp(self):
        r = m.corrections(self.x[:4], self.x[4:], self.y[:4], self.g[:4], 0)
        a, b = m.base.standardiser(self.x[:4], self.x[4:])
        med = np.array([2., 4.])
        attendu = med + b @ np.linalg.solve(a.T @ a + 20 * np.eye(2),
                                             a.T @ np.nan_to_num(self.y[:4] - med))
        np.testing.assert_allclose(r["forte"], attendu)
        np.testing.assert_allclose(r["acp"], attendu)
        np.testing.assert_equal(r["mediane"][0], med)

    def test_chaque_prediction_independante_des_autres_profils_ecartes(self):
        def calcul(z):
            return m.corrections(self.x[:4], z, self.y[:4], self.g[:4], 1)
        complet = calcul(self.x[4:])
        for nom, pred in calcul(self.x[4:5]).items():
            np.testing.assert_allclose(pred[0], complet[nom][0])

    def test_residus_de_groupe_et_permutation_interne(self):
        y = self.g[:, None].astype(float)
        r = m.corrections(self.x, self.x[:2], y, self.g, 0)
        np.testing.assert_allclose(r["groupes"], r["mediane"])
        np.testing.assert_allclose(r["forte"], r["permutation"])

    def test_couverture_et_exclusion(self):
        r = m.comparer(self.x, self.y, self.g)
        self.assertEqual([p["couples"] for p in r["plis"]], [4, 3, 4])
        self.assertEqual(r, m.comparer(self.x, self.y, self.g))
        self.y[:2] += 10
        s = m.comparer(self.x, self.y, self.g)
        self.assertAlmostEqual(r["plis"][0]["biais"] - s["plis"][0]["biais"], 10)

    def test_abstention(self):
        self.y[2:, 0] = np.nan
        self.assertEqual(m.comparer(self.x, self.y, self.g)["statut"], "données insuffisantes")
        with patch.object(m.base, "autorise", return_value=False), patch.object(
                m.base, "charger_dp7") as charger:
            self.assertEqual(m.execution(None)["statut"], "données insuffisantes")
            charger.assert_not_called()

    def test_echec_reproduction(self):
        y = np.repeat(self.y[:, :, None], 3, axis=2)
        with patch.object(m.base, "autorise", return_value=True), patch.object(
                m.base, "charger_dp7", return_value=(self.x, y, self.g, None)):
            r = m.execution(None)
            self.assertIsNone(r["piste"])
            self.assertEqual(r["statut"], "interprétation suspendue")
