import unittest
from unittest.mock import patch

from src import extension_fonction as app


def scores(name, rows):
    return "accession,hgvs_pro,score\n" + "".join(
        f"urn:mavedb:{name}#{i},{hgvs},{value}\n"
        for i, (hgvs, value) in enumerate(rows, 1))


class ExtensionTests(unittest.TestCase):
    def test_duplicates_missing_and_historical_position(self):
        name = "00001319-a-1"
        rows = [("p.Ala1Gly", 0), ("p.Ala1Gly", -1), ("p.Ala2=", 2),
                ("p.Ala3Ter", 1), ("p.Ala4Val", "NA"), ("p.Ala5Val", "nan"),
                ("p.Ala178Pro", 2), ("p.Ala6Cys", "inf")]
        self.assertEqual(app.measured(scores(name, rows), name, len(rows), "A" * 178),
                         {("Ala", 1, "Gly")})

    def test_domain_coordinates_and_identity(self):
        name = "00000716-a-1"
        table = scores(name, [("p.Ser1Gly", -1)])
        self.assertEqual(app.measured(table, name, 1, "S"), {("Ser", 854, "Gly")})
        for key, count, seq in [(name, 2, "S"), (name, 1, "A"), ("00001320-a-1", 1, "S")]:
            with self.assertRaises(ValueError):
                app.measured(table, key, count, seq)

    def test_duplicate_accession(self):
        name = "00000716-a-1"
        text = scores(name, [("p.Ser1Gly", 1), ("p.Ser1Cys", 2)]).replace("#2", "#1")
        with self.assertRaises(ValueError):
            app.measured(text, name, 2, "S")

    def test_restricted_license_prevents_use(self):
        name = "00001319-a-1"
        target = dict(mappedHgncName="KCNQ1", uniprotIdFromMappedMetadata="P51787",
                      externalIdentifiers=[], targetSequence=dict(
                          sequenceType="protein", sequence="A" * 178, taxonomy={"code": 9606}))
        meta = dict(urn="urn:mavedb:" + name, private=False, publishedDate="2026-01-01",
                    primaryPublicationIdentifiers=["demo"], metaAnalyzesScoreSetUrns=[],
                    targetGenes=[target], license=dict(shortName="CC0", version="1.0"))
        app.eligible(meta, name)
        for changes in (dict(private=True), dict(dataUsagePolicy="restricted"),
                        dict(license=dict(shortName="CC BY-NC", version="4.0")),
                        dict(primaryPublicationIdentifiers=[])):
            with self.assertRaises(ValueError):
                app.eligible(dict(meta, **changes), name)

    def test_modified_archive_rejected_before_decode(self):
        with patch("pathlib.Path.read_bytes", return_value=b"not json"):
            with self.assertRaisesRegex(ValueError, "Archive modifiée"):
                app.read("CBL")
