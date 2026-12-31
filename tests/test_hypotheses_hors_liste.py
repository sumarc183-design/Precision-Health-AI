import unittest
from copy import deepcopy
from itertools import permutations

from src.hypotheses_hors_liste import demonstration, proposer


def signal(axe):
    v = 0.3 if axe == "A" else -0.3
    return dict(axe=axe, statut="contraste stable", minimum=v, maximum=v)


class HorsListeTests(unittest.TestCase):
    def setUp(self):
        self.base = ["DEMO:1", "DEMO:2"]
        self.profils = {"DEMO:1": dict(x="A", y="A", z="A"),
                        "DEMO:2": dict(x="A", y="B", z="B"),
                        "DEMO:3": dict(x="B", y="A", z="B")}
        self.signaux = dict(x=signal("B"), y=signal("A"), z=signal("B"))

    def refus(self):
        r = proposer(self.base, self.profils, self.signaux)
        self.assertEqual(r["statut"], "données insuffisantes")
        self.assertNotIn("hypothese", r)

    def test_invariance_des_ordres_et_liste_initiale_intacte(self):
        avant = deepcopy((self.base, self.profils, self.signaux))
        for ordre in permutations(self.profils):
            r = proposer(self.base[::-1], {k: self.profils[k] for k in ordre}, self.signaux)
            self.assertEqual(r["hypothese"], "DEMO:3")
        self.assertEqual(avant, (self.base, self.profils, self.signaux))

    def test_cible_connue_ou_renommee(self):
        self.base = ["demo_3", "DEMO:2"]
        self.refus()
        self.profils["DEMO_3"] = self.profils["DEMO:3"]
        self.refus()

    def test_egalite_et_dependance_a_un_seul_contraste(self):
        self.profils["DEMO:4"] = dict(self.profils["DEMO:3"])
        self.refus()
        for k in self.signaux:
            p = dict(self.profils["DEMO:3"])
            p[k] = "A" if p[k] == "B" else "B"
            self.profils["DEMO:4"] = p
            self.refus()

    def test_les_connues_restent_dans_la_comparaison(self):
        self.profils["DEMO:1"]["x"] = "B"
        self.refus()

    def test_aucun_choix_par_defaut(self):
        self.signaux["z"] = signal("A")
        self.refus()
        del self.profils["DEMO:1"]["x"]
        self.refus()

    def test_contraste_incoherent_ou_manquant(self):
        for ajout in (dict(maximum=0.1), dict(minimum=float("nan")), dict(maximum=-0.9),
                      dict(axe="A"), dict(minimum=True), dict(statut="inconnu")):
            self.signaux["x"] = {**signal("B"), **ajout}
            self.refus()
        del self.signaux["x"]
        self.refus()

    def test_inventaire_et_axes_ambigus(self):
        self.signaux["X"] = self.signaux["x"]
        self.refus()
        del self.signaux["X"]
        self.profils["MONDO:123"] = dict(x="A", y="A", z="B")
        self.refus()

    def test_controle_exhaustif_fictif(self):
        r = demonstration()
        self.assertEqual(r["solveur"], r["propagation"])
        self.assertEqual(r["solveur"], dict(hors_liste=2, deja_presente=2,
                                           sans_correspondance=4, instables=19))
        self.assertEqual(r["local"]["instables"], 27)
        self.assertEqual(r["permutation"], dict(changements_abstention=0,
                                                propositions_modifiees=2))
