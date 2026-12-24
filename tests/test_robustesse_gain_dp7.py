import unittest
from unittest.mock import patch

import numpy as np

from src import robustesse_gain_dp7 as r


class TestRobustesseGain(unittest.TestCase):
    def test_extremes_atteignables_et_poids_panel(self):
        y = np.array([[1., np.nan, np.nan], [2., 4., 1.]])
        a = np.array([[0., 4., 6.], [2., 3., 1.]])
        b = np.array([[1., 5., 3.], [4., 6., 1.]])
        intervalle = r.bornes(y, a, b)
        self.assertEqual(intervalle["absents"], 2)
        self.assertEqual(intervalle["seuil_absents"], 1.)
        for cle, remplissage in (("inferieure", a), ("superieure", b)):
            complet = np.where(np.isnan(y), remplissage, y)
            self.assertAlmostEqual(intervalle[cle],
                                   (np.abs(a - complet) - np.abs(b - complet)).mean())
        self.assertGreater(intervalle["superieure"], 0)

    def test_aucune_absence(self):
        y = np.array([[1., 2.]])
        s = r.bornes(y, y, y + 1)
        self.assertEqual(s["inferieure"], s["superieure"])
        self.assertIsNone(s["seuil_absents"])

    def test_sortie_absente_en_apprentissage(self):
        a, b = r.prediction(np.array([[np.nan, 2.], [np.nan, 1.]]), np.eye(2))
        y = np.ones_like(a)
        self.assertTrue(r.bilan(y, a, b, np.arange(2))["fragile"])
        y[:, 0] = np.nan
        self.assertEqual(r.bilan(y, a, b, np.arange(2))["statut"], "descriptif")
        self.assertEqual(r.bornes(y, a, b)["statut"], "données insuffisantes")

    def test_pertes_sans_modification_des_cibles(self):
        x = np.arange(8.)[:, None]
        triplets = np.ones((8, 10, 3))
        triplets[:, 0] = -1
        g = np.repeat([0, 1], 4)
        copie = triplets.copy()
        s = r.comparer(x, triplets, g, (0., 0.))
        self.assertEqual(s["pertes"][10]["statut"], "non mesurable")
        self.assertEqual(s["pertes"][1]["statut"], "descriptif")
        self.assertEqual(s["pertes"][0]["delta"], 0)
        np.testing.assert_array_equal(triplets, copie)
        self.assertNotIn("pertes", r.comparer(x, triplets, g, (0., 1.)))

    def test_reproduction_des_deux_bras_sur_donnees_synthetiques(self):
        from src.comparaison_modeles_dp7 import comparer
        rng = np.random.default_rng(42)
        x = rng.normal(size=(24, 15))
        y = rng.normal(size=(24, 8, 3))
        y[rng.random(y.shape) < 0.15] = np.nan
        groupes = np.repeat(np.arange(4), 6)
        bilan = comparer(x, r.base.medianes(y), groupes)["bilan"]
        ref = (bilan["forte"]["mae"], bilan["mediane"]["mae"])
        s = r.comparer(x, y, groupes, ref)
        self.assertAlmostEqual(s["pertes"][0]["delta"], ref[0] - ref[1])
        self.assertGreater(s["bornes"]["absents"], 0)

    def test_plan_avant_lecture(self):
        with patch.object(r.base, "autorise", return_value=False), patch.object(
                r.base, "charger_dp7") as lecture:
            self.assertEqual(r.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()
