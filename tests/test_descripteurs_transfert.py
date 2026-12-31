import unittest
from unittest.mock import patch

from src.descripteurs_transfert import _croiser, _uniques, bilan_catalogues, classer_structures, lecteur


def calcul(candidats=None, familles=None):
    return classer_structures(
        {"p": [1, 0], "q": [0, 1]}, {"x": ["CCO", "OCC"], "y": ["CCN"]},
        {"p": {"x": 1, "y": 0}, "q": {"x": 0, "y": 1}},
        {"r": [1, 0], "s": [0, 1]},
        {"a": ["CCCO"], "b": ["CCCN"]} if candidats is None else candidats,
        familles_origines={i: i for i in "pqrs"},
        familles_chimiques=familles or {i: i for i in "xyab"},
        lots_appris={i: ("1", "2", "3") for i in "pq"},
        lots_reserves={i: ("4", "5", "6") for i in "rs"})


class DescripteursTests(unittest.TestCase):
    def test_bilan_garde_tous_les_motifs_et_les_collisions(self):
        convertir = {"a": ("A", (1,)), "b": ("B", (1,)), "c": ("A", (2,))}.get
        r = bilan_catalogues(dict(a=["a"], b=["b"], c=["a", "b"], d=["a", "c"], e=[],
                        f=["a |x|"], g=["?"], h=["", "a"]), {}, convertir)["dp7"]
        self.assertEqual(r["total"], 8)
        self.assertEqual(r["etats"], dict(unique=2, cles_multiples=1, vecteurs_multiples=1,
                                          absente=2, extension=1, illisible=1))
        self.assertEqual(r["vecteurs_avec_plusieurs_cles"], 1)

    def test_intersection_sans_cle_commune(self):
        convertir = {"a": ("A", (1,)), "b": ("B", (1,)), "c": ("C", (2,))}.get
        r = bilan_catalogues(dict(x=["a"], y=["c"]), dict(z=["b"], w=["c"]), convertir)
        self.assertEqual((r["vecteurs_communs"], r["communs_sans_cle_identique"]), (2, 1))
        self.assertFalse(r["passage_autorise"])

    def test_unicite_avant_filtre_sur_les_plaques(self):
        convertir = {"a": ("A", (1,)), "b": ("B", (1,)), "c": ("C", (2,)),
                      "d": ("D", (3,))}.get
        nouveaux = dict(z=["b"], w=["c"], v=["c"], u=["d"], t=[])
        self.assertEqual(_uniques({"x": ["a"]}, nouveaux, convertir), {"u"})

    @patch("src.structures_dp7.conversion_rdkit")
    @patch("src.separation_transfert.lecteur_hub")
    @patch("src.separation_transfert.examiner")
    def test_le_filtre_garde_les_temoins_et_le_graphe(self, examiner, extension, convertir):
        mesures = [dict(perturbation_type="ctl_vehicle"), dict(perturbation_type="trt_poscon"),
                   dict(perturbation_type="trt_cp", broad_id="x"),
                   dict(perturbation_type="trt_cp", broad_id="y")]
        examiner.side_effect = [dict(controle_b=dict(plafond_triplets=n, plafond_stricts=n))
                                for n in (2, 1)]
        graphe = (["historique"], ["x", "y"], ["version"])
        resultat = _croiser(*graphe, mesures, {"x"})
        self.assertEqual(resultat["stricts"], {"avant": 2, "apres": 1})
        for appel, attendu in zip(examiner.call_args_list, (mesures, mesures[:3])):
            self.assertEqual(appel.args[:3], graphe)
            self.assertEqual(appel.args[-1], attendu)

    @patch("src.descripteurs_transfert.lecteur", side_effect=ModuleNotFoundError)
    def test_absence_du_lecteur(self, _):
        self.assertEqual(calcul()["statut"], "données insuffisantes")

    @patch("src.descripteurs_transfert.classer_si_separe")
    @patch("src.descripteurs_transfert.lecteur")
    def test_collision_avant_classement(self, fabrique, classer):
        for cle, bits in (("X" * 14 + "-B", (3,)), ("A" * 14, (1,))):
            fabrique.return_value = {"CCO": ("X" * 14 + "-A", (1,)),
                                      "OCC": ("X" * 14 + "-A", (1,)),
                                      "CCN": ("Y" * 14, (2,)), "CCCO": (cle, bits)}.get
            self.assertEqual(calcul()["statut"], "données insuffisantes")
        classer.assert_not_called()

    def test_chaine_locale(self):
        try:
            convertir = lecteur()
        except ModuleNotFoundError as exc:
            if exc.name != "rdkit":
                raise
            self.skipTest("RDKit optionnel absent")
        self.assertEqual(convertir("CCO"), convertir("OCC"))
        self.assertNotEqual(convertir("C[C@H](O)F")[1], convertir("C[C@@H](O)F")[1])
        r = calcul()
        self.assertEqual(r["statut"], "exploratoire")
        self.assertEqual([r["par_origine"][i][0][0] for i in "rs"], ["a", "b"])
        self.assertEqual(calcul(familles=dict(x="x", y="y", a="X", b="b"))["statut"],
                         "données insuffisantes")
        for valeur in ("CCO", ["CCO"], ["*"], ["CCO texte"], ["CCCO", "CCCN"], ["CCCO", ""]):
            with self.subTest(valeur=valeur):
                self.assertEqual(calcul(dict(a=valeur, b=["CCCN"]))["statut"], "données insuffisantes")
