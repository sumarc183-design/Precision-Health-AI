import json
import unittest
from pathlib import Path
from unittest.mock import patch

from src import identification_tirage_30 as identification

LIGNES = [{"genes": f"ENSG{i:011d}", "geneSymbols": f"G{i}"} for i in range(5)]
OCCURRENCES = [f"ENSG{i:011d}" for i in (3, 1, 4, 0, 2)]


class TestOrdres(unittest.TestCase):
    def test_quatre_ordres_distincts(self):
        quatre = identification.ordres(OCCURRENCES, LIGNES, population=5)
        self.assertEqual(sorted(quatre), ["ensembl", "regles", "symboles", "table"])
        self.assertEqual(quatre["regles"], OCCURRENCES)
        self.assertEqual(quatre["ensembl"], sorted(OCCURRENCES))
        self.assertEqual(quatre["table"], [ligne["genes"] for ligne in LIGNES])

    def test_population_inattendue_refusee(self):
        with self.assertRaisesRegex(ValueError, "Population"):
            identification.ordres(OCCURRENCES, LIGNES, population=99)

    def test_symbole_vide_refuse(self):
        lignes = [dict(ligne) for ligne in LIGNES]
        lignes[2]["geneSymbols"] = "  "
        with self.assertRaisesRegex(ValueError, "ambiguë"):
            identification.ordres(OCCURRENCES, lignes, population=5)


class TestTirages(unittest.TestCase):
    def test_graine_fixe_et_generateur_neuf(self):
        quatre = identification.ordres(OCCURRENCES, LIGNES, population=5)
        premier = identification.tirages(quatre, taille=3)
        self.assertEqual(premier, identification.tirages(quatre, taille=3))
        self.assertTrue(all(len(g) == 3 for g in premier.values()))


class TestComparer(unittest.TestCase):
    """Le réseau est remplacé par un compteur de pertes contrôlé par le test."""

    def _comparer(self, pertes):
        groupes = {nom: list(pertes[nom]) for nom in pertes}
        valeurs = {gene: perte for groupe in pertes.values()
                   for gene, perte in zip(groupe, groupe)}

        def atteignables(reactions, departs, blocked=()):
            if not blocked:
                return frozenset(range(1000))
            return frozenset(range(1000 - int(blocked[0])))

        with patch.object(identification, "reachable_metabolites", atteignables), \
                patch.object(identification, "reactions_of_gene",
                             lambda regles, gene: frozenset({gene})):
            return identification.comparer([], {}, (), groupes), valeurs

    def test_un_seul_ordre_compatible(self):
        onze = [0] * 19 + [1] * 11
        douze_et_97 = [0] * 18 + [1] * 11 + [97]
        bilan, _ = self._comparer({"ensembl": douze_et_97, "regles": onze,
                                   "table": onze, "symboles": onze})
        self.assertEqual(bilan["ordres_compatibles"], ["ensembl"])
        self.assertIn("ensembl", bilan["lecture"])
        self.assertIn("indice", bilan["lecture"])
        self.assertEqual(bilan["par_ordre"]["ensembl"]["avec_perte"], 12)
        self.assertEqual(bilan["par_ordre"]["ensembl"]["maximum"], 97)

    def test_plusieurs_ordres_compatibles_restent_indetermines(self):
        douze_et_97 = [0] * 18 + [1] * 11 + [97]
        bilan, _ = self._comparer({"ensembl": douze_et_97, "regles": douze_et_97,
                                   "table": [0] * 30, "symboles": [0] * 30})
        self.assertEqual(bilan["ordres_compatibles"], ["ensembl", "regles"])
        self.assertIn("indéterminé", bilan["lecture"])

    def test_aucun_ordre_compatible(self):
        bilan, _ = self._comparer({nom: [0] * 30 for nom in
                                   ("ensembl", "regles", "table", "symboles")})
        self.assertEqual(bilan["ordres_compatibles"], [])
        self.assertIn("n'est pas parmi ces quatre ordres", bilan["lecture"])

    def test_un_seul_chiffre_ne_suffit_pas(self):
        # Douze gènes avec perte mais un maximum de 96 : non compatible.
        douze_et_96 = [0] * 18 + [1] * 11 + [96]
        bilan, _ = self._comparer({"ensembl": douze_et_96, "regles": [0] * 30,
                                   "table": [0] * 30, "symboles": [0] * 30})
        self.assertEqual(bilan["par_ordre"]["ensembl"]["avec_perte"], 12)
        self.assertEqual(bilan["ordres_compatibles"], [])

    def test_aucune_perte_individuelle_rendue(self):
        """Le bilan ne doit contenir aucune perte gène par gène."""
        douze_et_97 = [0] * 18 + [1] * 11 + [97]
        bilan, valeurs = self._comparer({"ensembl": douze_et_97, "regles": [0] * 30,
                                        "table": [0] * 30, "symboles": [0] * 30})
        texte = json.dumps(bilan, ensure_ascii=False)
        for champ in ("avec_perte", "maximum", "sans_reaction"):
            self.assertIn(champ, texte)
        self.assertEqual(set(bilan["par_ordre"]["ensembl"]),
                         {"avec_perte", "maximum", "sans_reaction"})
        self.assertEqual(bilan["identites_historiques"], "données insuffisantes")
        self.assertEqual(bilan["cas_reserves_ouverts"], 0)
        self.assertTrue(valeurs)


class TestIdentification(unittest.TestCase):
    def test_modele_absent(self):
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError):
            self.assertEqual(identification.identification(),
                             {"statut": "données insuffisantes",
                              "motif": "modèle absent"})


if __name__ == "__main__":
    unittest.main()
