import json
import unittest

from src.recouvrement_rep1m import recouvrement


class RecouvrementTests(unittest.TestCase):
    def setUp(self):
        self.cat = [dict(screen="REP.PRIMARY", IDs="BRD-Z", **{"Drug.Name": "archives"},
                         repurposing_target="Z")]
        self.mesures = []
        self.ancien = [dict(name="ancien", broad_id="BRD-X", target="X,Y")]
        self.genes = [dict(genes="g" + s, geneSymbols=s, geneAliases="alias" + s)
                      for s in "XYZAB"]

    def ajouter(self, nom, cible):
        code = f"BRD-{len(self.cat)}"
        self.cat.append(dict(screen="REP.1M", IDs=code, **{"Drug.Name": nom},
                             repurposing_target=cible))
        for cote in "AB":
            for rep in ("X1", "X2", "X3"):
                self.mesures.append(dict(broad_id=code, screen="REP1M", culture="PR500" + cote,
                                         profile_id=code + cote + rep, prism_replicate=cote + rep,
                                         perturbation_type="trt_cp", compound_plate="P",
                                         rep=rep, perturbation_well=code + rep))

    def calcul(self):
        return recouvrement(self.cat, self.mesures, self.ancien, self.genes,
                            {r["genes"] for r in self.genes})

    def test_absence_et_recouvrement_historique(self):
        for i, t in enumerate(("Y", "A", "A", "Z", "A,B", "")):
            self.ajouter(f"confidentiel{i}", t)
        r = self.calcul()
        self.assertEqual(r["absents_dp7_litteral"], 2)
        self.assertEqual(r["entrees_absentes_dp7"], 3)
        self.assertEqual(r["retrouves_hors_dp7_dans_primary"], 1)
        self.assertEqual(r["non_retrouves"], 1)
        self.assertEqual(r["entrees_non_retrouvees"], 2)
        self.assertEqual(r["nouveaute"], "données insuffisantes")
        self.assertFalse(r["passage_lance"])
        self.assertNotIn("confidentiel", json.dumps(r))

    def test_synonyme_ou_annotation_mise_a_jour(self):
        self.ajouter("autre", "A")
        self.ancien[0]["target"] = "X, AliasA"
        self.assertEqual(self.calcul()["non_retrouves"], 0)
        self.ancien[0]["target"] = "X"
        self.cat[0].update(IDs="BRD-X", repurposing_target="A")
        self.assertEqual(self.calcul()["ambigus_ou_recoupes_dp7_elargi"], 1)

    def test_symbole_ambigu(self):
        self.ajouter("autre", "A")
        self.genes[0]["geneAliases"] = "x;A"
        self.assertEqual(self.calcul()["non_retrouves"], 0)

    def test_noms_et_repetitions(self):
        self.ajouter(" ANCIEN ", "A")
        self.ajouter("doublon", "A")
        self.ajouter("Doublon", "A")
        self.ajouter("incomplet", "B")
        self.mesures.pop()
        self.assertEqual(self.calcul()["apres_filtre_nom_et_structure"], 0)
        self.assertEqual(self.calcul()["triplets_communs"], 3)

    def test_cles_discordantes_et_catalogue_duplique(self):
        self.ajouter("autre", "A")
        self.mesures[0]["perturbation_well"] = "inattendu"
        self.assertEqual(self.calcul()["triplets_communs"], 0)
        self.cat.append(self.cat[-1])
        with self.assertRaises(ValueError):
            self.calcul()

    def test_identifiant_commun_meme_si_nom_different(self):
        self.ajouter("autre", "A")
        self.ancien[0]["broad_id"] = "BRD-1"
        r = self.calcul()
        self.assertEqual(r["identifiants_communs"], 1)
        self.assertEqual(r["apres_filtre_nom_et_structure"], 0)

    def test_historique_ambigu(self):
        self.ajouter("autre", "A")
        self.cat[0]["IDs"] = "BRD-X"
        self.cat.append(dict(self.cat[0], repurposing_target="B"))
        with self.assertRaises(ValueError):
            self.calcul()
