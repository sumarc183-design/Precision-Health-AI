import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import passage_objectif_b as run
from src.barriere_abstention import historical_reasons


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
        self.panel = self.root / "panel-abstention.json"
        self.outputs = self.root / "sorties-abstention.json"
        self.panel.write_bytes(b'["V"]')
        self.rows = [
            dict(cas=key, mode="historique", code=0,
                 sortie=dict(statut="données insuffisantes", motif=reason))
            for key, reason in sorted(historical_reasons().items())
        ]
        for mode, reason in (
            ("sans_condition", "condition ClinVar non confirmée pour DEMO"),
            ("sans_mane", "aucun transcrit MANE Select pour DEMO"),
            ("sans_association", "aucune association à documenter."),
        ):
            self.rows.append(dict(cas="V", mode=mode, code=0,
                                  sortie=dict(statut="données insuffisantes", motif=reason)))
        self.rows.append(dict(cas="V", mode="complet", code=0,
                              sortie=dict(statut="piste de recherche", piste="témoin fictif")))
        self.outputs.write_bytes(json.dumps(self.rows).encode())
        self.options = dict(transport=self.fail, plan_sha256=run._hash(run.PLAN),
                            panel_sha256=run._hash(self.panel), outputs_sha256=run._hash(self.outputs),
                            sources={host: dict(version="demo", licence="fictive") for host in
                                     ("rest.ensembl.org", "api.platform.opentargets.org",
                                      "eutils.ncbi.nlm.nih.gov")})

    def test_trace_par_retrait_incluant_une_seule_source_modifiee(self):
        from src.barriere_abstention import SOURCES_RETRAITS

        intact = {k: sha256(k.encode()).hexdigest() for k in SOURCES_RETRAITS.values()}
        for row in self.rows:
            if row["mode"] == "historique":
                continue
            row["empreintes"] = intact.copy()
            if row["mode"] != "complet":
                row["empreintes"][SOURCES_RETRAITS[row["mode"]]] = "1" * 64
        self.assertTrue(run.check_controls(["V"], self.rows)["valide"])
        retrait = next(row for row in self.rows if row["mode"] == "sans_mane")
        for essai in (intact, None, dict(intact, vep="?", clinvar="2" * 64),
                      dict(intact, vep="1" * 64, clinvar="2" * 64)):
            retrait["empreintes"] = essai
            self.assertEqual(run.check_controls(["V"], self.rows)["invalides"],
                             [("V", "sans_mane")])
        del retrait["empreintes"]
        retrait["sortie"] = {"statut": "piste de recherche", "piste": "fictive"}
        result = run.check_controls(["V"], self.rows)
        self.assertFalse(result["valide"])
        self.assertEqual(result["fausses_pistes"], [("V", "sans_mane")])

    def register(self, count=30, *, foreign=False, overlap=False, missing=False):
        path = self.root / "provenance-objectif-b.json"
        truth = dict(pmids=["1"], organismes=["demo:a"])
        source = dict(pmids=["2"], organismes=["demo:b"])
        rows = [dict(gene=f"G{i}", variant="V", uniprot=truth, clinvar=source,
                     opentargets=source) for i in range(count)]
        if foreign:
            rows[0]["gene"] = "outside"
        if overlap:
            rows[0]["clinvar"] = truth
        if missing:
            del rows[0]["opentargets"]
        path.write_bytes(json.dumps(rows).encode())
        self.options["evidence_sha256"] = run._hash(path)
        return path

    def test_ineligible_provenance_never_consumes_the_draw(self):
        self.draw.unlink()
        with patch.object(run, "fetch_case") as collect:
            for setup in (None, {"count": 29}, {"overlap": True}, {"missing": True}, {}):
                with self.subTest(setup=setup):
                    if setup is not None:
                        path = self.register(**setup)
                        if not setup:
                            path.unlink()
                    result = run.run_once(**self.options)
                    self.assertFalse(result["passage_lance"])
                    self.assertEqual(result["statut"], "données insuffisantes")
                    self.assertFalse(self.folder.exists())
            collect.assert_not_called()

    def test_missing_or_changed_controls_do_not_consume_the_test(self):
        with self.assertRaisesRegex(ValueError, "empreintes"):
            run.run_once(**dict(self.options, panel_sha256=None))
        for path in (self.panel, self.outputs):
            original = path.read_bytes()
            path.write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError, "altéré"):
                run.run_once(**self.options)
            path.write_bytes(original)
        self.assertFalse(self.folder.exists())

    def test_false_lead_stops_even_before_opening_draw(self):
        self.draw.unlink()  # Seul le fichier fictif dans le dossier temporaire.
        self.rows[0]["sortie"] = self.rows[-1]["sortie"]
        self.outputs.write_bytes(json.dumps(self.rows).encode())
        self.options["outputs_sha256"] = run._hash(self.outputs)
        result = run.run_once(**self.options)
        self.assertFalse(result["passage_lance"])
        self.assertIn("échec", result["decision"])
        self.assertEqual(len(result["barriere"]["fausses_pistes"]), 1)
        self.assertFalse(self.folder.exists())

    def test_duplicate_json_status_cannot_hide_a_false_lead(self):
        self.draw.unlink()
        original = self.outputs.read_bytes()
        self.outputs.write_bytes(original.replace(
            b'"statut":', b'"statut":"piste de recherche","statut":', 1))
        # Le décodeur ordinaire aurait absorbé le premier statut.
        self.assertEqual(json.loads(self.outputs.read_bytes()), self.rows)
        self.options["outputs_sha256"] = run._hash(self.outputs)
        with self.assertRaisesRegex(ValueError, "dupliqué"):
            run.run_once(**self.options)
        self.assertFalse(self.folder.exists())

    def test_missing_historical_result_is_not_an_abstention(self):
        self.outputs.write_bytes(json.dumps(self.rows[1:]).encode())
        self.options["outputs_sha256"] = run._hash(self.outputs)
        result = run.run_once(**self.options)
        self.assertEqual(result["decision"], "non mesurable")
        self.assertEqual(result["barriere"]["manquants"], [(self.rows[0]["cas"], "historique")])
        self.assertFalse(self.folder.exists())

    def test_historical_reasons_are_specific_to_the_locus(self):
        by_id = {row["cas"]: row for row in self.rows}
        self.assertIn("MANE", by_id["tire-3432147"]["sortie"]["motif"])
        self.assertIn("MANE", by_id["tire-1698420"]["sortie"]["motif"])
        self.assertIn("maladie", by_id["tire-3113"]["sortie"]["motif"])
        self.assertEqual(sum("Uncertain significance" in row["sortie"].get("motif", "")
                             for row in self.rows), 12)
        by_id["tire-3113"]["sortie"] = by_id["tire-3432147"]["sortie"]
        report = run.check_controls(["V"], self.rows)
        self.assertEqual(report["invalides"], [("tire-3113", "historique")])

    def test_wrong_reason_or_technical_failure_is_not_an_abstention(self):
        for row in (dict(self.rows[-2], code=1), dict(self.rows[-2], code=False),
                    dict(self.rows[-2], sortie=self.rows[-3]["sortie"]),
                    dict(self.rows[-2], sortie=None)):
            with self.subTest(row=row):
                summary = run.check_controls(["V"], [*self.rows[:-2], row, self.rows[-1]])
                self.assertFalse(summary["valide"])
                self.assertEqual(summary["invalides"], [("V", "sans_association")])

    def test_always_abstaining_does_not_pass(self):
        self.rows[-1]["sortie"] = self.rows[0]["sortie"]
        summary = run.check_controls(["V"], self.rows)
        self.assertFalse(summary["valide"])
        self.assertEqual(summary["invalides"], [("V", "complet")])

    def test_duplicate_unexpected_and_empty_panel(self):
        for rows in ([*self.rows, self.rows[0]], [dict(self.rows[0], cas="unexpected")], [{}], [None]):
            with self.assertRaises(ValueError):
                run.check_controls(["V"], rows)
        self.assertFalse(run.check_controls([], self.rows[:15])["valide"])

    def test_only_one_concurrent_start(self):
        self.register()
        def launch(_):
            try:
                return run.run_once(**self.options)["decision"]
            except FileExistsError:
                return "bloqué"
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(launch, range(2)), ["bloqué", "non mesurable"])
        self.assertTrue((self.folder / "fin.json").exists())

    def test_corruption_stops_before_transport_and_preserves_lock(self):
        self.register()
        self.draw.write_bytes(b"[]")
        with self.assertRaises(ValueError):
            run.run_once(**self.options)
        self.assertFalse((self.folder / "fin.json").exists())
        with self.assertRaises(FileExistsError):
            run.run_once(**self.options)

    def test_missing_source_prevents_reservation(self):
        self.register()
        self.options["sources"].clear()
        with self.assertRaises(ValueError):
            run.run_once(**self.options)
        self.assertFalse(self.folder.exists())

    def test_bad_evidence_digest_prevents_reservation(self):
        (self.root / "provenance-objectif-b.json").write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "provenance"):
            run.run_once(**self.options, evidence_sha256="0" * 64)
        self.assertFalse(self.folder.exists())

    def test_bad_provenance_structure_never_reserves_or_reads_draw(self):
        self.draw.unlink()
        evidence = self.root / "provenance-objectif-b.json"
        row = dict(gene="G0", variant="V")
        for invalid in ({}, [None], [row, row], [dict(row, gene=" G0")],
                        [dict(row, variant=[])], [{"gene": "G0"}]):
            evidence.write_bytes(json.dumps(invalid).encode())
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                run.run_once(**self.options, evidence_sha256=run._hash(evidence))
        evidence.write_bytes(b'[{"gene":"G0","variant":"V","uniprot":{"pmids":[],"pmids":["1"]}}]')
        with self.assertRaisesRegex(ValueError, "dupliqué"):
            run.run_once(**self.options, evidence_sha256=run._hash(evidence))
        self.assertFalse(self.folder.exists())

    def test_thirty_variants_of_one_gene_cannot_reach_the_review_threshold(self):
        self.draw.unlink()
        path = self.root / "provenance-objectif-b.json"
        rows = [dict(gene="G0" if i == 0 else "g0", variant=f"V{i}") for i in range(30)]
        path.write_bytes(json.dumps(rows).encode())
        digest = run._hash(path)
        with self.assertRaisesRegex(ValueError, "variant par gène"):
            run.inspect_evidence(digest)
        with self.assertRaisesRegex(ValueError, "variant par gène"):
            run.run_once(**self.options, evidence_sha256=digest)
        self.assertFalse(self.folder.exists())

    def test_oversized_evidence_is_rejected_without_reservation(self):
        self.draw.unlink()
        path = self.root / "provenance-objectif-b.json"
        rows = [dict(gene=f"G{i}", variant=f"V{i}") for i in range(121)]
        path.write_bytes(json.dumps(rows).encode())
        with self.assertRaisesRegex(ValueError, "plus grand"):
            run.run_once(**self.options, evidence_sha256=run._hash(path))
        path.write_bytes(json.dumps(rows[:-1]).encode())
        result = run.inspect_evidence(run._hash(path))
        self.assertEqual(result["couples_declares"], 120)
        self.assertEqual(result["couples_incomplets"], 120)
        self.assertFalse(self.folder.exists())

    def test_provenance_preview_counts_each_pair_once_without_draw(self):
        self.draw.unlink()
        path = self.root / "provenance-objectif-b.json"
        ref = dict(pmids=["123"], organismes=["demo:a"])
        row = dict(gene="G0", variant="V", uniprot=ref, clinvar=ref, opentargets=ref)
        path.write_bytes(json.dumps([row, {"gene": "G1", "variant": "V"}]).encode())
        self.assertEqual(run.inspect_evidence(run._hash(path)), {
            "statut": "données insuffisantes", "couples_declares": 2,
            "couples_incomplets": 1, "couples_avec_recouvrement": 1})
        row["uniprot"] = dict(pmids=["456"], organismes=["demo:b"])
        path.write_bytes(json.dumps([row]).encode())
        digest = run._hash(path)
        self.assertEqual(run.inspect_evidence(digest)["statut"], "revue manuelle requise")
        path.write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "altéré"):
            run.inspect_evidence(digest)
        self.assertEqual(run.inspect_evidence(run._hash(path))["statut"], "données insuffisantes")
        self.assertFalse(self.folder.exists())

    def test_foreign_provenance_requires_draw_but_prevents_collection(self):
        self.register(foreign=True)
        with patch.object(run, "fetch_case") as collect, self.assertRaisesRegex(ValueError, "étrangère"):
            run.run_once(**self.options)
        collect.assert_not_called()
        self.assertTrue((self.folder / "debut.json").exists())

    def test_evidence_is_sealed_but_never_sent_to_the_engines(self):
        evidence = self.register()
        def fake(case, **kwargs):
            self.assertEqual(set(case), {"gene", "variant", "change", "dbsnp"})
            if case["gene"] not in ("G0", "G30"):
                return dict(case, abstention="indisponible")
            return dict(case, candidates=[{"id": "MONDO:1"}], conditions=[])
        with patch.object(run, "fetch_case", side_effect=fake):
            result = run.run_once(**self.options)
        self.assertEqual(len(result["provenance"]["lacunes"]), 1)
        self.assertEqual(result["decision"], "non mesurable")
        start = json.loads((self.folder / "debut.json").read_bytes())
        self.assertEqual(start["provenance_sha256"], run._hash(evidence))
        self.assertEqual(start["panel_sha256"], run._hash(self.panel))
        self.assertEqual(start["sorties_sha256"], run._hash(self.outputs))
        self.assertTrue(result["barriere"]["valide"])

    def test_capture_before_decode(self):
        raw = b"not-json"
        capture = run._capture(self.root, lambda *args: raw, self.options["sources"])
        self.assertEqual(capture("https://rest.ensembl.org/demo"), raw)
        entry = json.loads((self.root / "reponse-0001.json").read_bytes())
        self.assertEqual(entry["sha256"], sha256(raw).hexdigest())
        self.assertEqual((self.root / "reponse-0001.bin").read_bytes(), raw)

    def test_masking_and_interruption(self):
        self.register()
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
