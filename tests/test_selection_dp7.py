import unittest
from unittest.mock import patch

import numpy as np

from src import selection_dp7 as s


class TestSelection(unittest.TestCase):
    def setUp(self):
        self.y = np.array([[0., 0., 0.], [1., 1., 1.], [0., np.nan, np.nan],
                           [np.nan, 1., 1.]])
        self.a = np.tile([3., 0., 0.], (4, 1))
        self.b = np.tile([0., 3., 3.], (4, 1))
        self.g = [1, 1, 1, 2]

    def test_equivalence_toutes_les_paires_et_inversion(self):
        r = s.redistribution(self.y, self.a, self.b, self.g)
        d = np.abs(self.a - self.y) - np.abs(self.b - self.y)
        brut = [ligne[masque].mean() - ligne.mean()
                for ligne in d[:2] for masque in np.isfinite(self.y)]
        self.assertAlmostEqual(r["deplacement"], np.mean(brut))
        self.assertEqual(r["inversions"], 1)
        self.assertEqual(r["completes"], 2)
        self.assertAlmostEqual(r["groupes"][0]["absence"], 2 / 9)

    def test_masque_sans_effet(self):
        r = s.redistribution(self.y, self.b, self.b, self.g)
        self.assertEqual(r["extremes"], [0., 0.])
        self.assertIsNone(r["inversions"])

    def test_aucun_remplacement(self):
        self.a[2, 1] = np.nan
        self.assertEqual(s.redistribution(self.y, self.a, self.b, self.g)["statut"],
                         "données insuffisantes")
        self.y[2] = np.nan
        self.assertEqual(s.redistribution(self.y, self.b, self.b, self.g)["statut"],
                         "données insuffisantes")

    def test_plan_avant_lecture(self):
        with patch.object(s.base, "autorise", return_value=False), patch.object(
                s.base, "charger_dp7") as lecture:
            self.assertEqual(s.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()
