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

    def test_changed_response_preserves_original_bytes_and_manifest(self):
        self.run_annotation()
        path = self.folder / "ensembl-locus-tire-4825177.json"
        original, manifest = path.read_bytes(), self.manifest.read_bytes()
        with patch.object(annotate_locus, "DATA_DIR", self.folder):
            with self.assertRaises(annotate_locus.Refused):
                annotate_locus.archive_response("tire-4825177", "vep", path.name, b"[]", self.manifest)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.manifest.read_bytes(), manifest)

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

    def test_two_mane_genes_stop_the_locus_instead_of_choosing(self):
        divergent = json.loads(json.dumps(VEP))
        divergent[0]["transcript_consequences"][1]["gene_id"] = "ENSG00000999999"
        divergent[0]["transcript_consequences"][1]["mane_select"] = "NM_000999.1"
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
        self.assertIn("MANE Select", str(raised.exception))

    def test_a_record_without_canonical_spdi_is_refused(self):
        mutilated = json.loads(json.dumps(FICHE))
        del mutilated["result"]["4825177"]["variation_set"][0]["canonical_spdi"]
        self.record.write_text(json.dumps(mutilated), encoding="utf-8")
        with self.assertRaises(annotate_locus.Refused) as raised:
            annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertIn("SPDI", str(raised.exception))

    def test_a_locus_without_alphamissense_is_still_declared(self):
        """ABI2 : faux-sens annoté, MANE Select présent, aucune prédiction."""
        muted = json.loads(json.dumps(VEP))
        for annotation in muted[0]["transcript_consequences"]:
            annotation.pop("alphamissense", None)
        with (
            patch.object(annotate_locus, "DATA_DIR", self.folder),
            patch.object(annotate_locus, "request_json",
                         side_effect=lambda url, body=None: self.answer(
                             url, body) if "vep" not in url
                         else json.dumps(muted).encode()),
        ):
            result = annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertEqual(result["annotations_alphamissense"], 0)
        self.assertEqual(result["gene"], "ENSG00000110395")
        declared = json.loads(self.manifest.read_bytes())["loci"]["tire-4825177"]
        self.assertEqual(sorted(declared["reponses"]), ["clinvar", "opentargets", "vep"])

    def test_a_downstream_mane_gene_does_not_create_an_ambiguity(self):
        """RFX1 : un second gène MANE, mais sans conséquence protéique."""
        overlapping = json.loads(json.dumps(VEP))
        overlapping[0]["transcript_consequences"][1].update({
            "gene_id": "ENSG00000132017", "mane_select": "NM_138353.4",
            "consequence_terms": ["downstream_gene_variant"],
            "amino_acids": None, "protein_start": None,
        })
        overlapping[0]["transcript_consequences"][1].pop("alphamissense", None)
        with (
            patch.object(annotate_locus, "DATA_DIR", self.folder),
            patch.object(annotate_locus, "request_json",
                         side_effect=lambda url, body=None: self.answer(url, body)
                         if "vep" not in url else json.dumps(overlapping).encode()),
        ):
            result = annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertEqual(
            result["gene"], "ENSG00000110395",
            "le gène retenu est celui dont l'annotation MANE code une protéine",
        )

    def test_two_coding_mane_genes_still_stop_the_locus(self):
        divergent = json.loads(json.dumps(VEP))
        divergent[0]["transcript_consequences"][1].update({
            "gene_id": "ENSG00000999999", "mane_select": "NM_000999.1",
        })
        with (
            patch.object(annotate_locus, "DATA_DIR", self.folder),
            patch.object(annotate_locus, "request_json",
                         side_effect=lambda url, body=None: self.answer(url, body)
                         if "vep" not in url else json.dumps(divergent).encode()),
        ):
            with self.assertRaises(annotate_locus.Refused) as raised:
                annotate_locus.annotate("tire-4825177", self.record, self.manifest)
        self.assertIn("conséquence protéique", str(raised.exception))

    def test_the_tool_revision_is_recorded_with_the_locus(self):
        self.run_annotation()
        declared = json.loads(self.manifest.read_bytes())["loci"]["tire-4825177"]
        self.assertIn("outil_commit", declared)
        self.assertTrue(declared["outil_commit"])


class BatchContainmentTests(unittest.TestCase):
    def test_a_refused_locus_is_reported_and_the_batch_continues(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / annotate_locus.DRAW_FILE).write_text(json.dumps({"loci": [
                {"clinvar_id": "1", "rang": 1}, {"clinvar_id": "2", "rang": 2},
            ]}), encoding="utf-8")
            mutilated = json.loads(json.dumps(FICHE))
            del mutilated["result"]["4825177"]["variation_set"][0]["canonical_spdi"]
            (folder / "clinvar-1.json").write_text(json.dumps(mutilated), encoding="utf-8")
            (folder / "clinvar-2.json").write_text(json.dumps(mutilated), encoding="utf-8")
            manifest = folder / "locus.json"
            manifest.write_text(json.dumps({"version": 1, "loci": {}}), encoding="utf-8")
            results = annotate_locus.annotate_all(folder, manifest)
        self.assertEqual(len(results), 2, "le lot doit traiter les deux loci")
        for result in results:
            self.assertIn("annotation_impossible", result)
            self.assertIn("SPDI", result["annotation_impossible"])

class ResumeTests(unittest.TestCase):
    """Une empreinte inscrite ne doit jamais être remplacée par une reprise."""

    def manifest(self, directory, entry):
        path = Path(directory) / "locus.json"
        path.write_text(json.dumps({"version": 1, "loci": {"tire-1": entry}}),
                        encoding="utf-8")
        return path

    COMPLETE = {
        "spdi": "NC_000011.10:1:T:G", "contig_length": 135086622,
        "reponses": {"vep": ["v.json", "a" * 64], "clinvar": ["c.json", "b" * 64],
                     "opentargets": ["o.json", "c" * 64]},
    }

    def test_a_complete_locus_is_recognised(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.manifest(directory, self.COMPLETE)
            self.assertTrue(annotate_locus.already_declared("tire-1", path))

    def test_an_incomplete_locus_is_not_recognised(self):
        for missing in ("spdi", "contig_length"):
            with self.subTest(champ=missing), tempfile.TemporaryDirectory() as directory:
                entry = {k: v for k, v in self.COMPLETE.items() if k != missing}
                path = self.manifest(directory, entry)
                self.assertFalse(annotate_locus.already_declared("tire-1", path))
        with tempfile.TemporaryDirectory() as directory:
            entry = json.loads(json.dumps(self.COMPLETE))
            del entry["reponses"]["opentargets"]
            path = self.manifest(directory, entry)
            self.assertFalse(annotate_locus.already_declared("tire-1", path))

    def test_a_resume_does_not_touch_a_declared_locus(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / annotate_locus.DRAW_FILE).write_text(
                json.dumps({"loci": [{"clinvar_id": "1", "rang": 1}]}), encoding="utf-8")
            (folder / "clinvar-1.json").write_text(json.dumps(FICHE), encoding="utf-8")
            path = self.manifest(directory, self.COMPLETE)
            before = path.read_bytes()
            with patch.object(annotate_locus, "request_json") as called:
                results = annotate_locus.annotate_all(folder, path)
            called.assert_not_called()
            self.assertEqual(results, [{"cas": "tire-1", "deja_declare": True}])
            self.assertEqual(path.read_bytes(), before,
                             "le manifeste doit rester intact")


class FingerprintGuardTests(unittest.TestCase):
    """Une empreinte inscrite ne se remplace pas, même partiellement déclarée."""

    def manifest(self, directory, entry):
        path = Path(directory) / "locus.json"
        path.write_text(json.dumps({"version": 1, "loci": {"tire-1": entry}}),
                        encoding="utf-8")
        return path

    def test_recording_the_same_response_twice_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.manifest(directory, {})
            first = annotate_locus.record_fingerprint(
                "tire-1", "vep", "v.json", b"meme contenu", path)
            second = annotate_locus.record_fingerprint(
                "tire-1", "vep", "v.json", b"meme contenu", path)
            self.assertEqual(first, second)

    def test_a_different_response_under_the_same_key_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.manifest(directory, {})
            annotate_locus.record_fingerprint(
                "tire-1", "vep", "v.json", b"premiere reponse", path)
            before = path.read_bytes()
            with self.assertRaises(annotate_locus.Refused) as raised:
                annotate_locus.record_fingerprint(
                    "tire-1", "vep", "v.json", b"autre reponse", path)
            self.assertIn("ne se remplace pas", str(raised.exception))
            self.assertEqual(path.read_bytes(), before,
                             "le manifeste ne doit pas changer")

    def test_a_partially_declared_locus_keeps_its_recorded_fingerprint(self):
        """Le cas RFX1 : une seule empreinte inscrite, le reste à faire."""
        with tempfile.TemporaryDirectory() as directory:
            path = self.manifest(
                directory, {"reponses": {"vep": ["v.json", "a" * 64]}})
            self.assertFalse(annotate_locus.already_declared("tire-1", path))
            with self.assertRaises(annotate_locus.Refused):
                annotate_locus.record_fingerprint(
                    "tire-1", "vep", "v.json", b"nouvelle reponse", path)


class TransientRefusalTests(unittest.TestCase):
    def test_a_server_error_is_retried_then_named(self):
        import urllib.error
        refusal = urllib.error.HTTPError("u", 500, "boom", None, None)
        with (
            patch.object(annotate_locus, "PAUSE_SECONDS", 0),
            patch("urllib.request.urlopen", side_effect=refusal),
        ):
            with self.assertRaises(annotate_locus.Refused) as raised:
                annotate_locus.request_json("https://exemple/test")
        self.assertIn("HTTP 500", str(raised.exception))
        self.assertIn(f"{annotate_locus.RETRIES} essais", str(raised.exception))

    def test_a_bad_request_is_not_retried(self):
        import urllib.error
        refusal = urllib.error.HTTPError("u", 400, "bad", None, None)
        with (
            patch.object(annotate_locus, "PAUSE_SECONDS", 0),
            patch("urllib.request.urlopen", side_effect=refusal) as opened,
        ):
            with self.assertRaises(annotate_locus.Refused):
                annotate_locus.request_json("https://exemple/test")
        self.assertEqual(opened.call_count, 1, "une requête mal formée ne se réessaie pas")


if __name__ == "__main__":
    unittest.main()
