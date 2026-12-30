import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    import numpy as np
    from src import apprentissage_top10_dp7 as rang


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class ApprentissageTopDix(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[-1.], [1.], [-1.], [1.]])
        v = np.arange(20, dtype=float)
        self.y = np.array([v, -v, v, -v])
        self.g = np.array(["a", "a", "b", "b"])

    def test_tache_directe_et_sens_du_tri(self):
        m, f = rang.previsions(self.x, self.y, self.g)
        np.testing.assert_allclose(f, -.5)
        r = rang.top.comparer_ordres(self.y, {"arn": m, "freq": f}, self.g, "arn", "freq")
        self.assertEqual(r["precision"], {"arn": 1., "freq": .5, "echange": 0.})
        self.assertEqual(r["delta"], .5)
        self.assertTrue(r["piste"])

    def test_pli_insensible_aux_reponses_ecartees(self):
        avant = rang.previsions(self.x, self.y, self.g)
        self.y[:2] *= -1
        self.y[0, :3] = np.nan
        apres = rang.previsions(self.x, self.y, self.g)
        for a, b in zip(avant, apres, strict=True):
            np.testing.assert_array_equal(a[:2], b[:2])

    def test_absence_exclue_du_denominateur_et_sortie_inconnue(self):
        self.y[1, 0] = np.nan
        self.y[:2, 19] = np.nan
        m, f = rang.previsions(self.x, self.y, self.g)
        self.assertEqual(f[2, 0], -1)
        self.assertTrue(np.isnan(m[2, 19]))
        r = rang.top.comparer_ordres(self.y, {"arn": m, "freq": f}, self.g, "arn", "freq")
        self.assertEqual(r["statut"], "données insuffisantes")

    def test_egalites_fractionnaires(self):
        self.y[:] = self.y[0]
        self.y[:, 9:13] = 9
        m, f = rang.previsions(self.x, self.y, self.g)
        np.testing.assert_allclose(f[:, 9:13], -.25)
        np.testing.assert_allclose(m, f)

    def test_refus_pli_sans_variation(self):
        self.y[1] = 1
        self.assertIsNone(rang.previsions(self.x, self.y, self.g))

    def test_pas_de_lecture_si_plan_modifie(self):
        with patch.object(rang.base, "autorise", return_value=False), \
                patch.object(rang.app, "panel_verifie") as lecture:
            self.assertEqual(rang.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()

    def test_aucun_ajustement_si_ecart_historique(self):
        panel = self.y, {}, self.g, self.x
        with patch.object(rang.base, "autorise", return_value=True), \
                patch.object(rang.app, "panel_verifie", return_value=panel), \
                patch.object(rang, "previsions") as calcul:
            self.assertEqual(rang.execution(None)["statut"], "données insuffisantes")
            calcul.assert_not_called()
