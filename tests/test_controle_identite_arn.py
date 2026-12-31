import unittest

from src.controle_identite_arn import comparer
from src.identite_transfert import classer_si_separe


def experience(profils):
    return classer_si_separe(
        {"p": [1, 0], "q": [0, 1]}, {"x": [1, 0], "y": [0, 1]},
        {"p": {"x": 1, "y": 0}, "q": {"x": 0, "y": 1}},
        profils, {"a": [1, 0], "b": [0, 1]},
        familles_origines={i: i for i in ("p", "q", *profils)},
        familles_chimiques={i: i for i in "xyab"},
        lots_appris={i: ("1", "2", "3") for i in "pq"},
        lots_reserves={i: ("4", "5", "6") for i in profils})


class ControleTests(unittest.TestCase):
    def setUp(self):
        self.x = {"r": [1, 0], "s": [0, 1], "t": [1, 0], "u": [0, 1]}
        self.y = {i: {"a": v[1], "b": v[0]} for i, v in self.x.items()}
        self.meta = {i: dict(famille=i, pool_id="lot", Stranded=str(i in "rs"))
                     for i in self.x}

    def bilan(self):
        return comparer(experience(self.x), self.y, self.meta, k=1)

    def test_gain_propre_et_inversion(self):
        r = self.bilan()
        self.assertEqual(r["principal"]["borne_basse"], .5)
        self.assertEqual(r["controle"]["borne_basse"], 1)
        self.x = {i: v[::-1] for i, v in self.x.items()}
        self.assertEqual(self.bilan()["controle"]["borne_haute"], -1)

    def test_signal_technique_seul(self):
        for i in self.x:
            self.meta[i]["Stranded"] = str(i in "rt")
        r = self.bilan()
        self.assertEqual(r["principal"]["borne_basse"], .5)
        self.assertEqual(r["controle"]["borne_haute"], 0)

    def test_groupe_de_trois_et_origine_isolee(self):
        self.meta["t"]["Stranded"] = "True"
        r = self.bilan()
        self.assertEqual((r["avec_pair"], r["sans_pair"]), (3, 1))
        self.assertEqual(r["reference_sur_pairs"]["origines"], 3)
        self.assertAlmostEqual(r["controle"]["borne_basse"], 2 / 3)
        self.meta = dict(reversed(self.meta.items()))
        self.assertEqual(self.bilan(), r)

    def test_aucun_echange_entre_groupes_ou_orientations(self):
        for i in self.x:
            self.meta[i]["pool_id"] = "A" if i in "rt" else "B"
        r = self.bilan()
        self.assertEqual(r["principal"]["origines"], 4)
        self.assertEqual(r["controle"]["statut"], "données insuffisantes")

    def test_absences_et_egalites(self):
        self.y["r"] = {"a": None, "b": None}
        self.x["s"] = [1, 1]
        r = self.bilan()["controle"]
        self.assertEqual((r["borne_basse"], r["borne_haute"]), (.5, .75))
        self.meta["t"]["pool_id"] = "autre"
        self.y["s"] = self.y["r"]
        self.assertEqual(self.bilan()["controle"]["statut"], "données insuffisantes")

    def test_metadata_ambigues(self):
        for cle, valeur in (("famille", "S"), ("pool_id", "NA"), ("Stranded", False)):
            with self.subTest(cle=cle):
                avant = self.meta["r"][cle]
                self.meta["r"][cle] = valeur
                self.assertEqual(self.bilan()["statut"], "données insuffisantes")
                self.meta["r"][cle] = avant
        del self.meta["u"]
        self.assertEqual(self.bilan()["statut"], "données insuffisantes")
