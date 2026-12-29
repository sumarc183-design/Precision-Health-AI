import unittest
from importlib.util import find_spec
from itertools import product
from unittest.mock import patch

if find_spec("scipy"):
    import numpy as np
    from src import top10_dp7 as top


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class TopDixTests(unittest.TestCase):
    def setUp(self):
        a = np.arange(20, dtype=float)
        self.y = np.array([a, -a, a, -a, a])
        self.groupes = ["a", "a", "b", "b", "b"]
        self.pred = {k: np.zeros_like(self.y) for k in top.app.ordre.REFERENCES}
        self.pred["forte"] = self.y.copy()

    def bilan(self):
        return top.comparer(self.y, self.pred, self.groupes)

    def test_coupure_sans_biais_de_colonne(self):
        v = np.array([1., 0., 1., 1., 3.])
        attendu = [1/3, 1, 1/3, 1/3, 0]
        np.testing.assert_allclose(top.poids(v, 2), attendu)
        np.testing.assert_allclose(top.poids(v[::-1], 2), attendu[::-1])
        self.assertEqual(top.poids(v, 0).sum(), 0)

    def test_appariement_et_bornes_sans_absence(self):
        r = self.bilan()
        self.assertEqual(r["precision"]["echange"], .2)
        self.assertEqual(r["delta"], .5)
        self.assertEqual(r["panel_complet"]["bornes"], [.5, .5])
        self.assertTrue(r["piste"])

    def test_bornes_contre_toutes_les_completions_extremes(self):
        y = np.arange(16, dtype=float)
        y[[0, 7, 14]] = np.nan
        f = np.arange(16, dtype=float)
        m = f[::-1]
        valeurs = []
        for choix in product((-10, 30), repeat=3):
            z = y.copy()
            z[~np.isfinite(y)] = choix
            premiers = set(np.argsort(z)[:10])
            valeurs.append((len(premiers & set(range(10))) -
                            len(premiers & set(range(6, 16)))) / 10)
        np.testing.assert_allclose(top.sensibilite(y, f, m)[2:], [min(valeurs), max(valeurs)])
        np.testing.assert_allclose(top.sensibilite(y, f, f)[2:], [0, 0])

    def test_sortie_absente_partout_suspend_les_bornes(self):
        self.y[:, 0] = np.nan
        r = self.bilan()
        self.assertIn("precision", r)
        self.assertEqual(r["panel_complet"]["statut"], "données insuffisantes")

    def test_abstention_ou_predicteur_manquant(self):
        self.y[0, :10] = np.nan
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")
        self.y[0, 0] = 0
        self.pred["forte"][0, 2] = np.nan
        self.assertEqual(self.bilan()["motif"], "prédiction échangée absente")

    def test_un_groupe_ne_suffit_pas(self):
        self.pred["forte"][:2] *= -1
        r = self.bilan()
        self.assertGreater(r["delta"], 0)
        self.assertFalse(r["piste"])
        self.assertEqual(r["degradations"], 2)

    def test_plan_requis_avant_lecture(self):
        with patch.object(top.base, "autorise", return_value=False), \
                patch.object(top.app, "panel_verifie") as lecture:
            self.assertEqual(top.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()
