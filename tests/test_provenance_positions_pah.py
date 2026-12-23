import unittest
from unittest.mock import patch

from src.provenance_positions_pah import audit, comparer


def variant(nom, debut, fin, *refs):
    return {"type": "Natural variant", "featureId": nom,
            "location": {"start": {"value": debut}, "end": {"value": fin}},
            "evidences": [{"source": "PubMed", "id": ref} for ref in refs]}


class TestProvenancePositions(unittest.TestCase):
    def setUp(self):
        self.base = [variant("A", 408, 408, "1"), variant("B", 407, 409, "2")]

    def test_exclusion_et_deduplication(self):
        lignes = self.base + [variant("C", 410, 410, "3", "4"),
                              variant("D", 415, 415, "3"), variant("E", 12, 12)]
        bilan = comparer(lignes, {"1", "3"}, {"2", "3", "4"})
        self.assertEqual(bilan["exclus"], 2)
        self.assertEqual(bilan["sans_pubmed"], 1)
        self.assertEqual(bilan["publications_distinctes"], 2)
        self.assertEqual(bilan["communs_uniprot"], ["3"])
        self.assertEqual(bilan["communs_clinvar"], ["3", "4"])
        self.assertEqual(bilan["communs_aux_trois"], ["3"])
        self.assertFalse(bilan["independance_etablie"])

    def test_absence_de_lien_ou_fiche_incomplete(self):
        for ligne in (variant("C", 410, 410, "5"), variant("C", None, 410, "1"),
                      variant("A", 410, 410, "1"), variant("C", 410, 410, "01")):
            bilan = comparer(self.base + [ligne], {"1"}, {"2"})
            self.assertEqual(bilan["statut"], "données insuffisantes")
            self.assertFalse(bilan["independance_etablie"])

    def test_archive_absente_ou_alteree(self):
        with patch("src.provenance_positions_pah.verified", side_effect=FileNotFoundError):
            self.assertEqual(audit()["statut"], "données insuffisantes")
        with patch("src.provenance_positions_pah.verified", side_effect=ValueError):
            with self.assertRaises(ValueError):
                audit()
