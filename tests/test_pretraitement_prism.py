import unittest
from unittest.mock import patch

from src.pretraitement_prism import normaliser, preparer, separation
from src.reponse_lignees import evaluate
from src.separation_prism import ponts


class TestPrism(unittest.TestCase):
    def setUp(self):
        self.train = {"A": ("P", "D", "C"), "B": ("P", "D", "C")}
        self.reserve = {"X": ("P2", "D2", "C2")}
        self.profils = {"A": [-1], "B": [1], "X": [0]}
        self.plan = {"z": ("z1", "z2"), "temoins": ("t",), "a": ("a",)}
        self.mesures = {"A": dict(t=2, a=4, z1=1, z2=4),
                        "B": dict(t=2, a=1, z1=2, z2=2)}
        self.refs = {"C": {k: {"c1": 1, "c2": 3} for k in self.mesures["A"]}}
        self.attendus = ("c1", "c2")

    def predictions(self):
        return preparer(self.train, self.reserve, self.profils, self.mesures,
                        self.refs, self.plan, self.attendus)

    def test_comparaison_synthetique(self):
        resultat = self.predictions()
        self.assertEqual(resultat["colonnes"], ["a", "z"])
        self.assertEqual(resultat["bras"]["regression"], [[0., 0.]])
        bilan = evaluate(resultat, {"X": [0, 0]})
        self.assertEqual(bilan["erreur_absolue_moyenne"],
                         {"moyenne": 0, "voisin": 0, "regression": 0})

    def test_normalisation_locale(self):
        valeurs = self.mesures["A"]
        refs = self.refs["C"]
        self.assertEqual(normaliser(valeurs, refs, self.plan, self.attendus), [1, 0])
        valeurs["a"] *= 4
        refs["a"] = dict(c1=4, c2=12)
        self.assertEqual(normaliser(valeurs, refs, self.plan, self.attendus), [1, 0])

    def test_origine_pool_detection_et_controles(self):
        for indice in range(3):
            meta = list(self.reserve["X"])
            meta[indice] = self.train["A"][indice].lower()
            self.assertFalse(separation(self.train, {"X": tuple(meta)}))
        self.assertFalse(separation(self.train, {"a": self.reserve["X"]}))
        self.assertFalse(separation(self.train, {"X": ("P2", "D2", "NA")}))

    @patch("src.pretraitement_prism.predict")
    def test_refus_avant_modele(self, modele):
        for x in (None, True, 0, -1, float("nan"), float("inf")):
            self.mesures["A"]["a"] = x
            self.assertEqual(self.predictions()["statut"], "données insuffisantes")
        self.mesures["A"]["a"] = 4
        self.mesures["X"] = self.mesures["A"]
        self.assertEqual(self.predictions()["statut"], "données insuffisantes")
        del self.mesures["X"]
        for refs in self.refs["C"].values():
            del refs["c2"]
        self.assertEqual(self.predictions()["statut"], "données insuffisantes")
        modele.assert_not_called()

    def test_colonne_témoin_reutilisee(self):
        self.plan["a"] = ("t",)
        self.assertEqual(self.predictions()["statut"], "données insuffisantes")

    def test_pont_indirect_meme_si_modele_exclu(self):
        lots = {"a": ("p", "d"), "b": ("q", "e"), "c": ("q", "e"), "x": ("p", "d")}
        bilan = ponts(lots, {"a", "c", "x"}, [("a", "hors"), ("hors", "b")])
        self.assertEqual(bilan["origines_sur_plusieurs_lots"], 1)
        self.assertEqual(bilan["modeles_eligibles_concernes"], 1)
        self.assertEqual(bilan["origines_restantes_par_lot"], {"d": 1, "e": 1})

    def test_pool_partage(self):
        lots = {"a": ("p", "d"), "b": ("p", "e")}
        self.assertEqual(ponts(lots, set(lots), [])["statut"], "données insuffisantes")
