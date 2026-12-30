import unittest
from importlib.util import find_spec
from itertools import product
from unittest.mock import patch

if find_spec("scipy"):
    import numpy as np
    from src import robustesse_frequence_dp7 as audit


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class RobustesseFrequence(unittest.TestCase):
    def setUp(self):
        self.f = np.arange(18, dtype=float)
        self.m = self.f[::-1].copy()
        self.y = self.f.copy()
        self.y[[0, 7, 17]] = np.nan

    def test_extremes_par_enumeration_pour_chaque_plafond(self):
        intervalles = audit.enveloppe(self.y, self.f, self.m)
        for plafond in range(11):
            scores = []
            for choix in product((False, True), repeat=3):
                if sum(choix) > plafond:
                    continue
                z = self.y.copy()
                z[np.isnan(z)] = np.where(choix, -1, 100)
                premiers = set(np.argsort(z)[:10])
                scores.append((len(premiers & set(range(10))) -
                               len(premiers & set(range(8, 18)))) / 10)
            np.testing.assert_allclose(intervalles[plafond], [min(scores), max(scores)])

    def test_egalites_et_symetrie(self):
        self.y[10:15] = 10
        self.f[8:12] = 9
        direct = audit.enveloppe(self.y, self.f, self.m)
        inverse = audit.enveloppe(self.y, self.m, self.f)
        np.testing.assert_allclose(direct, -inverse[:, ::-1])
        np.testing.assert_allclose(audit.enveloppe(self.y, self.f, self.f), 0)
        self.assertTrue((np.diff(direct[:, 0]) <= 0).all())
        self.assertTrue((np.diff(direct[:, 1]) >= 0).all())

    def test_ajouter_des_inconnues_peut_effacer_un_gain(self):
        y = np.arange(30, dtype=float)
        f = y.copy()
        m = -f
        y[20:] = np.nan
        r = audit.comparer(y[None], f[None], m[None])
        self.assertEqual(r["premier_plafond_non_positif"], 5)
        self.assertFalse(r["robuste"])
        self.assertEqual(r["intervalles"][-1], [-1, 1])
        texte = audit.rapport(r, "abc")
        self.assertIn("**5**", texte)
        self.assertIn("| 10 | -100,000 | 100,000 |", texte)

    def test_sans_absence_avantage_stable(self):
        r = audit.comparer(self.f[None], self.f[None], self.m[None])
        self.assertTrue(r["robuste"])
        self.assertIsNone(r["premier_plafond_non_positif"])
        self.assertEqual(r["intervalles"], [[.8, .8]] * 11)

    def test_refus_et_plan_obligatoire(self):
        r = audit.comparer(self.y[None], self.y[None], self.m[None])
        self.assertIn("Données insuffisantes", audit.rapport(r, "abc"))
        with patch.object(audit.base, "autorise", return_value=False), \
                patch.object(audit.top.app, "panel_verifie") as lecture:
            self.assertEqual(audit.execution(None)["statut"], "données insuffisantes")
            lecture.assert_not_called()

    def test_rapport_synthetique_ne_divulgue_aucun_identifiant(self):
        r = audit.comparer(self.y[None], self.f[None], self.m[None])
        self.assertEqual(set(r), {"statut", "origines", "precisions", "couvertures",
                                  "intervalles", "premier_plafond_non_positif", "robuste"})
