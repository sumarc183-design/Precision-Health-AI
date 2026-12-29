import unittest

import numpy as np

from src import exactitude_propagation_gem as exactitude

FRAGMENT = """
  - id: MAR00001
    - metabolites: !!omap
      - MAMa: -1
      - MAMb: 2
    - lower_bound: 0
    - upper_bound: 1000
    - gene_reaction_rule: ENSG00000000001
  - id: MAR00002
    - metabolites: !!omap
      - MAMb: -1
      - MAMc: 1
    - lower_bound: -1000
    - upper_bound: 1000
    - gene_reaction_rule: ENSG00000000002 or ENSG00000000003
""".splitlines()


class TestLecture(unittest.TestCase):
    def test_coefficients_et_deux_bornes_conserves(self):
        lu = exactitude.reseau(FRAGMENT)
        self.assertEqual(sorted(lu), ["MAR00001", "MAR00002"])
        self.assertEqual(lu["MAR00001"]["stoechiometrie"], {"MAMa": -1.0, "MAMb": 2.0})
        self.assertEqual(lu["MAR00001"]["basse"], 0.0)
        self.assertEqual(lu["MAR00002"]["basse"], -1000.0)
        self.assertEqual(lu["MAR00002"]["haute"], 1000.0)

    def test_borne_absente_refusee(self):
        tronque = [ligne for ligne in FRAGMENT if "upper_bound" not in ligne]
        with self.assertRaisesRegex(ValueError, "Bornes absentes"):
            exactitude.reseau(tronque)

    def test_fichier_sans_reaction_refuse(self):
        with self.assertRaisesRegex(ValueError, "aucune réaction"):
            exactitude.reseau(["- id: autre chose"])


class TestOrdre(unittest.TestCase):
    def test_population_inattendue_refusee(self):
        with self.assertRaisesRegex(ValueError, "Population"):
            exactitude.ordre_ensembl(["ENSG00000000002 or ENSG00000000001"])

    def test_ordre_trie_et_dedoublonne(self):
        regles = ["ENSG00000000002 or ENSG00000000001", "ENSG00000000001"]
        self.assertEqual(
            exactitude.ordre_ensembl(regles, population=2),
            ["ENSG00000000001", "ENSG00000000002"],
        )


def chaine(longueur):
    """Une chaîne de réactions, chacune partageant un métabolite avec la suivante."""
    return {
        f"MAR{i:05d}": {
            "stoechiometrie": {f"MAM{i}": -1.0, f"MAM{i + 1}": 1.0},
            "basse": 0.0, "haute": float(i + 1), "regle": "ENSG00000000001",
        }
        for i in range(longueur)
    }


class TestSousReseau(unittest.TestCase):
    def test_plafond_respecte(self):
        reactions = chaine(10)
        index = exactitude.index_metabolites(reactions)
        retenues = exactitude.sous_reseau(reactions, index, ["MAR00000"], plafond=4)
        self.assertEqual(len(retenues), 4)
        self.assertEqual(retenues[0], "MAR00000")

    def test_expansion_de_proche_en_proche(self):
        reactions = chaine(5)
        index = exactitude.index_metabolites(reactions)
        retenues = exactitude.sous_reseau(reactions, index, ["MAR00000"])
        self.assertEqual(retenues, sorted(reactions))

    def test_depart_hors_du_reseau_ignore(self):
        reactions = chaine(3)
        index = exactitude.index_metabolites(reactions)
        self.assertEqual(exactitude.sous_reseau(reactions, index, ["MARabsente"]), [])


class TestContraintes(unittest.TestCase):
    def test_metabolite_d_une_seule_reaction_devient_libre(self):
        reactions = chaine(3)
        matrice, bornes = exactitude.contraintes(reactions, sorted(reactions))
        # MAM0 et MAM3 ne sont portés que par une réaction conservée.
        self.assertEqual(matrice.shape, (2, 3))
        self.assertEqual(list(bornes), sorted(reactions))

    def test_coefficients_places_dans_la_bonne_colonne(self):
        reactions = chaine(3)
        matrice, _ = exactitude.contraintes(reactions, sorted(reactions))
        self.assertTrue(np.array_equal(matrice[:, 1], [-1.0, 1.0]))


class TestCapacites(unittest.TestCase):
    def test_maximum_exact_sur_une_chaine(self):
        reactions = chaine(3)
        matrice, bornes = exactitude.contraintes(reactions, sorted(reactions))
        # Le débit est limité par la réaction la plus étroite de la chaîne.
        self.assertEqual(exactitude.capacites(matrice, bornes), [1.0, 1.0, 1.0])

    def test_propagation_egale_le_solveur_sur_cette_chaine(self):
        reactions = chaine(3)
        matrice, bornes = exactitude.contraintes(reactions, sorted(reactions))
        from src.contraste_capacites import propager
        propagees = list(propager(matrice, bornes).values())
        self.assertEqual(
            exactitude.divergences(exactitude.capacites(matrice, bornes), propagees),
            {"reactions_comparees": 3, "reactions_divergentes": 0,
             "ecart_relatif_maximal": 0.0, "bornes_sous_l_exact": 0},
        )


class TestMesures(unittest.TestCase):
    def test_ecart_relatif_sans_division_par_zero(self):
        self.assertEqual(exactitude.ecart_relatif(0.0, 0.0), 0.0)
        self.assertEqual(exactitude.ecart_relatif(0.0, 1.0), 1.0)

    def test_divergence_comptee_au_dela_de_la_tolerance(self):
        mesure = exactitude.divergences([1.0, 1.0], [1.0 + 1e-9, 2.0])
        self.assertEqual(mesure["reactions_divergentes"], 1)
        self.assertEqual(mesure["reactions_comparees"], 2)
        self.assertAlmostEqual(mesure["ecart_relatif_maximal"], 0.5)

    def test_signe_discordant_compte(self):
        # Le solveur voit la première réaction perdre le plus, la propagation l'inverse.
        mesure = exactitude.signes_discordants(
            [10.0, 10.0], [5.0, 9.0], [10.0, 10.0], [9.0, 5.0])
        self.assertEqual(mesure, {"couples_compares": 1, "couples_discordants": 1,
                                  "reactions_sans_perte_definie": 0})

    def test_borne_sous_l_exact_signalee(self):
        # Une propagation inférieure au maximum exact invaliderait la comparaison.
        self.assertEqual(exactitude.divergences([2.0], [1.0])["bornes_sous_l_exact"], 1)
        self.assertEqual(exactitude.divergences([1.0], [2.0])["bornes_sous_l_exact"], 0)

    def test_reaction_sans_capacite_initiale_ecartee(self):
        mesure = exactitude.signes_discordants(
            [0.0, 10.0], [0.0, 5.0], [0.0, 10.0], [0.0, 5.0])
        self.assertEqual(mesure["reactions_sans_perte_definie"], 1)
        self.assertEqual(mesure["couples_compares"], 0)


class TestExamen(unittest.TestCase):
    def test_debit_nul_interdit_ecarte_le_sous_reseau(self):
        reactions = chaine(3)
        reactions["MAR00001"]["basse"] = 1.0
        index = exactitude.index_metabolites(reactions)
        rapport = exactitude.examiner(reactions, index, "ENSG00000000001")
        self.assertEqual(rapport["motif"], "débit nul interdit")

    def test_gene_sans_reaction_ecarte(self):
        reactions = chaine(3)
        index = exactitude.index_metabolites(reactions)
        rapport = exactitude.examiner(reactions, index, "ENSG00000009999")
        self.assertEqual(rapport["motif"], "aucune réaction interne")

    def test_aucune_capacite_reaction_par_reaction_rendue(self):
        reactions = chaine(3)
        index = exactitude.index_metabolites(reactions)
        rapport = exactitude.examiner(reactions, index, "ENSG00000000001")
        self.assertEqual(rapport["statut"], "comparé")
        self.assertEqual(
            sorted(rapport),
            ["bornes_sous_l_exact", "couples_compares", "couples_discordants",
             "ecart_relatif_maximal", "gene", "reactions_comparees",
             "reactions_divergentes", "reactions_du_gene",
             "reactions_sans_perte_definie", "statut"],
        )


class TestBilan(unittest.TestCase):
    def test_motifs_comptes_et_taille_respectee(self):
        reactions = chaine(3)
        bilan = exactitude.bilan(reactions, taille=1, graine=42, population=1)
        self.assertEqual(bilan["sous_reseaux_retenus"], 1)
        self.assertEqual(bilan["sous_reseaux_divergents"], 0)
        self.assertEqual(bilan["benefice_propre_du_solveur"], "aucun écart mesuré")
        self.assertEqual(bilan["cas_reserves_ouverts"], 0)

    def test_sous_reseau_ecarte_compte_par_motif(self):
        reactions = chaine(3)
        reactions["MAR00001"]["basse"] = 1.0
        bilan = exactitude.bilan(reactions, taille=1, graine=42, population=1)
        self.assertEqual(bilan["sous_reseaux_retenus"], 0)
        self.assertEqual(bilan["ecartes_par_motif"], {"débit nul interdit": 1})


if __name__ == "__main__":
    unittest.main()
