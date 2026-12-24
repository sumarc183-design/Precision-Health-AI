import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import provenance_fonction as pf


class TestProvenanceFonction(unittest.TestCase):
    def test_comparaison_absente_ou_vide(self):
        self.assertIsNone(pf.intersection(set(), {"1"}))
        self.assertIsNone(pf.intersection({"1"}, set()))
        self.assertEqual(pf.intersection({"1"}, {"2"}), 0)
        self.assertEqual(pf.intersection({"1"}, {"1", "2"}), 1)

    def test_liens_sans_reference_et_mauvaise_entree(self):
        groupe = {"dbfrom": "clinvar", "ids": ["123"]}
        doc = {"header": {"type": "elink", "version": "0.3"}, "linksets": [groupe]}
        self.assertEqual(pf.liens(doc, "123"), set())
        with self.assertRaises(ValueError):
            pf.liens(doc, "124")
        source = {"dbto": "pubmed", "linkname": "clinvar_pubmed", "links": ["12", "12"]}
        groupe["linksetdbs"] = [source]
        self.assertEqual(pf.liens(doc, "123"), {"12"})
        for contenu in ("12", ["inconnu"], ["00"]):
            source["links"] = contenu
            with self.assertRaises(ValueError):
                pf.liens(doc, "123")

    def test_separer_les_substitutions_a_la_meme_position(self):
        def annotation(identifiant, alt, pmid):
            return dict(type="Natural variant", featureId=identifiant,
                        location={"start": {"value": 7}, "end": {"value": 7}},
                        alternativeSequence={"originalSequence": "A", "alternativeSequences": alt},
                        evidences=[{"source": "PubMed", "id": pmid}])
        fiche = {"primaryAccession": "EXEMPLE", "features": [
            annotation("v1", ["S"], "1"), annotation("v2", ["T"], "2"),
            annotation("v3", ["S", "T"], "3")]}
        self.assertEqual(pf.citations(fiche, "EXEMPLE", "A7S"),
                         ({"1", "2", "3"}, {"1"}, {"EXEMPLE#v1"}))
        with self.assertRaises(ValueError):
            pf.citations(fiche, "AUTRE", "A7S")

    def test_empreinte_avant_decodage(self):
        with tempfile.TemporaryDirectory(dir=pf.ROOT) as dossier:
            chemin = Path(dossier) / "archive.json"
            chemin.write_bytes(b"{}")
            with patch.object(pf.json, "loads") as decode:
                with self.assertRaises(ValueError):
                    pf.archive(chemin, "0" * 64)
                decode.assert_not_called()

    def test_meme_publication_et_meme_contributeur_ne_valident_pas_independance(self):
        meta = {"primaryPublicationIdentifiers": [
            {"dbName": "PubMed", "identifier": "12", "doi": "EXEMPLE"}],
            "contributors": [{"orcidId": "identifiant-fictif"}]}
        with (patch.object(pf, "archive", return_value={"loci": {}}),
              patch.object(pf, "read", return_value=meta),
              patch.object(pf, "eligible"),
              patch.object(pf, "temoins", return_value=({}, {"1"}, {"2"}, {"3"}))):
            r = pf.audit()
        self.assertFalse(r["independance_etablie"])
        self.assertEqual(r["statut"], "données insuffisantes")
        self.assertTrue(all(x["orcid"] == x["pmids"] == x["doi"] == 1 for x in r["partage"]))
