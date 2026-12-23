import unittest
from pathlib import Path
from unittest.mock import patch

from src.recouvrement_prism import audit, comparer, par_serie


class TestPrism(unittest.TestCase):
    def setUp(self):
        self.ligne = dict(row_name="A", depmap_id="ACH-000001", passed_str_profiling="TRUE")
        self.groupe = dict(row_name="A", screen_id="X", passed_str_profiling="TRUE")
        self.series = [{"screen_id": "X"}]

    def test_serie_reelle_et_dedoublonnage(self):
        lignes = [self.ligne, dict(self.ligne, row_name="B", depmap_id="NA")]
        groupes = [self.groupe, self.groupe, dict(self.groupe, row_name="B"),
                   dict(self.groupe, screen_id="Z", row_name="C")]
        self.assertEqual(par_serie(lignes, groupes, self.series), {"X": {"ACH-000001"}})

    def test_pas_de_jointure_ambigue(self):
        for groupes in ([dict(self.groupe, depmap_id="ACH-000002")],
                        [dict(self.groupe, row_name="absent")]):
            with self.assertRaises(ValueError):
                par_serie([self.ligne], groupes, self.series)
        with self.assertRaises(ValueError):
            par_serie([self.ligne] * 2, [self.groupe], self.series)

    def test_controle_identite_aux_deux_etapes(self):
        for cle in (self.groupe, self.ligne):
            with self.subTest(cle=cle):
                cle["passed_str_profiling"] = "FALSE"
                with self.assertRaises(ValueError):
                    par_serie([self.ligne], [self.groupe], self.series)
                cle["passed_str_profiling"] = "TRUE"

    def test_inclusion_et_absence_de_preuve(self):
        a = {"X": {"a", "b"}, "Y": {"a"}}
        rapport = comparer(a, {"Z": {"b"}})
        self.assertEqual(rapport["communs"], 1)
        self.assertEqual(rapport["secondaire_seul"], 0)
        self.assertEqual(comparer(a, {"Z": {"c"}})["separation"], "origines à vérifier")
        self.assertEqual(comparer(a, {})["statut"], "données insuffisantes")

    def test_absence_et_alteration(self):
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError):
            self.assertEqual(audit(Path("demo"))["statut"], "données insuffisantes")
        with patch.object(Path, "read_bytes", return_value=b"invalide"):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                audit(Path("demo"))
