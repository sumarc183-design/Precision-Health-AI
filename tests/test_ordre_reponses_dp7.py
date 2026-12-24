import unittest
from itertools import combinations
from unittest.mock import patch

import numpy as np

from src import ordre_reponses_dp7 as ordre


class TestOrdreReponses(unittest.TestCase):
    def test_equivalence_avec_enumeration_et_ex_aequo(self):
        rng = np.random.default_rng(42)
        for n in range(2, 30):
            y = rng.integers(0, 5, n)
            p = rng.integers(0, 4, n)
            directs = []
            for i, j in combinations(range(n), 2):
                if y[i] != y[j]:
                    signe = np.sign((y[i] - y[j]) * (p[i] - p[j]))
                    directs.append((1 + signe) / 2)
            total = ordre.paires_distinctes(y)
            self.assertEqual(total, len(directs))
            if total:
                self.assertAlmostEqual(ordre.accord(y, p, total), np.mean(directs))

    def test_moins_derreur_mais_ordre_inverse(self):
        y = np.array([[1., 2.], [1., 2.]])
        proche = y[:, ::-1]
        eloigne = y + 100
        self.assertLess(np.abs(proche - y).mean(), np.abs(eloigne - y).mean())
        pred = dict.fromkeys(ordre.REFERENCES, eloigne)
        pred["forte"] = proche
        r = ordre.comparer(y, pred, [0, 1])
        self.assertFalse(r["piste"])
        self.assertEqual(r["delta"], -1)

    def test_origines_a_poids_egal_et_pas_dimputation(self):
        y = np.array([[1., 2., 3., 4.], [1., 2., np.nan, np.nan]])
        pred = dict.fromkeys(ordre.REFERENCES, np.zeros_like(y))
        pred["forte"] = np.array([[1., 2., 3., 4.], [2., 1., np.nan, np.nan]])
        r = ordre.comparer(y, pred, [1, 2])
        self.assertEqual(r["paires"], 7)
        self.assertEqual(r["delta"], 0)
        self.assertEqual(r["retraits"], [-0.5, 0.5])
        self.assertEqual(r["groupes_ameliores"], 1)
        pred["forte"][1, 0] = np.nan
        self.assertEqual(ordre.comparer(y, pred, [1, 2])["statut"], "données insuffisantes")

    def test_tous_les_temoins_comptent(self):
        y = np.array([[1., 2.], [1., 2.]])
        pred = dict.fromkeys(ordre.REFERENCES, np.zeros_like(y))
        pred["forte"] = y
        self.assertTrue(ordre.comparer(y, pred, [0, 1])["piste"])
        pred["permutation"] = y
        self.assertFalse(ordre.comparer(y, pred, [0, 1])["piste"])
        y[0, :] = 1.
        self.assertEqual(ordre.comparer(y, pred, [0, 1])["statut"], "données insuffisantes")

    def test_pas_de_fuite_du_groupe_reserve(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(12, 4))
        y = rng.normal(size=(12, 7))
        groupes = np.repeat([0, 1, 2], 4)
        a = ordre.previsions(x, y, groupes)
        y[:4] += 1000
        b = ordre.previsions(x, y, groupes)
        for nom in ordre.REFERENCES:
            np.testing.assert_array_equal(a[nom][:4], b[nom][:4])
        y[4:, 0] = np.nan
        self.assertIsNone(ordre.previsions(x, y, groupes))

    def test_plan_avant_chargement(self):
        with patch.object(ordre.base, "autorise", return_value=False), patch.object(
                ordre.base, "charger_dp7") as lecture:
            self.assertEqual(ordre.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()
