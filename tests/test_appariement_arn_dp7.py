import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    import numpy as np
    from src import appariement_arn_dp7 as app


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class AppariementTests(unittest.TestCase):
    def setUp(self):
        self.groupes = ["a", "a", "b", "b", "b"]
        self.y = np.array([[0, 1], [1, 0], [1, 0], [0, 1], [0, 1]], dtype=float)
        self.pred = {k: np.zeros_like(self.y) for k in app.ordre.REFERENCES}
        self.pred["forte"] = self.y.copy()

    def bilan(self):
        return app.comparer(self.y, self.pred, self.groupes)

    def test_autres_profils_uniquement_et_poids_par_origine(self):
        r = self.bilan()
        self.assertEqual(r["echanges"], 8)
        self.assertEqual(r["accords"]["mediane"], .5)
        self.assertAlmostEqual(r["accord_echange"], .2)
        self.assertAlmostEqual(r["delta"], .8)
        self.assertEqual(r["retraits"], [2/3, 1])
        self.assertTrue(r["piste"])

    def test_ordre_commun_sans_specificite(self):
        self.pred["forte"][:] = [0, 1]
        r = self.bilan()
        self.assertEqual(r["egalites"], 5)
        self.assertEqual(r["delta"], 0)
        self.assertFalse(r["piste"])

    def test_perte_dans_un_groupe(self):
        self.pred["forte"][:2] = self.y[:2][::-1]
        r = self.bilan()
        self.assertEqual(r["degradations"], 2)
        self.assertEqual(r["retraits"][0], -1)
        self.assertFalse(r["piste"])

    def test_masque_propre_a_la_cible(self):
        self.y = np.column_stack((self.y, [np.nan, 2, 2, 2, 2]))
        self.pred = {k: np.column_stack((v, np.full(5, 2))) for k, v in self.pred.items()}
        self.assertEqual(self.bilan()["paires"], 13)
        self.pred["forte"][0, 2] = np.nan
        self.assertEqual(self.bilan()["motif"], "prédiction échangée absente")

    def test_groupe_isole_ou_mediane_variable(self):
        self.groupes[-1] = "c"
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")
        self.groupes[-1] = "b"
        self.pred["mediane"][1, 0] = 3
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")

    def test_absence_de_paires_et_de_prediction(self):
        self.y[0] = [1, 1]
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")
        self.y[0] = [0, 1]
        self.pred["forte"][0, 1] = np.nan
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")

    def test_aucun_chargement_sans_plan(self):
        with patch.object(app.base, "autorise", return_value=False), \
                patch.object(app.base, "charger_dp7") as charger:
            self.assertEqual(app.execution(None)["statut"], "données insuffisantes")
            charger.assert_not_called()
