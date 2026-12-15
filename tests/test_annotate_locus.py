"""Vérifie l'ordre d'enregistrement et l'absence de choix sur un locus tiré."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import annotate_locus  # noqa: E402


FICHE = {
    "result": {
        "uids": ["4825177"],
        "4825177": {
            "genes": [{"symbol": "CBL"}],
            "variation_set": [{
                "canonical_spdi": "NC_000011.10:119285076:T:G",
                "variation_name": "NM_005188.4(CBL):c.1540T>G (p.Ser514Ala)",
            }],
        },
    },
}

VEP = [{
    "assembly_name": "GRCh38",
    "seq_region_name": "11",
    "start": 119285077,
    "end": 119285077,
    "allele_string": "T/G",
    "transcript_consequences": [
        {"transcript_id": "ENST00000264033", "gene_id": "ENSG00000110395",
         "variant_allele": "G", "amino_acids": "S/A", "protein_start": 514,
         "mane_select": "NM_005188.4",
         "alphamissense": {"am_class": "likely_benign", "am_pathogenicity": 0.07}},
        {"transcript_id": "ENST00000000002", "gene_id": "ENSG00000110395",
         "variant_allele": "G", "amino_acids": "S/A", "protein_start": 514,
         "alphamissense": {"am_class": "likely_benign", "am_pathogenicity": 0.07}},
    ],
}]

PLATFORM = {"data": {"meta": {"dataVersion": {"year": 26, "month": 9, "iteration": 0}},
                     "target": {"id": "ENSG00000110395", "approvedSymbol": "CBL",
                                "associatedDiseases": {"count": 0, "rows": []}}}}


class ChromosomeTests(unittest.TestCase):
    def test_known_accessions_map_to_their_chromosome(self):
        for accession, expected in (
            ("NC_000011.10", "11"), ("NC_000002.12", "2"),
            ("NC_000023.11", "X"), ("NC_000024.10", "Y"),
        ):
            with self.subTest(accession=accession):
                self.assertEqual(
                    annotate_locus.chromosome_of(f"{accession}:1:A:G"), expected,
                )

    def test_an_unknown_accession_is_refused(self):
        for spdi in ("NG_012232.1:1:A:G", "NC_000099.1:1:A:G"):
            with self.subTest(spdi=spdi):
                with self.assertRaises(annotate_locus.Refused):
                    annotate_locus.chromosome_of(spdi)


class AnnotationOrderTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)
        self.record = self.folder / "clinvar-4825177.json"
        self.record.write_text(json.dumps(FICHE), encoding="utf-8")
        self.manifest = self.folder / "locus.json"
        self.manifest.write_text(
            json.dumps({"version": 1, "graine": 42, "etat": "avant tirage", "loci": {}}),
            encoding="utf-8",
        )
        self.calls = []

    def answer(self, url, body=None):
        self.calls.append(url)
        if "info/assembly" in url:
            return json.dumps({"length": 135086622}).encode()
        if "vep/human/region" in url:
            self.assertIn("mane=1", url, "la règle A exige le paramètre MANE")
            self.assertIn("AlphaMissense=1", url)
            return json.dumps(VEP).encode()
        if url == annotate_locus.OPENTARGETS:
            declared = json.loads(self.manifest.read_bytes())
            self.assertIn(
                "vep", declared["loci"]["tire-4825177"]["reponses"],
                "l'empreinte VEP doit être inscrite avant d'interroger Open Targets",
            )
            return json.dumps(PLATFORM).encode()
        raise AssertionError(f"requête inattendue : {url}")

    def run_annotation(self):
        with (
            patch.object(annotate_locus, "DATA_DIR", self.folder),
            patch.object(annotate_locus, "request_json", side_effect=self.answer),
        ):
            return annotate_locus.annotate("tire-4825177", self.record, self.manifest)

    def test_the_three_fingerprints_are_recorded(self):
        result = self.run_annotation()
        declared = json.loads(self.manifest.read_bytes())["loci"]["tire-4825177"]
        self.assertEqual(
            sorted(declared["reponses"]), ["clinvar", "opentargets", "vep"],
        )
        for key, fingerprint in result["sha256"].items():
            self.assertEqual(declared["reponses"][key][1], fingerprint)
            self.assertEqual(len(fingerprint), 64)

    def test_no_disease_is_invented_when_clinvar_declares_none(self):
        self.run_annotation()
        declared = json.loads(self.manifest.read_bytes())["loci"]["tire-4825177"]
        self.assertNotIn("disease_id", declared)
        self.assertNotIn("transcript", declared,
                         "le transcrit vient de la règle MANE, pas du manifeste")

    def test_the_coordinates_come_from_the_sealed_record(self):
        result = self.run_annotation()
        self.assertEqual(result["spdi"], "NC_000011.10:119285076:T:G")
        declared = json.loads(self.manifest.read_bytes())["loci"]["tire-4825177"]
        self.assertEqual(declared["chromosome"], "11")
        self.assertEqual(declared["contig_length"], 135086622)

    def test_two_genes_stop_the_locus_instead_of_choosing(self):
        divergent = json.loads(json.dumps(VEP))
        divergent[0]["transcript_consequences"][1]["gene_id"] = "ENSG00000999999"
        with (
            patch.object(annotate_locus, "DATA_DIR", self.folder),
            patch.object(annotate_locus, "request_json",
                         side_effect=lambda url, body=None: (
                             json.dumps({"length": 1}).encode()
                             if "info/assembly" in url else json.dumps(divergent).encode()
                         )),
        ):
            with self.assertRaises(annotate_locus.Refused) as raised:
                annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertIn("2 gènes", str(raised.exception))

    def test_a_record_without_canonical_spdi_is_refused(self):
        mutilated = json.loads(json.dumps(FICHE))
        del mutilated["result"]["4825177"]["variation_set"][0]["canonical_spdi"]
        self.record.write_text(json.dumps(mutilated), encoding="utf-8")
        with self.assertRaises(annotate_locus.Refused) as raised:
            annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertIn("SPDI", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
