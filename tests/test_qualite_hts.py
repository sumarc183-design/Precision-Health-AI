import unittest
from unittest.mock import patch

from src.qualite_hts import agreger, comparer, demo, exemple, fictive, panel, preparer


class TestQualiteHTS(unittest.TestCase):
    def setUp(self):
        self.plan = panel(exemple())
        self.train = {"A": ("P", "D"), "B": ("P", "D")}
        self.reserve = {"X": ("Q", "E"), "Y": ("Q", "E")}
        self.profils = {"A": [-1], "B": [1], "X": [0], "Y": [2]}
        self.mesures = {"A": fictive(-1), "B": fictive(1)}

    def prediction(self):
        return preparer(self.plan, self.train, self.reserve, self.profils, self.mesures)

    def test_mediane_par_position_et_effet_de_plaque(self):
        ligne = fictive(1)
        ligne["1-64"] *= 128
        self.assertAlmostEqual(agreger(self.plan, ligne)["sorties"][0], 1)
        self.assertAlmostEqual(agreger(self.plan, ligne)["sorties"][1], -1)

    def test_controles_identiques_ou_inverses(self):
        for valeur in (0, 4):
            ligne = fictive(1)
            for p in "123":
                for i in range(32):
                    ligne[f"{p}-{32+i}"] = ligne[f"{p}-{i}"] * 2**valeur
            self.assertEqual(agreger(self.plan, ligne)["statut"], "données insuffisantes")

    def test_dispersion_nulle(self):
        ligne = fictive(1)
        for p in "123":
            for i in range(64):
                ligne[f"{p}-{i}"] = 1 if i < 32 else 0.25
        self.assertEqual(agreger(self.plan, ligne)["statut"], "données insuffisantes")

    def test_conditions_ambigues(self):
        lignes = exemple()
        with self.assertRaises(ValueError):
            panel(lignes[:-1])
        lignes[-1]["dose"] = "autre"
        with self.assertRaises(ValueError):
            panel(lignes)

    def test_positions_multiples_exclues_ensemble(self):
        lignes = exemple()
        lignes += [dict(r, well="66", column_name=r["column_name"] + "b")
                   for r in lignes if r["well"] == "64"]
        self.assertEqual(list(panel(lignes)[2]), ["ID65"])

    @patch("src.qualite_hts.predict")
    def test_aucun_calcul_en_cas_de_fuite(self, predict):
        self.mesures["Y"] = fictive(2)
        self.assertEqual(self.prediction()["statut"], "données insuffisantes")
        del self.mesures["Y"]
        self.reserve["Y"] = ("Q", "D")
        self.assertEqual(self.prediction()["statut"], "données insuffisantes")
        predict.assert_not_called()

    def test_plan_modifie_et_refus_survivants(self):
        pred = self.prediction()
        lignes = exemple()
        self.assertEqual(panel(reversed(lignes))[3], self.plan[3])
        for r in lignes:
            if r["well"] == "64":
                r["dose"] = "autre"
        cible = {"X": fictive(0), "Y": fictive(2)}
        self.assertEqual(comparer(panel(lignes), pred, cible)["statut"], "données insuffisantes")
        del cible["Y"]["1-64"]
        self.assertEqual(comparer(self.plan, pred, cible)["statut"], "données insuffisantes")
        del cible["Y"]
        self.assertEqual(comparer(self.plan, pred, cible)["statut"], "données insuffisantes")

    def test_scenarios_opposes(self):
        resultats = demo()
        self.assertAlmostEqual(resultats["fictif_stable"]["ecarts_apparies"]["moyenne"], -0.4)
        self.assertAlmostEqual(resultats["fictif_inverse"]["ecarts_apparies"]["moyenne"], 0.4)
