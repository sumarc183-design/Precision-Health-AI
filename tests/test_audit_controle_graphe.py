import unittest
from pathlib import Path
from unittest.mock import patch

from src.audit_controle_graphe import audit, sensibilite


class TestControleGraphe(unittest.TestCase):
    def setUp(self):
        self.ids = list("abcd")
        self.table = [{"genes": i, "geneSymbols": i.upper()} for i in self.ids]

    def bilan(self, table):
        return sensibilite(self.ids + self.ids, table, population=4, taille=2)

    def test_meme_ordre_ne_prouve_pas_historique(self):
        rapport = self.bilan(self.table)
        self.assertEqual(rapport["union"], 2)
        self.assertEqual(rapport["intersection"], 2)
        self.assertIn("non établies", rapport["statut"])

    def test_ordre_table_change_les_identites(self):
        rapport = self.bilan(self.table[1:] + self.table[:1])
        self.assertEqual(rapport["communs_par_paire"]["ensembl/table"], 1)
        self.assertEqual(rapport["union"], 3)

    def test_refus_ambiguite_et_absence(self):
        for table in (self.table[:-1], self.table * 2,
                      self.table[:-1] + [{"genes": "d", "geneSymbols": "A"}]):
            with self.assertRaises(ValueError):
                self.bilan(table)

    def test_sources_avant_analyse(self):
        with patch("src.audit_controle_graphe.parse_model") as parse:
            with patch("src.audit_controle_graphe.verified", side_effect=[b"", ValueError]):
                with self.assertRaises(ValueError):
                    audit(Path("fictif"))
            with patch("src.audit_controle_graphe.verified", side_effect=FileNotFoundError):
                self.assertEqual(audit(Path("fictif"))["statut"], "données insuffisantes")
            parse.assert_not_called()
