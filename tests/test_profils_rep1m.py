import unittest

from src.profils_rep1m import bilan, historique_arn


class ProfilsTests(unittest.TestCase):
    def setUp(self):
        self.ids = [f"ACH-{n:06}" for n in range(6)]
        self.lignes = [dict(screen="REP1M", culture="PR500" + lot, pool_id=lot,
                            depmap_id=m, row_id=str(i))
                       for i, (m, lot) in enumerate(zip(self.ids, "AAABBB"))]
        self.index = {m: {"cv" + m} for m in self.ids}
        self.profil = {m: ("p" + m, "c" + m) for m in self.ids}
        self.meta = [dict(ProfileID=p, ModelCondition=c, ModelID=m, Datatype="rna",
                          Product="", Stranded="True" if i < 3 else "False")
                     for i, (m, (p, c)) in enumerate(self.profil.items())]
        self.liens = []

    def calcul(self):
        return bilan(self.lignes, {"ancien"}, {"reserve"}, self.liens, self.index,
                     self.profil, self.meta)

    def test_historique_et_liens_indirects(self):
        a, b, c, d, e, f = self.ids
        self.liens = [(a, "ancien"), (b, "pont"), ("pont", d),
                      (e, "ancien2"), ("ancien2", "reserve")]
        del self.profil[c]
        self.meta[-1]["Stranded"] = ""
        r = self.calcul()
        self.assertEqual(r["familles_communes_exclues"], 1)
        x, y = r["lots"]["PR500A"], r["lots"]["PR500B"]
        self.assertEqual((x["sans_profil"], x["lien_dp7"], x["unique_hors_dp7"]), (1, 1, 0))
        self.assertEqual((y["avec_profil"], y["orientation_inconnue"]), (1, 1))
        self.assertFalse(r["passage_autorise"])
        self.assertFalse(r["profils_numeriques_verifies"])

    def test_une_famille_plusieurs_profils_sans_choix(self):
        self.liens = [(self.ids[0], self.ids[1])]
        x = self.calcul()["lots"]["PR500A"]
        self.assertEqual((x["avec_profil"], x["plusieurs_profils"], x["oriente"]), (2, 1, 1))
        self.assertEqual((x["groupes"], x["maximum"]), (1, 1))

    def test_famille_de_dp7_exclue_de_b(self):
        self.liens = [(self.ids[3], "ancien")]
        y = self.calcul()["lots"]["PR500B"]
        self.assertEqual((y["profil_unique"], y["non_oriente"]), (2, 2))

    def test_groupe_commun_et_profil_discordant(self):
        self.lignes[-1]["pool_id"] = "A"
        with self.assertRaises(ValueError):
            self.calcul()
        self.lignes[-1]["pool_id"] = "B"
        self.meta[0]["ModelCondition"] = "autre"
        with self.assertRaises(ValueError):
            self.calcul()

    def test_pair_exige_meme_groupe_et_orientation_connue(self):
        self.meta[2]["Stranded"] = "False"
        self.lignes[3]["pool_id"] = "autre"
        self.meta[4]["Stranded"] = self.meta[5]["Stranded"] = ""
        lots = self.calcul()["lots"]
        self.assertEqual((lots["PR500A"]["avec_pair"], lots["PR500A"]["sans_pair"]), (2, 1))
        self.assertEqual((lots["PR500B"]["avec_pair"], lots["PR500B"]["sans_pair"]), (0, 3))

    def test_historique_sans_double_compte(self):
        m = self.ids[0]
        ligne = dict(modele=m, profil="p" + m, condition="c" + m)
        self.assertEqual(historique_arn([ligne], self.meta)["oriente"], 1)
        for lignes in ([ligne, ligne], [dict(ligne, modele="autre")]):
            with self.assertRaises(ValueError):
                historique_arn(lignes, self.meta)
