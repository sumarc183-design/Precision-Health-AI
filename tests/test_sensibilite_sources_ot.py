import unittest
from unittest.mock import patch

from src import sensibilite_sources_ot as ot


def ligne(cle, *noms):
    return cle, [{"id": nom, "score": 0.1} for nom in noms]


class SourcesTests(unittest.TestCase):
    def test_masquage_et_egalite_sans_departage_par_le_rang(self):
        lignes = [ligne("M:1", "EVA", "eva_somatic", "uniprot_literature", "X"),
                  ligne("M:2", "Y"), ligne("M:3", "uniprot_variants")]
        a = ot.comparer(lignes, "M_1")
        b = ot.comparer(lignes[::-1], "M:1")
        self.assertNotEqual(a.pop("rang_open_targets"), b.pop("rang_open_targets"))
        self.assertEqual(a, b)
        self.assertEqual(a["rang_par_nombre_de_sources"], [1, 2])
        self.assertEqual(a["sans_soutien"], 1)
        self.assertEqual(a["rangs_par_retrait"], {"x": None, "y": [1, 1]})
        self.assertEqual(a["abstentions_apres_retrait"], 1)

    def test_retrait_sur_toutes_les_candidates(self):
        r = ot.comparer([ligne("M:1", "A", "B"), ligne("M:2", "B", "C", "D")], "M:1")
        self.assertEqual(r["rang_par_nombre_de_sources"], [2, 2])
        self.assertEqual(r["rangs_par_retrait"]["b"], [2, 2])
        self.assertEqual(r["rangs_par_retrait"]["d"], [1, 2])

    def test_abstention(self):
        for scores in ([], [{"id": "x", "score": True}], [{"id": "x", "score": 0}],
                       [{"id": "x", "score": float("nan")}], [{"id": "eva", "score": 1}]):
            self.assertEqual(ot.comparer([("M:1", scores)], "M:1")["statut"],
                             "données insuffisantes")
        self.assertEqual(ot.comparer([ligne("M:1", "A")], "M:2")["statut"],
                         "données insuffisantes")

    def test_doublons(self):
        for lignes in ([ligne("M:1", "A", "a")], [ligne("M:1", "A"), ligne("M_1", "B")]):
            with self.assertRaises(ValueError):
                ot.comparer(lignes, "M:1")

    def test_empreinte_avant_decodage(self):
        with patch.object(ot, "FOLDER") as dossier, patch.object(ot.json, "loads") as decoder:
            dossier.__truediv__.return_value.read_bytes.return_value = b"modifie"
            with self.assertRaises(ValueError):
                ot.audit()
            decoder.assert_not_called()
