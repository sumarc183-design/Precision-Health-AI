import unittest
from importlib.util import find_spec
from unittest.mock import patch

if find_spec("scipy"):
    from src import contraste_capacites as cc


def profil(v, echelle=1):
    return [dict(activite_pct=x, capacite=echelle*(v + x/100))
            for x in (100, *cc.ACTIVITIES)]


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class ContrasteTests(unittest.TestCase):
    def setUp(self):
        self.axes = ("A", "B")
        self.profils = {"A": profil(0), "B": profil(1)}

    def signal(self):
        return cc.contraste(self.profils, self.axes, "capacite")

    def test_invariance_unites_et_ordre_scenarios(self):
        attendu = self.signal()
        self.assertEqual(attendu["axe"], "A")
        self.assertAlmostEqual(attendu["minimum"], .25)
        self.assertAlmostEqual(attendu["maximum"], .5)
        self.profils["B"] = profil(1, 100)[::-1]
        self.assertEqual(self.signal(), attendu)
        inverse = cc.contraste(self.profils, self.axes[::-1], "capacite")
        self.assertEqual(inverse["axe"], "A")
        self.assertEqual(inverse["minimum"], -attendu["maximum"])

    def test_aucun_choix_du_scenario_favorable(self):
        for valeur in (0, .01, 1):
            # B à 0 % peut s'inverser ou égaler A, malgré les autres niveaux.
            self.profils["A"] = profil(.25)
            self.profils["B"] = profil(1)
            self.profils["B"][1]["capacite"] = valeur
            if valeur == 1:
                self.assertEqual(self.signal()["axe"], "A")
            else:
                self.assertEqual(self.signal()["statut"], cc.ABSENT)

    def test_refus_incomplet_ambigu_ou_incoherent(self):
        for champ, valeur in (("capacite", float("nan")), ("capacite", -1),
                              ("capacite", True), ("erreur", "échec"),
                              ("activite_pct", 100), ("capacite", 2)):
            with self.subTest(champ=champ, valeur=valeur):
                self.profils["A"] = profil(0)
                self.profils["A"][1][champ] = valeur
                self.assertEqual(self.signal()["statut"], cc.ABSENT)
        for lignes in (None, profil(0)[:-1], profil(0, 0), profil(1)):
            self.profils["A"] = lignes
            self.assertEqual(self.signal()["statut"], cc.ABSENT)

    def test_ordre_c_stable_et_aucune_imputation(self):
        ordre = ["x", "z", "y"]
        hypotheses = {"x": "B", "y": "A", "z": "A"}
        r = cc.classer(ordre, hypotheses, self.axes, self.signal())
        self.assertEqual(r["ordre"], ["z", "y", "x"])
        self.assertEqual(ordre, ["x", "z", "y"])
        for mauvais in (None, {}, {"x": "B", "z": "A", "y": "C"}):
            self.assertEqual(cc.classer(ordre, mauvais, self.axes, self.signal()),
                             {"statut": cc.ABSENT})

    def test_aucun_calcul_en_cas_de_doute(self):
        with patch.object(cc, "compare") as appel:
            for axes, preuve in ((None, True), (("A", "A"), True), (self.axes, False)):
                r = cc.simuler(None, None, None, "X", axes, perte_etablie=preuve)
                self.assertEqual(r["statut"], cc.ABSENT)
            appel.assert_not_called()

    def test_liaison_depuis_c_et_inversion_du_premier(self):
        with patch.object(cc, "compare", side_effect=[
                {"statut": "mesurable", "profil": self.profils[axe]} for axe in self.axes]):
            r = cc.classement_developpement(["H2", "H1"], {"H1": "A", "H2": "B"},
                                           self.axes, None, None, None, "X", perte_etablie=True)
        self.assertEqual(r["ordre"], ["H1", "H2"])
        self.assertEqual(r["reference_locale"]["statut"], cc.ABSENT)

    def test_reseaux_et_reference_forte(self):
        r = cc.audit()
        self.assertEqual((r["asymetriques"], r["symetriques"]), (12, 6))
        lignes = r["resultats"]
        self.assertEqual(lignes["signe"]["corrects"], 6)
        self.assertEqual(lignes["local_corrige"]["abstentions"], 4)
        self.assertEqual(lignes["solveur"], lignes["propagation"])
        self.assertEqual(lignes["solveur"], dict(corrects=12, abstentions=0,
                                                symetriques_abstenus=6))
