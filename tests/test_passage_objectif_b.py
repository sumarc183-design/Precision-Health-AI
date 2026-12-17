import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import passage_objectif_b as run


class PassageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "passage-unique-objectif-b"
        self.draw = self.root / run.DRAW
        self.draw.write_bytes(json.dumps([
            dict(gene=f"G{i}", variant="V", change="p.Ala1Gly", dbsnp="-", verite=["MONDO:1"])
            for i in range(120)
        ]).encode())
        self.enterContext(patch.object(run, "FOLDER", self.root))
        self.enterContext(patch.object(run, "DIGEST", run._hash(self.draw)))
        self.options = dict(transport=self.fail, plan_sha256=run._hash(run.PLAN),
                            sources={host: dict(version="demo", licence="fictive") for host in
                                     ("rest.ensembl.org", "api.platform.opentargets.org",
                                      "eutils.ncbi.nlm.nih.gov")})

    def test_only_one_concurrent_start(self):
        def launch(_):
            try:
                return run.run_once(**self.options)["decision"]
            except FileExistsError:
                return "bloqué"
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(launch, range(2)), ["bloqué", "non mesurable"])
        self.assertTrue((self.folder / "fin.json").exists())

    def test_corruption_stops_before_transport_and_preserves_lock(self):
        self.draw.write_bytes(b"[]")
        with self.assertRaises(ValueError):
            run.run_once(**self.options)
        self.assertFalse((self.folder / "fin.json").exists())
        with self.assertRaises(FileExistsError):
            run.run_once(**self.options)

    def test_missing_source_prevents_reservation(self):
        self.options["sources"].clear()
        with self.assertRaises(ValueError):
            run.run_once(**self.options)
        self.assertFalse(self.folder.exists())

    def test_bad_evidence_digest_prevents_reservation(self):
        (self.root / "provenance-objectif-b.json").write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "provenance"):
            run.run_once(**self.options, evidence_sha256="0" * 64)
        self.assertFalse(self.folder.exists())

    def test_evidence_is_sealed_but_never_sent_to_the_engines(self):
        evidence = self.root / "provenance-objectif-b.json"
        evidence.write_bytes(b'[{"gene":"G0","variant":"V","uniprot":{}}]')
        def fake(case, **kwargs):
            self.assertEqual(set(case), {"gene", "variant", "change", "dbsnp"})
            if case["gene"] not in ("G0", "G1"):
                return dict(case, abstention="indisponible")
            return dict(case, candidates=[{"id": "MONDO:1"}], conditions=[])
        with patch.object(run, "fetch_case", side_effect=fake):
            result = run.run_once(**self.options, evidence_sha256=run._hash(evidence))
        self.assertEqual(len(result["provenance"]["lacunes"]), 2)
        self.assertEqual(result["decision"], "non mesurable")
        start = json.loads((self.folder / "debut.json").read_bytes())
        self.assertEqual(start["provenance_sha256"], run._hash(evidence))

    def test_capture_before_decode(self):
        raw = b"not-json"
        capture = run._capture(self.root, lambda *args: raw, self.options["sources"])
        self.assertEqual(capture("https://rest.ensembl.org/demo"), raw)
        entry = json.loads((self.root / "reponse-0001.json").read_bytes())
        self.assertEqual(entry["sha256"], sha256(raw).hexdigest())
        self.assertEqual((self.root / "reponse-0001.bin").read_bytes(), raw)

    def test_masking_and_interruption(self):
        def stop(case, **kwargs):
            self.assertNotIn("verite", case)
            raise RuntimeError("interruption")
        with patch.object(run, "fetch_case", side_effect=stop):
            with self.assertRaisesRegex(RuntimeError, "interruption"):
                run.run_once(**self.options)
        with self.assertRaises(FileExistsError):
            run.run_once(**self.options)

    def test_archive_failure_stops_the_passage(self):
        capture = run._capture(self.root / "absent", lambda *args: b"{}", self.options["sources"])
        with self.assertRaises(RuntimeError):
            capture("https://rest.ensembl.org/demo")
