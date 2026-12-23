import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np

from src.reponse_lignees import predict
from src.validation_interne_dp7 import (
    BRAS, erreurs, execution, medianes, poids, predire, rangs_bas, scenarios, synthese,
)


class TestInterneDP7(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[-2., 2], [-1, 2], [1, 2], [2, 2]])
        self.y = np.array([[-2., 2], [-1, 1], [1, -1], [2, -2]])
        self.z = np.array([[0., 8], [0.5, 5]])

    def test_equivalence_sur_panel_complet(self):
        ref = predict(dict(zip("abcd", self.x.tolist())), dict(zip("abcd", self.y.tolist())),
                      dict(zip("ef", self.z.tolist())))
        valeurs, _ = predire(self.y, poids(self.x, self.z))
        for nom, v in zip(BRAS, valeurs):
            np.testing.assert_allclose(v, ref["bras"][nom], atol=1e-12)

    def test_imputation_limitee_au_train(self):
        self.y[2, 0] = np.nan
        coeff = poids(self.x, self.z)
        pred, _ = predire(self.y, coeff)
        self.assertAlmostEqual(pred[1][0, 0], -1 / 3)
        scores = erreurs(self.y, coeff, np.array([[np.nan, 2.], [np.nan, 2.]]))
        np.testing.assert_allclose(scores[1], [2, 2])
        self.y[:, 0] = np.nan
        self.assertIsNone(erreurs(self.y, coeff, np.zeros((2, 2))))
        self.assertIsNone(erreurs(self.y, coeff, np.full((2, 2), np.nan)))

    def test_medianes_et_ordre_stable(self):
        y = np.array([[[np.nan, 2., 4.], [2., np.nan, np.nan], [3., 1., 9.]]])
        np.testing.assert_equal(medianes(y), [[3, np.nan, 3]])
        np.testing.assert_equal(rangs_bas(y), [7, 1, 3, 6, 2, 8])

    def test_pas_de_repli_si_sortie_uniquement_dans_pli_ecarte(self):
        y = np.repeat(self.y[:, :, None], 3, axis=2)
        y[:2, 0] = np.nan
        r = scenarios(self.x, y, list("aabb"), np.array([[0, 1, 2]] * 2))
        self.assertEqual(r["statut"], "données insuffisantes")

    def test_masquage_reproductible(self):
        y = np.repeat(self.y[:, :, None], 3, axis=2)
        args = (self.x, y, list("aabb"), np.array([[0, 1, 2]] * 2))
        r = scenarios(*args)
        self.assertEqual(r, scenarios(*args))
        self.assertEqual(r["plis"], 2)
        self.assertEqual(len(r["essais"]), 63)
        self.assertEqual(r["couverture"], [2] * 4)
        np.testing.assert_array_equal(y[:, :, 0], self.y)

    def test_pas_de_moyenne_sur_les_seuls_essais_reussis(self):
        ligne = dict(mode="plaque", taux=10, statut="descriptif", fragile=False,
                     erreurs=dict.fromkeys(BRAS, 1.0), delta=0.1)
        groupe, = synthese([ligne, dict(ligne, statut="non mesurable", fragile=True)])
        self.assertEqual(groupe["non_mesurables"], 1)
        self.assertTrue(groupe["fragile"])
        self.assertNotIn("delta_moyen", groupe)
        complet, = synthese([ligne, dict(ligne, delta=-0.1)])
        self.assertEqual(complet["delta_moyen"], 0)
        self.assertEqual(complet["delta_min"], -0.1)
        self.assertEqual(complet["delta_max"], 0.1)

    def test_aucun_acces_si_plan_non_commite(self):
        with patch("src.validation_interne_dp7.autorise", return_value=False), \
                patch.object(Path, "read_bytes") as lecture:
            self.assertEqual(execution(Path("fictif"))["statut"], "données insuffisantes")
            lecture.assert_not_called()
