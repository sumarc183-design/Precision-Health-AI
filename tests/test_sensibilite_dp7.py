import hashlib
from io import BytesIO
import unittest
from unittest.mock import patch

import numpy as np

from src.absences_dp7 import lire
from src.qualite_hts import exemple, fictive, panel
from src.sensibilite_dp7 import ecarts, mesurer, pertes, simuler, triplets


class TestSensibilite(unittest.TestCase):
    def test_isolation(self):
        brut = b",A,B,C\nreserve,secret,secret,secret\ndev,0,NA,3\n"
        with patch("src.absences_dp7.float", wraps=float, create=True) as convertir:
            x = lire(BytesIO(brut), hashlib.sha256(brut).hexdigest(), {"dev"}, ["A", "B", "C"])
            self.assertEqual(convertir.call_count, 3)
        np.testing.assert_equal(x, [[np.nan, np.nan, 3]])

    def test_temoins_locaux(self):
        ligne = fictive(1)
        idx = {c: i for i, c in enumerate(ligne)}
        x = np.array([list(ligne.values())] * 3)
        x[0, :8] = np.nan
        x[1:, :9] = np.nan
        x[2, 66:75] = np.nan
        y, _, nb = triplets(x, idx, panel(exemple()))
        self.assertEqual(nb, 5)
        np.testing.assert_allclose(y[0], [[1]*3, [-1]*3])
        self.assertEqual(np.isfinite(y[1]).sum(), 4)
        self.assertFalse(np.isfinite(y[2]).any())

    def test_medianes_et_abstentions(self):
        v = np.tile([0., 1., 5.], (4, 1))
        m = np.array([[False]*3, [True, False, False], [True, True, False], [True]*3])
        n, d = ecarts(v, m, np.median(v, axis=1))
        np.testing.assert_equal(n, [3, 2, 1, 0])
        np.testing.assert_equal(d[:3], [0, 2, 4])
        origines = np.array([0, 0, 1, 1])
        self.assertEqual(mesurer(n, d, origines, 1)["erreur"], 2.5)
        self.assertEqual(mesurer(n, d, origines, 2)["origines"], 1)
        self.assertEqual(mesurer(n, d, origines, 3)["couverture"], .25)
        self.assertIsNone(mesurer(n*0, d, origines, 1)["erreur"])

    def test_blocs_et_valeurs_basses(self):
        v = np.arange(6.).reshape(2, 3)
        blocs = np.array([[0, 1, 2]] * 2)
        rng = np.random.default_rng(42)
        p = pertes("plaque", v, blocs, rng)
        np.testing.assert_equal(p[0], p[1])
        p = pertes("basses", v, blocs, rng)
        np.testing.assert_equal(p < .5, v < 3)

    def test_rejeu_sans_imputation(self):
        y = np.array([[[1., 2., np.nan]], [[0., 1., 2.]]])
        g = np.array([[0, 1, 2]])
        r = simuler(y, g, 2)
        self.assertEqual(r, simuler(y, g, 2))
        self.assertEqual(r["origines_avec_reference"], 1)
        self.assertEqual(r["couverture_naturelle"][2]["couples"], 2)
        self.assertEqual(len(r["simulations"]), 45)
        self.assertEqual(simuler(y[:1], g)["statut"], "données insuffisantes")
