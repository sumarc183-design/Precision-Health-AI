import unittest

from src.transfert_composes import classer


class TransfertComposesTests(unittest.TestCase):
    def setUp(self):
        self.p = {"p": [1, 0], "q": [0, 1]}
        self.c = {"x": [1, 0], "y": [0, 1]}
        self.y = {"p": {"x": 1, "y": 0}, "q": {"x": 0, "y": 1}}
        self.o = {"r": [2, 0], "s": [0, 3]}
        self.n = {"b": [1, 3], "a": [3, 1]}

    def calcul(self):
        return classer(self.p, self.c, self.y, self.o, self.n)

    def test_inversion_et_reference_commune(self):
        r = self.calcul()
        self.assertEqual(r["reference"], [("a", 0.5), ("b", 0.5)])
        for origine, premier in (("r", "a"), ("s", "b")):
            nom, score = r["par_origine"][origine][0]
            self.assertEqual(nom, premier)
            self.assertAlmostEqual(score, 0.9)

    def test_ordre_des_cles_indifferent(self):
        attendu = self.calcul()
        self.c = dict(reversed(self.c.items()))
        self.p = dict(reversed(self.p.items()))
        self.n = dict(reversed(self.n.items()))
        self.assertEqual(self.calcul(), attendu)

    def test_absence_exclue_du_denominateur(self):
        self.y["p"]["y"] = None
        self.assertEqual(self.calcul()["par_origine"]["r"][1][1], 1)
        self.n["b"] = [0, 1]
        self.assertEqual(self.calcul()["statut"], "données insuffisantes")

    def test_recouvrement_ou_reponse_reservee(self):
        for d, cle, valeur in ((self.o, "P", [1, 1]), (self.n, "x", [1, 1]),
                               (self.y, "r", {}), (self.y["p"], "a", 1)):
            with self.subTest(cle=cle):
                d[cle] = valeur
                self.assertEqual(self.calcul()["statut"], "données insuffisantes")
                del d[cle]

    def test_vecteurs_invalides_ou_sans_voisin(self):
        for v in ([0, 0], [1], [float("nan"), 1], [-1, -1], [True, 1]):
            self.n["b"] = v
            self.assertEqual(self.calcul()["statut"], "données insuffisantes")

    def test_indicateur_invalide_ou_ligne_absente(self):
        for v in (True, 2, "1", None):
            self.y["p"] = {"x": v, "y": None}
            self.assertEqual(self.calcul()["statut"], "données insuffisantes")

    def test_sans_information_de_profil_on_retrouve_la_reference(self):
        self.o = {"r": [1, 1]}
        r = self.calcul()
        self.assertEqual(r["par_origine"]["r"], r["reference"])

    def test_aucun_effet_de_la_presence_d_un_autre_candidat(self):
        avant = self.calcul()
        self.n["z"] = [5, 1]
        apres = self.calcul()
        for k in self.o:
            scores = dict(apres["par_origine"][k])
            for nom, valeur in avant["par_origine"][k]:
                self.assertAlmostEqual(scores[nom], valeur)
