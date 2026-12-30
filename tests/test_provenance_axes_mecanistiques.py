import unittest

from src import provenance_axes_mecanistiques as provenance
from src.exactitude_propagation_gem import index_metabolites

CHAMPS_DE_PROVENANCE = {
    "regle", "gene", "reactions_du_sous_reseau", "reactions_avec_capacite",
    "perte_relative", "egalites_a_la_tolerance", "modele",
}


def reseau_avec_contournement():
    """Une alimentation principale, une alimentation de secours, deux sorties.

    Couper le gène de l'alimentation principale laisse trois unités de secours :
    la grande sortie perd 70 % de sa capacité, la petite n'en perd rien.
    """
    return {
        "MAR00000": {"stoechiometrie": {"MAMa": -1.0, "MAMb": 1.0},
                     "basse": 0.0, "haute": 10.0, "regle": "ENSG00000000001"},
        "MAR00001": {"stoechiometrie": {"MAMx": -1.0, "MAMb": 1.0},
                     "basse": 0.0, "haute": 3.0, "regle": "ENSG00000000002"},
        "MAR00002": {"stoechiometrie": {"MAMb": -1.0, "MAMc": 1.0},
                     "basse": 0.0, "haute": 10.0, "regle": "ENSG00000000003"},
        "MAR00003": {"stoechiometrie": {"MAMb": -1.0, "MAMd": 1.0},
                     "basse": 0.0, "haute": 2.0, "regle": "ENSG00000000003"},
    }


class TestPertes(unittest.TestCase):
    def test_reactions_du_gene_exclues(self):
        reactions = reseau_avec_contournement()
        mesure = provenance.pertes_relatives(
            reactions, index_metabolites(reactions), "ENSG00000000001")
        self.assertNotIn("MAR00000", mesure["pertes"])
        self.assertAlmostEqual(mesure["pertes"]["MAR00002"], 0.7)
        self.assertAlmostEqual(mesure["pertes"]["MAR00003"], 0.0)

    def test_gene_absent_du_reseau(self):
        reactions = reseau_avec_contournement()
        self.assertIsNone(provenance.pertes_relatives(
            reactions, index_metabolites(reactions), "ENSG00000009999"))


class TestAxe(unittest.TestCase):
    def setUp(self):
        self.reactions = reseau_avec_contournement()
        self.index = index_metabolites(self.reactions)

    def test_axe_designe_sur_la_plus_grande_perte(self):
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(axe["axe"], "MAR00002")
        self.assertEqual(axe["provenance"]["egalites_a_la_tolerance"], 1)
        self.assertAlmostEqual(axe["provenance"]["perte_relative"], 0.7)

    def test_provenance_ne_contient_que_des_champs_du_reseau(self):
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(set(axe["provenance"]), CHAMPS_DE_PROVENANCE)
        self.assertEqual(axe["provenance"]["regle"], provenance.REGLE)

    def test_egalite_departagee_par_identifiant(self):
        # Les deux sorties deviennent symétriques : la perte est la même.
        self.reactions["MAR00003"]["haute"] = 10.0
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(axe["axe"], "MAR00002")
        self.assertEqual(axe["provenance"]["egalites_a_la_tolerance"], 2)

    def test_abstention_sans_perte_mesurable(self):
        # Le secours suffit à tout : couper l'alimentation principale ne coûte rien.
        self.reactions["MAR00001"]["haute"] = 100.0
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(axe["statut"], provenance.ABSENT)
        self.assertEqual(axe["motif"], "aucune perte mesurable")

    def test_abstention_sans_sous_reseau(self):
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000009999")
        self.assertEqual(axe["motif"], "sous-réseau non calculable")

    def test_abstention_quand_le_gene_porte_tout_le_reseau(self):
        for reaction in self.reactions.values():
            reaction["regle"] = "ENSG00000000001"
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(axe["motif"], "aucune réaction hors du gène")

    def test_abstention_quand_aucune_voisine_ne_porte_de_capacite(self):
        # Les réactions voisines existent mais ne peuvent rien porter.
        for identifiant in ("MAR00001", "MAR00002", "MAR00003"):
            self.reactions[identifiant]["haute"] = 0.0
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(axe["motif"], "aucune capacité initiale")


class TestTemoins(unittest.TestCase):
    def setUp(self):
        self.reactions = reseau_avec_contournement()
        self.index = index_metabolites(self.reactions)

    def test_permutation_marquee_temoin(self):
        temoin = provenance.axe_permute(
            self.reactions, self.index, "ENSG00000000002", "ENSG00000000001")
        self.assertEqual(temoin["provenance"]["statut_temoin"], provenance.TEMOIN)
        self.assertEqual(temoin["provenance"]["gene_source"], "ENSG00000000001")
        self.assertEqual(temoin["provenance"]["gene"], "ENSG00000000002")

    def test_permutation_sans_axe_source(self):
        temoin = provenance.axe_permute(
            self.reactions, self.index, "ENSG00000000001", "ENSG00000009999")
        self.assertEqual(temoin["motif"], "axe source non désigné")

    def test_axe_aleatoire_marque_temoin_et_reproductible(self):
        premier = provenance.axe_aleatoire(
            self.reactions, self.index, "ENSG00000000001")
        second = provenance.axe_aleatoire(
            self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(premier["axe"], second["axe"])
        self.assertEqual(premier["provenance"]["statut_temoin"], provenance.TEMOIN)
        self.assertEqual(premier["provenance"]["regle"], "tirage au sort")


class TestGardeFou(unittest.TestCase):
    def setUp(self):
        self.reactions = reseau_avec_contournement()
        self.index = index_metabolites(self.reactions)

    def test_temoin_refuse_pour_une_mesure(self):
        temoin = provenance.axe_aleatoire(
            self.reactions, self.index, "ENSG00000000001")
        with self.assertRaisesRegex(ValueError, "témoin négatif"):
            provenance.refuser_temoin(temoin)

    def test_autre_regle_refusee(self):
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        axe["provenance"]["regle"] = "une autre règle"
        with self.assertRaisesRegex(ValueError, "autre règle"):
            provenance.refuser_temoin(axe)

    def test_axe_reel_accepte(self):
        axe = provenance.axe_du_gene(self.reactions, self.index, "ENSG00000000001")
        self.assertEqual(provenance.refuser_temoin(axe), "MAR00002")


class TestProfilsCandidats(unittest.TestCase):
    def test_aucune_source_declaree(self):
        rapport = provenance.profils_candidats()
        self.assertEqual(rapport["statut"], provenance.ABSENT)
        self.assertEqual(rapport["conditions_non_remplies"], list(provenance.CONDITIONS))
        self.assertEqual(rapport["sources_declarees"], [])

    def test_source_non_declaree_refusee(self):
        rapport = provenance.profils_candidats("une base d'associations")
        self.assertEqual(rapport["statut"], provenance.ABSENT)


class TestBilan(unittest.TestCase):
    def test_aucune_autopermutation(self):
        reactions = reseau_avec_contournement()
        gene = "ENSG00000000001"
        seul = provenance.bilan(reactions, [gene])
        self.assertEqual(seul["temoins_par_permutation_applicables"], 0)
        self.assertEqual(provenance.bilan(reactions, [gene, gene])["statut"], provenance.ABSENT)

    def test_comptes_et_abstentions(self):
        reactions = reseau_avec_contournement()
        bilan = provenance.bilan(reactions, ["ENSG00000000001", "ENSG00000009999"])
        self.assertEqual(bilan["temoins_aleatoires_tires"], 1)
        self.assertEqual(bilan["temoins_comparables"], {"permutation": 0, "hasard": 1})
        self.assertEqual(bilan["genes_examines"], 2)
        self.assertEqual(bilan["axes_designes"], 1)
        self.assertEqual(bilan["axes_uniques"], 1)
        self.assertEqual(bilan["motifs_d_abstention"],
                         {"sous-réseau non calculable": 1})
        self.assertEqual(bilan["profils_candidats"]["statut"], provenance.ABSENT)
        self.assertEqual(bilan["cas_reserves_ouverts"], 0)


if __name__ == "__main__":
    unittest.main()
