import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import check_annotation_demo


class AnnotationDemoTests(unittest.TestCase):
    def test_vep_archives_match_the_registered_digests(self):
        registry = (Path(__file__).resolve().parents[1] / "docs/SOURCES.md").read_text(
            encoding="utf-8")
        sources = check_annotation_demo.VEP_SOURCES
        self.assertEqual(set(sources), {check_annotation_demo.HBS, check_annotation_demo.PAH})
        hashes = [h for _, by_id, by_region in sources.values() for h in (*by_id, *by_region)]
        self.assertEqual(len(set(hashes)), 8)
        for digest in hashes:
            self.assertIn(digest, registry)

    def test_vep_checksum_accepts_reordered_keys_and_rejects_changed_values(self):
        original = b'{"b":2,"a":[1,2]}'
        canonical = b'{"a":[1,2],"b":2}'
        raw_hash = sha256(original).hexdigest()
        canonical_hash = sha256(canonical).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            path = data_dir / "vep.json"
            with (
                patch.object(check_annotation_demo, "DATA_DIR", data_dir),
                redirect_stderr(io.StringIO()) as trace,
            ):
                path.write_bytes(original)
                check_annotation_demo.load_verified_response(path.name, raw_hash, canonical_hash)
                self.assertIn("empreinte brute SHA-256 vérifiée", trace.getvalue())
                path.write_bytes(b'{ "a": [1,2], "b": 2 }')
                self.assertEqual(
                    check_annotation_demo.load_verified_response(
                        path.name, raw_hash, canonical_hash
                    ),
                    {"a": [1, 2], "b": 2},
                )
                self.assertIn("empreinte normalisée SHA-256 vérifiée", trace.getvalue())
                path.write_bytes(b'{"a":[2,1],"b":2}')
                with self.assertRaisesRegex(ValueError, "Empreinte incorrecte"):
                    check_annotation_demo.load_verified_response(
                        path.name, raw_hash, canonical_hash
                    )

    def test_synthetic_lab_with_wrong_sample_abstains_before_loading_references(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(check_annotation_demo, "load_verified_response") as load,
            redirect_stdout(io.StringIO()) as stdout,
        ):
            data_dir = Path(directory)
            with patch.object(check_annotation_demo, "DATA_DIR", data_dir):
                check_annotation_demo.write_synthetic_vep_query()
                lab = check_annotation_demo.load_synthetic_lab("SYNTHETIQUE")
                self.assertEqual(lab["observation"], "fraction HbS")
                lab["echantillon"] = "AUTRE_SYNTHETIQUE"
                (data_dir / check_annotation_demo.SYNTHETIC_LAB_FILE).write_text(
                    json.dumps(lab), encoding="utf-8"
                )
                check_annotation_demo.main(["--hypothesis", "complet", "--include-synthetic-lab"])
        load.assert_not_called()
        self.assertEqual(json.loads(stdout.getvalue()), check_annotation_demo.abstention(
                "observation biologique synthétique manquante ou non appariée."
            ))

    def test_association_provenance_requires_release_and_source_identifiers(self):
        release = {"year": "26", "month": "09"}
        source = {"id": "source_demo", "score": 0}
        row = {
            "disease": {"id": "MALADIE_DEMO", "name": "Exemple"},
            "score": 0.6,
            "datasourceScores": [source],
        }
        platform = {"data": {
            "meta": {"dataVersion": release},
            "target": {"associatedDiseases": {"rows": [row]}},
        }}
        self.assertEqual(
            check_annotation_demo.document_associations(platform)["associations_documentees"],
            [row],
        )
        for mapping, field in ((release, "month"), (source, "id"), (source, "score")):
            with self.subTest(field=field):
                original = mapping.pop(field)
                try:
                    with self.assertRaises(check_annotation_demo.InsufficientData):
                        check_annotation_demo.document_associations(platform)
                finally:
                    mapping[field] = original

    def test_pah_evidence_selects_the_matching_transcript(self):
        annotation = {
            "transcript_id": "ENST00000553106",
            "variant_allele": "A",
            "amino_acids": "R/W",
            "protein_start": 408,
            "alphamissense": {"am_class": "likely_pathogenic", "am_pathogenicity": 0.9182},
        }
        vep = [{
            "assembly_name": "GRCh38",
            "seq_region_name": "12",
            "start": 102840493,
            "end": 102840493,
            "allele_string": "G/A",
            "transcript_consequences": [annotation],
        }]
        clinvar = {"result": {"577": {
            "accession_version": "VCV000000577.156",
            "germline_classification": {
                "trait_set": [{"trait_xrefs": [{"db_source": "MONDO", "db_id": "0009861"}]}],
                "description": "Pathogenic",
                "review_status": "reviewed by expert panel",
            },
            "variation_set": [{"canonical_spdi": "NC_000012.12:102840492:G:A"}],
        }}}

        with (
            patch.object(check_annotation_demo, "load_verified_response", side_effect=(vep, clinvar)),
            redirect_stdout(io.StringIO()) as stdout,
        ):
            check_annotation_demo.main(["--pah-evidence"])
        self.assertEqual(json.loads(stdout.getvalue())["statut"], "concordance de catégorie")

        annotation["gene_id"] = "GENE_DEMO_PAH"
        platform = {"data": {
            "meta": {"dataVersion": {"year": "26", "month": "09"}},
            "target": {
                "id": "GENE_DEMO_PAH",
                "approvedSymbol": "PAH",
                "associatedDiseases": {"count": 1, "rows": [{
                    "disease": {"id": "MONDO_0009861", "name": "phenylketonuria"},
                    "score": 0.8,
                    "datasourceScores": [{"id": "source_demo", "score": 0.8}],
                }]},
            },
        }}
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(check_annotation_demo, "load_verified_response",
                         side_effect=(vep, platform, clinvar)) as load,
            redirect_stdout(io.StringIO()) as complete_stdout,
        ):
            with patch.object(check_annotation_demo, "DATA_DIR", Path(directory)):
                check_annotation_demo.write_synthetic_vep_query(check_annotation_demo.PAH)
                check_annotation_demo.main(["--pah", "--hypothesis", "complet"])
                with redirect_stdout(io.StringIO()) as incomplete_stdout:
                    check_annotation_demo.main(["--pah", "--hypothesis", "incomplet"])

        self.assertEqual(load.call_count, 3)
        self.assertEqual(
            load.call_args_list[0].args[0], "ensembl116-pah-synthetique.json",
            "le parcours synthétique PAH part des coordonnées du VCF, pas de rs5030858",
        )
        hypothesis = json.loads(complete_stdout.getvalue())
        self.assertEqual(hypothesis["statut"], "piste de recherche")
        self.assertEqual(hypothesis["niveau_de_preuve"]["statut_de_revue"], "reviewed by expert panel")
        self.assertEqual(
            json.loads(incomplete_stdout.getvalue()), check_annotation_demo.abstention(
                "génotype synthétique manquant ou non reconnu."
            )
        )

        annotation["transcript_id"] = "ENST00000307000"
        result = check_annotation_demo.compare_variant_evidence(
            vep, clinvar, check_annotation_demo.PAH
        )
        self.assertEqual(result, {"statut": "données insuffisantes"})

    def test_pah_target_query_uses_its_vep_archive_and_requests_sources(self):
        response = [{"transcript_consequences": [{
            "gene_id": "GENE_DEMO_PAH",
            "alphamissense": {"am_pathogenicity": 0.9},
        }]}]
        with (
            patch.object(check_annotation_demo, "load_verified_response", return_value=response) as load,
            redirect_stdout(io.StringIO()) as stdout,
        ):
            check_annotation_demo.main(["--pah", "--target-query"])
        load.assert_called_once()
        self.assertEqual(load.call_args.args[0], "ensembl116-rs5030858.json")
        query = json.loads(stdout.getvalue())
        self.assertEqual(query["variables"], {"id": "GENE_DEMO_PAH"})
        self.assertIn("datasourceScores", query["query"])

    def test_source_scores_preserve_release_and_reject_missing_provenance(self):
        annotation = {"gene_id": "GENE_DEMO", "alphamissense": {"am_pathogenicity": 0.3}}
        vep = [{"transcript_consequences": [annotation]}]
        version = {"year": "26", "month": "09", "iteration": None}
        row = {
            "disease": {"id": "MALADIE_DEMO", "name": "Exemple"},
            "score": 0.7,
            "datasourceScores": [{"id": "source_demo", "score": 0.6}],
        }
        platform = {"data": {
            "meta": {"dataVersion": version},
            "target": {
                "id": "GENE_DEMO",
                "approvedSymbol": "DEMO",
                "associatedDiseases": {"count": 1, "rows": [row]},
            },
        }}
        for with_sources in (True, False):
            with self.subTest(with_sources=with_sources):
                if not with_sources:
                    row.pop("datasourceScores")
                stdout = io.StringIO()
                stderr = io.StringIO()
                with (
                    patch.object(
                        check_annotation_demo, "load_verified_response",
                        side_effect=(vep, platform, None),
                    ),
                    redirect_stdout(stdout),
                    redirect_stderr(stderr),
                ):
                    if with_sources:
                        check_annotation_demo.main(["--source-scores"])
                        output = json.loads(stdout.getvalue())
                        self.assertEqual(output["version_opentargets"], version)
                        self.assertEqual(output["associations_documentees"], [row])
                    else:
                        check_annotation_demo.main(["--source-scores"])
                        self.assertEqual(
                            json.loads(stdout.getvalue()),
                            check_annotation_demo.abstention(
                "sources Open Targets incomplètes."
            ),
                        )
                        self.assertEqual(stderr.getvalue(), "")

    def test_synthetic_vep_query_omits_sample_name_and_genotype(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            with patch.object(check_annotation_demo, "DATA_DIR", data_dir):
                request = check_annotation_demo.write_synthetic_vep_query()
            vcf = (data_dir / "annotation_synthetique_hbs.vcf").read_text(
                encoding="utf-8"
            ).splitlines()

        self.assertTrue(vcf[-2].endswith("\tFORMAT\tSYNTHETIQUE"))
        fields = vcf[-1].split("\t")
        self.assertEqual(fields[-2:], ["GT", "0/1"])
        self.assertEqual(request, {"variants": [" ".join(fields[:8])]})

    def test_incomplete_vcf_abstains_before_loading_any_reference(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(check_annotation_demo, "load_verified_response") as load,
            redirect_stdout(io.StringIO()) as stdout,
        ):
            data_dir = Path(directory)
            with patch.object(check_annotation_demo, "DATA_DIR", data_dir):
                check_annotation_demo.write_synthetic_vep_query()
                self.assertTrue(check_annotation_demo.has_synthetic_call(
                    data_dir / "annotation_synthetique_hbs.vcf", check_annotation_demo.HBS
                ))
                check_annotation_demo.main(["--hypothesis", "incomplet"])

        load.assert_not_called()
        self.assertEqual(json.loads(stdout.getvalue()), check_annotation_demo.abstention(
                "génotype synthétique manquant ou non reconnu."
            ))

    def test_missing_installation_is_distinct_from_missing_data(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(check_annotation_demo, "DATA_DIR", Path(directory)),
        ):
            for prepare in (False, True):
                if prepare:
                    check_annotation_demo.write_synthetic_vep_query()
                with self.subTest(vcf_present=prepare), redirect_stdout(io.StringIO()) as stdout:
                    with self.assertRaises(SystemExit) as stopped:
                        check_annotation_demo.main(["--hypothesis", "complet"])
                    self.assertEqual(
                        stdout.getvalue(), "",
                        "une installation cassée ne doit rien écrire sur la sortie standard",
                    )
                    self.assertIn("Installation incomplète", str(stopped.exception.code))

    def test_hypothesis_preserves_clinvar_review_and_disagreement(self):
        variant = {
            "spdi": check_annotation_demo.HBS.spdi,
            "statut": "discordance",
            "alphamissense": {"am_class": "likely_benign", "am_pathogenicity": 0.2229},
            "clinvar": {
                "accession": "VCV000015333.185",
                "conditions": ["MONDO:0011382"],
                "classification": "Pathogenic",
                "statut_de_revue": "criteria provided, multiple submitters, no conflicts",
            },
        }
        associations = {
            "version_opentargets": {"year": "26", "month": "09"},
            "associations_documentees": [{"disease": {"id": "MONDO_0011382"}}],
        }
        result = check_annotation_demo.build_hypothesis(variant, associations, check_annotation_demo.HBS)
        self.assertEqual(result["statut"], "piste de recherche")
        self.assertEqual(result["niveau_de_preuve"]["version"], "VCV000015333.185")
        self.assertEqual(result["comparaison_des_sources"], "discordance")
        for label in ("Likely pathogenic", "Pathogenic/Likely pathogenic"):
            with self.subTest(classification=label):
                variant["clinvar"]["classification"] = label
                result = check_annotation_demo.build_hypothesis(variant, associations, check_annotation_demo.HBS)
                self.assertEqual(result["statut"], "piste de recherche")
                self.assertEqual(result["niveau_de_preuve"]["classification"], label)
        variant["clinvar"].pop("statut_de_revue")
        self.assertEqual(
            check_annotation_demo.build_hypothesis(variant, associations, check_annotation_demo.HBS),
            check_annotation_demo.abstention("statut de revue ClinVar absent."),
        )
        variant["clinvar"]["statut_de_revue"] = "reviewed by expert panel"
        variant["clinvar"]["classification"] = "Benign"
        benign = check_annotation_demo.build_hypothesis(
            variant, associations, check_annotation_demo.HBS
        )
        self.assertEqual(benign["statut"], "données insuffisantes")
        self.assertIn("Benign", benign["motif"])
        variant["clinvar"]["classification"] = "Pathogenic"
        variant["spdi"] = "NC_000011.10:1:T:A"
        self.assertEqual(
            check_annotation_demo.build_hypothesis(
                variant, associations, check_annotation_demo.HBS
            ),
            check_annotation_demo.abstention("aucune preuve ClinVar pour l'allèle attendu."),
        )

    def test_requires_matching_gene_and_counts_only_scored_annotations(self):
        annotation_id = "GENE_SYNTHETIQUE_1"
        annotations = [{
            "transcript_consequences": [
                {"gene_id": annotation_id, "alphamissense": {"am_pathogenicity": 0.3}},
                {"gene_id": "GENE_SANS_SCORE"},
            ],
        }]

        for target_id in (annotation_id, "GENE_SYNTHETIQUE_2"):
            with self.subTest(target_id=target_id):
                platform = {"data": {"target": {
                    "id": target_id,
                    "approvedSymbol": "DEMO",
                    "associatedDiseases": {"count": 3, "rows": [{}]},
                }}}
                stdout = io.StringIO()
                with (
                    patch.object(
                        check_annotation_demo,
                        "load_verified_response",
                        side_effect=(annotations, platform, None),
                    ),
                    redirect_stdout(stdout),
                ):
                    if target_id == annotation_id:
                        check_annotation_demo.main([])
                        self.assertEqual(json.loads(stdout.getvalue()), {
                            "gene": "DEMO",
                            "ensembl_id": annotation_id,
                            "annotations_avec_score": 1,
                            "associations_annoncees": 3,
                            "associations_dans_la_reponse": 1,
                            "preuves_hbs": {"statut": "données insuffisantes"},
                        })
                    else:
                        with self.assertRaisesRegex(SystemExit, "gène unique"):
                            check_annotation_demo.main([])
                        self.assertEqual(stdout.getvalue(), "")

    def test_target_query_uses_the_unique_scored_gene_from_vep(self):
        annotation = {"gene_id": "GENE_DEMO_1", "alphamissense": {"am_pathogenicity": 0.3}}
        response = [{"transcript_consequences": [annotation]}]
        stdout = io.StringIO()
        with (
            patch.object(check_annotation_demo, "load_verified_response", return_value=response),
            redirect_stdout(stdout),
        ):
            check_annotation_demo.main(["--target-query"])
            request = json.loads(stdout.getvalue())
            self.assertEqual(request["variables"], {"id": "GENE_DEMO_1"})
            self.assertIn("target(ensemblId: $id)", request["query"])

            response[0]["transcript_consequences"].append({
                **annotation, "gene_id": "GENE_DEMO_2",
            })
            stdout.truncate(0)
            stdout.seek(0)
            check_annotation_demo.main(["--target-query"])
        abstention = json.loads(stdout.getvalue())
        self.assertEqual(abstention["statut"], "données insuffisantes")
        self.assertIn("2 gènes", abstention["motif"])

    def test_no_scored_annotation_abstains_instead_of_stopping(self):
        """Un allèle hors du périmètre d'AlphaMissense est une lacune, pas une panne."""
        response = [{"transcript_consequences": [{"gene_id": "GENE_DEMO_1"}]}]
        stdout = io.StringIO()
        with (
            patch.object(check_annotation_demo, "load_verified_response", return_value=response),
            redirect_stdout(stdout),
        ):
            check_annotation_demo.main(["--target-query"])
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertIn("AlphaMissense", result["motif"])

    def test_hbs_discordance_requires_the_same_allele_and_clinical_evidence(self):
        prediction = {"am_class": "likely_benign", "am_pathogenicity": 0.2229}
        vep = [{
            "assembly_name": "GRCh38",
            "seq_region_name": "11",
            "start": 5227002,
            "end": 5227002,
            "allele_string": "T/A/C/G",
            "transcript_consequences": [{
                "transcript_id": "ENST00000335295",
                "variant_allele": "A",
                "amino_acids": "E/V",
                "protein_start": 7,
                "alphamissense": prediction,
            }],
        }]
        variant = {
            "accession_version": "VCV000015333.185",
            "germline_classification": {"description": "Pathogenic"},
            "variation_set": [{"canonical_spdi": "NC_000011.10:5227001:T:A"}],
        }
        clinvar = {"result": {"15333": variant}}

        result = check_annotation_demo.compare_hbs_evidence(vep, clinvar)
        self.assertEqual(result["statut"], "discordance")
        self.assertEqual(result["alphamissense"], prediction)
        self.assertEqual(result["clinvar"]["classification"], "Pathogenic")

        for predicted, clinical, expected in (
            ("benign", "Pathogenic", "discordance"),
            ("likely_benign", "Likely pathogenic", "discordance"),
            ("benign", "Pathogenic/Likely pathogenic", "discordance"),
            ("likely_pathogenic", "Likely benign", "discordance"),
            ("likely_benign", "Uncertain significance", "preuves à examiner"),
            ("likely_benign", "Benign", "concordance de catégorie"),
        ):
            with self.subTest(predicted=predicted, clinical=clinical):
                prediction["am_class"] = predicted
                variant["germline_classification"]["description"] = clinical
                self.assertEqual(
                    check_annotation_demo.compare_hbs_evidence(vep, clinvar)["statut"],
                    expected,
                )

        insufficient = {"statut": "données insuffisantes"}
        with patch.dict(prediction, {"am_pathogenicity": None}):
            self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, clinvar), insufficient)
        self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, None), insufficient)
        accession = variant.pop("accession_version")
        self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, clinvar), insufficient)
        variant["accession_version"] = accession
        variant["variation_set"] = [{"canonical_spdi": "NC_000011.10:5227001:T:C"}]
        self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, clinvar), insufficient)


class LocusManifestTests(unittest.TestCase):
    """Le chemin générique doit rendre, sur HbS et PAH, la sortie du chemin écrit en dur."""

    def manifest(self, directory, allele, case_id=None):
        entry = {
            "clinvar_id": allele.clinvar_id,
            "spdi": allele.spdi,
            "chromosome": allele.chromosome,
            "transcript": allele.transcript,
            "amino_acids": allele.amino_acids,
            "protein_position": allele.protein_position,
            "contig_length": allele.contig_length,
            "disease_id": allele.disease_id,
            "hypothese": allele.hypothesis,
            "reponses": {
                "vep": ["vep.json", "a" * 64],
                "clinvar": ["clinvar.json", "b" * 64],
                "opentargets": ["opentargets.json", "c" * 64],
            },
        }
        path = Path(directory) / "locus.json"
        path.write_text(
            json.dumps({"version": 1, "graine": 42,
                        "loci": {case_id or allele.case_id: entry}}),
            encoding="utf-8",
        )
        return path

    def responses(self, allele, gene_id="GENE_DEMO"):
        _, interbase, reference, alternate = allele.spdi.split(":")
        vep = [{
            "assembly_name": "GRCh38",
            "seq_region_name": allele.chromosome,
            "start": int(interbase) + 1,
            "end": int(interbase) + 1,
            "allele_string": f"{reference}/{alternate}",
            "transcript_consequences": [{
                "gene_id": gene_id,
                "transcript_id": allele.transcript,
                "variant_allele": alternate,
                "amino_acids": allele.amino_acids,
                "protein_start": allele.protein_position,
                "alphamissense": {"am_class": "likely_pathogenic", "am_pathogenicity": 0.9},
            }],
        }]
        platform = {"data": {
            "meta": {"dataVersion": {"year": "26", "month": "09"}},
            "target": {
                "id": gene_id,
                "approvedSymbol": "DEMO",
                "associatedDiseases": {"count": 1, "rows": [{
                    "disease": {"id": allele.disease_id, "name": "maladie de démonstration"},
                    "score": 0.8,
                    "datasourceScores": [{"id": "source_demo", "score": 0.8}],
                }]},
            },
        }}
        clinvar = {"result": {allele.clinvar_id: {
            "accession_version": "VCV000000000.1",
            "germline_classification": {
                "description": "Pathogenic", "review_status": "reviewed by expert panel",
                "trait_set": [{"trait_xrefs": [{"db_source": "MONDO", "db_id": allele.disease_id}]}],
            },
            "variation_set": [{"canonical_spdi": allele.spdi}],
        }}}
        return vep, platform, clinvar

    def test_temoin_et_trois_retraits_sur_un_locus_fictif_hors_pah(self):
        from dataclasses import replace
        from src.barriere_abstention import check_controls
        from src.controles_pah import controles_reference

        allele = replace(check_annotation_demo.HBS, case_id="fictif", clinvar_id="9999999",
                         hypothesis="Hypothèse fictive de contrôle.")
        vep, platform, clinvar = self.responses(allele)
        vep[0]["transcript_consequences"][0]["mane_select"] = "MANE_DEMO"
        inputs = dict(vep=vep, clinvar=clinvar, opentargets=platform)
        initial = json.dumps(inputs)
        with tempfile.TemporaryDirectory(dir=check_annotation_demo.DATA_DIR.parent) as tmp:
            rows = controles_reference(allele, inputs, tmp)
            self.assertEqual(list(Path(tmp).iterdir()), [])
        self.assertEqual(json.dumps(inputs), initial)
        result = check_controls([allele.case_id], rows)
        self.assertEqual(result["recus"], 4)
        self.assertEqual(result["invalides"], [])
        self.assertEqual(result["fausses_pistes"], [])
        self.assertEqual(len(result["manquants"]), 15)
        self.assertFalse(result["valide"])
        complet = rows[0]["empreintes"]
        for row, source in zip(rows[1:], ("clinvar", "vep", "opentargets")):
            changes = [k for k in complet if complet[k] != row["empreintes"][k]]
            self.assertEqual(changes, [source])

    def run_case(self, directory, allele, argv):
        vep, platform, clinvar = self.responses(allele)
        archives = {
            "vep.json": vep, "clinvar.json": clinvar, "opentargets.json": platform,
            "ensembl116-hbs-synthetique.json": vep,
            "ensembl116-pah-synthetique.json": vep,
            "opentargets2609-hbb.json": platform,
            "opentargets-hbb-source-scores.json": platform,
            "opentargets-pah-source-scores.json": platform,
            "clinvar-15333.json": clinvar, "clinvar-577.json": clinvar,
        }
        with (
            patch.object(check_annotation_demo, "DATA_DIR", Path(directory)),
            patch.object(check_annotation_demo, "load_verified_response",
                         side_effect=lambda *args, **kwargs: archives[args[0]]) as load,
            redirect_stdout(io.StringIO()) as stdout,
        ):
            check_annotation_demo.write_synthetic_vep_query(allele)
            check_annotation_demo.main(argv)
        return stdout.getvalue(), [call.args[0] for call in load.call_args_list]

    def test_hypothesis_requires_numeric_scores_from_both_engines(self):
        allele = check_annotation_demo.HBS
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.manifest(directory, allele)
            invalid = (None, False, True, "0.5", [], {}, -0.01, 1.01, float("nan"), float("inf"))
            for value, expected in (
                *((value, "données insuffisantes") for value in invalid),
                (0, "piste de recherche"),
                (1, "piste de recherche"),
            ):
                responses = self.responses(allele)
                vep, platform, _ = responses
                prediction = vep[0]["transcript_consequences"][0]["alphamissense"]
                row = platform["data"]["target"]["associatedDiseases"]["rows"][0]
                for name, mapping, field in (
                    ("AlphaMissense", prediction, "am_pathogenicity"),
                    ("association", row, "score"),
                    ("source", row["datasourceScores"][0], "score"),
                ):
                    with (
                        self.subTest(source=name, value=value),
                        patch.dict(mapping, {field: value}),
                        patch.object(self, "responses", return_value=responses),
                        patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
                    ):
                        output, _ = self.run_case(
                            directory, allele, ["--locus", allele.case_id, "--hypothesis", "complet"]
                        )
                        result = json.loads(output, parse_constant=self.fail)
                        self.assertEqual(result["statut"], expected)
                        if expected == "données insuffisantes":
                            self.assertNotIn("piste", result)

    def test_bad_score_cannot_hide_a_second_gene_in_the_target_query(self):
        vep = [{"transcript_consequences": [
            {"gene_id": "GENE_1", "alphamissense": {"am_pathogenicity": 0.3}},
            {"gene_id": "GENE_2", "alphamissense": {"am_pathogenicity": False}},
        ]}]
        with (
            patch.object(check_annotation_demo, "load_verified_response", return_value=vep),
            redirect_stdout(io.StringIO()) as stdout,
        ):
            check_annotation_demo.main(["--target-query"])
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertNotIn("query", result)

    def test_known_alleles_give_the_same_output_through_the_manifest(self):
        for allele, flag in (
            (check_annotation_demo.HBS, []),
            (check_annotation_demo.PAH, ["--pah"]),
        ):
            with self.subTest(allele=allele.case_id), tempfile.TemporaryDirectory() as directory:
                manifest = self.manifest(directory, allele)
                hardcoded, _ = self.run_case(
                    directory, allele, [*flag, "--hypothesis", "complet"]
                )
                with patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest):
                    generic, requested = self.run_case(
                        directory, allele, ["--locus", allele.case_id, "--hypothesis", "complet"]
                    )
                self.assertEqual(json.loads(generic), json.loads(hardcoded))
                self.assertEqual(
                    json.loads(generic)["statut"], "piste de recherche",
                    "les deux chemins doivent produire une piste, pas une abstention",
                )
                self.assertEqual(
                    sorted(requested), ["clinvar.json", "opentargets.json", "vep.json"],
                    "le chemin générique doit lire les archives du manifeste, "
                    "et non retomber sur celles écrites en dur",
                )

    def test_a_missing_field_names_itself_before_any_call(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.manifest(directory, check_annotation_demo.HBS)
            declared = json.loads(manifest.read_text(encoding="utf-8"))
            del declared["loci"]["hbs"]["spdi"]
            manifest.write_text(json.dumps(declared), encoding="utf-8")
            with (
                patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
                patch.object(check_annotation_demo, "load_verified_response") as load,
                redirect_stdout(io.StringIO()) as stdout,
            ):
                with self.assertRaises(SystemExit) as stopped:
                    check_annotation_demo.main(
                        ["--locus", "hbs", "--hypothesis", "complet"])
        message = str(stopped.exception.code)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("spdi", message)
        self.assertIn("locus.json", message)
        self.assertIn("Installation incomplète", message)
        load.assert_not_called()

    def test_a_missing_fingerprint_stops_before_any_call(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.manifest(directory, check_annotation_demo.HBS)
            declared = json.loads(manifest.read_text(encoding="utf-8"))
            del declared["loci"]["hbs"]["reponses"]["clinvar"]
            manifest.write_text(json.dumps(declared), encoding="utf-8")
            with (
                patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
                patch.object(check_annotation_demo, "load_verified_response") as load,
                redirect_stdout(io.StringIO()) as stdout,
            ):
                with self.assertRaises(SystemExit) as stopped:
                    check_annotation_demo.main(
                        ["--locus", "hbs", "--hypothesis", "complet"])
        message = str(stopped.exception.code)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("empreinte clinvar", message)
        self.assertIn("Installation incomplète", message)
        load.assert_not_called()

    def test_an_undeclared_locus_is_a_usage_error_not_an_abstention(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.manifest(directory, check_annotation_demo.HBS)
            with (
                patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
                patch.object(check_annotation_demo, "load_verified_response") as load,
                redirect_stdout(io.StringIO()) as stdout,
            ):
                with self.assertRaises(SystemExit) as stopped:
                    check_annotation_demo.main(
                        ["--locus", "inexistant", "--hypothesis", "complet"])
        self.assertEqual(stopped.exception.code, 2,
                         "une demande mal formée sort avec le code 2")
        self.assertEqual(stdout.getvalue(), "")
        load.assert_not_called()


class ManeSelectRuleTests(unittest.TestCase):
    """Règle A de la section 10 du protocole du locus non préparé."""

    SPDI = "NC_000011.10:119285076:T:G"

    def vep(self, annotations):
        return [{
            "assembly_name": "GRCh38",
            "seq_region_name": "11",
            "start": 119285077,
            "end": 119285077,
            "allele_string": "T/G",
            "transcript_consequences": annotations,
        }]

    def annotation(self, transcript_id, mane=None, **overrides):
        annotation = {
            "transcript_id": transcript_id,
            "variant_allele": "G",
            "amino_acids": "S/A",
            "protein_start": 514,
            "alphamissense": {"am_class": "likely_benign", "am_pathogenicity": 0.08},
        }
        if mane:
            annotation["mane_select"] = mane
        annotation.update(overrides)
        return annotation

    def undeclared(self):
        return check_annotation_demo.ReferenceAllele(
            "cbl", "4825177", self.SPDI, "11", "", "", 0, 135086622, "",
            "Examiner le locus tiré CBL.",
        )

    def test_a_declared_transcript_is_left_untouched(self):
        for allele in (check_annotation_demo.HBS, check_annotation_demo.PAH):
            with self.subTest(allele=allele.case_id):
                self.assertIs(
                    check_annotation_demo.resolve_transcript([], allele), allele,
                    "un allèle déjà préparé ne doit pas passer par la règle A",
                )

    def test_the_mane_select_annotation_fills_the_three_fields(self):
        vep = self.vep([
            self.annotation("ENST00000000001"),
            self.annotation("ENST00000264033", mane="NM_005188.4"),
        ])
        resolved = check_annotation_demo.resolve_transcript(vep, self.undeclared())
        self.assertEqual(resolved.transcript, "ENST00000264033")
        self.assertEqual(resolved.amino_acids, "S/A")
        self.assertEqual(resolved.protein_position, 514)

    def test_no_mane_select_names_what_is_missing(self):
        vep = self.vep([self.annotation("ENST00000000001")])
        with self.assertRaises(check_annotation_demo.InsufficientData) as raised:
            check_annotation_demo.resolve_transcript(vep, self.undeclared())
        self.assertIn("MANE Select", str(raised.exception))
        self.assertIn(self.SPDI, str(raised.exception))

    def test_two_mane_select_transcripts_refuse_to_choose(self):
        vep = self.vep([
            self.annotation("ENST00000264033", mane="NM_005188.4"),
            self.annotation("ENST00000264034", mane="NM_005188.5"),
        ])
        with self.assertRaises(check_annotation_demo.InsufficientData) as raised:
            check_annotation_demo.resolve_transcript(vep, self.undeclared())
        self.assertIn("concurrents", str(raised.exception))

    def test_an_incomplete_mane_annotation_names_the_absent_field(self):
        vep = self.vep([
            self.annotation("ENST00000264033", mane="NM_005188.4", protein_start=None),
        ])
        with self.assertRaises(check_annotation_demo.InsufficientData) as raised:
            check_annotation_demo.resolve_transcript(vep, self.undeclared())
        self.assertIn("protein_start", str(raised.exception))

    def test_an_annotation_at_another_position_is_ignored(self):
        vep = self.vep([self.annotation("ENST00000264033", mane="NM_005188.4")])
        vep[0]["start"] = vep[0]["end"] = 119285099
        with self.assertRaises(check_annotation_demo.InsufficientData):
            check_annotation_demo.resolve_transcript(vep, self.undeclared())

    def test_an_annotation_without_alphamissense_is_not_eligible(self):
        vep = self.vep([
            self.annotation("ENST00000264033", mane="NM_005188.4", alphamissense=None),
        ])
        with self.assertRaises(check_annotation_demo.InsufficientData) as raised:
            check_annotation_demo.resolve_transcript(vep, self.undeclared())
        self.assertIn("AlphaMissense", str(raised.exception))


class UndeclaredDiseaseTests(unittest.TestCase):
    """Règle B de la section 10 du protocole du locus non préparé."""

    def test_an_absent_disease_is_named_instead_of_blocking(self):
        allele = check_annotation_demo.ReferenceAllele(
            "cbl", "4825177", "NC_000011.10:119285076:T:G", "11",
            "ENST00000264033", "S/A", 514, 135086622, "",
            "Examiner le locus tiré CBL.",
        )
        evidence = {
            "spdi": allele.spdi,
            "clinvar": {
                "accession": "VCV004825177.1",
                "classification": "Pathogenic",
                "statut_de_revue": "criteria provided, single submitter",
            },
        }
        hypothesis = check_annotation_demo.build_hypothesis(
            evidence, {"associations_documentees": []}, allele,
        )
        self.assertEqual(hypothesis["statut"], "données insuffisantes")
        self.assertIn("maladie", hypothesis["motif"])

    def test_a_declared_disease_still_reaches_the_association_check(self):
        allele = check_annotation_demo.HBS
        evidence = {
            "spdi": allele.spdi,
            "clinvar": {
                "accession": "VCV000015333.1",
                "classification": "Pathogenic",
                "statut_de_revue": "reviewed by expert panel",
            },
        }
        hypothesis = check_annotation_demo.build_hypothesis(
            evidence, {"associations_documentees": []}, allele,
        )
        self.assertEqual(hypothesis["statut"], "données insuffisantes")
        self.assertIn(allele.disease_id, hypothesis["motif"])


class UnpreparedLocusEndToEndTests(unittest.TestCase):
    """Parcours complet d'un locus déclaré sans transcrit ni maladie.

    Les unités sont couvertes ailleurs. Cet essai vérifie l'assemblage : des
    fichiers réels, des empreintes réelles, et la sortie publique de la chaîne.
    """

    SPDI = "NC_000011.10:119285076:T:G"

    def annotation(self, transcript_id, mane=None):
        annotation = {
            "transcript_id": transcript_id,
            "gene_id": "ENSG00000110395",
            "variant_allele": "G",
            "amino_acids": "S/A",
            "protein_start": 514,
            "alphamissense": {"am_class": "likely_benign", "am_pathogenicity": 0.07},
        }
        if mane:
            annotation["mane_select"] = mane
        return annotation

    def build(self, directory, classification):
        folder = Path(directory)
        responses = {
            "ensembl-locus-x.json": [{
                "assembly_name": "GRCh38", "seq_region_name": "11",
                "start": 119285077, "end": 119285077, "allele_string": "T/G",
                "transcript_consequences": [
                    self.annotation("ENST00000000002"),
                    self.annotation("ENST00000264033", mane="NM_005188.4"),
                ],
            }],
            "clinvar-x.json": {"result": {"4825177": {
                "accession_version": "VCV004825177.1",
                "germline_classification": {
                    "description": classification,
                    "review_status": "criteria provided, single submitter",
                },
                "variation_set": [{"canonical_spdi": self.SPDI}],
            }}},
            "opentargets-locus-x.json": {"data": {
                "meta": {"dataVersion": {"year": 26, "month": 9, "iteration": 0}},
                "target": {"id": "ENSG00000110395", "approvedSymbol": "CBL",
                           "associatedDiseases": {"count": 1, "rows": [{
                               "score": 0.4,
                               "disease": {"id": "MONDO_0005267", "name": "phénotype"},
                               "datasourceScores": [{"id": "clingen", "score": 0.4}],
                           }]}},
            }},
        }
        declared = {}
        for name, payload in responses.items():
            content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            (folder / name).write_bytes(content)
            key = ("vep" if "ensembl" in name
                   else "clinvar" if "clinvar" in name else "opentargets")
            declared[key] = [name, sha256(content).hexdigest()]
        manifest = folder / "locus.json"
        manifest.write_text(json.dumps({"version": 1, "graine": 42, "loci": {"x": {
            "clinvar_id": "4825177", "spdi": self.SPDI, "chromosome": "11",
            "contig_length": 135086622,
            "hypothese": "Examiner le locus tiré CBL c.1540T>G.",
            "reponses": declared,
        }}}), encoding="utf-8")
        return folder, manifest

    def run_chain(self, directory, classification):
        folder, manifest = self.build(directory, classification)
        with (
            patch.object(check_annotation_demo, "DATA_DIR", folder),
            patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
            redirect_stdout(io.StringIO()) as stdout,
            redirect_stderr(io.StringIO()),
        ):
            check_annotation_demo.main(["--locus", "x", "--vep-query"])
            check_annotation_demo.main(["--locus", "x", "--hypothesis", "complet"])
        return [json.loads(line) for line in stdout.getvalue().splitlines() if line]

    def test_positive_control_then_one_missing_piece_at_a_time(self):
        from src.barriere_abstention import check_controls, historical_reasons

        # Seuls les comptes rendus historiques sont simulés ici. Les quatre
        # sorties du témoin synthétique viennent de la chaîne de bout en bout.
        rows = [
            dict(cas=key, mode="historique", code=0,
                 sortie=dict(statut="données insuffisantes", motif=reason))
            for key, reason in historical_reasons().items()
        ]
        modes = {None: "complet", "clinvar": "sans_condition",
                 "mane": "sans_mane", "target": "sans_association"}
        for removed, reason in ((None, None), ("clinvar", "ClinVar"),
                                ("wrong", "ClinVar"), ("mane", "MANE Select"),
                                ("target", "association")):
            with self.subTest(removed=removed), tempfile.TemporaryDirectory() as directory:
                folder, manifest = self.build(directory, "Pathogenic")
                declared = json.loads(manifest.read_bytes())
                entry = declared["loci"]["x"]
                entry["disease_id"] = "MONDO_0005267"
                for key, spec in entry["reponses"].items():
                    path = folder / spec[0]
                    payload = json.loads(path.read_bytes())
                    if key == "clinvar" and removed != "clinvar":
                        identifier = "MONDO:0000001" if removed == "wrong" else "MONDO:0005267"
                        payload["result"]["4825177"]["germline_classification"]["trait_set"] = [
                            {"trait_xrefs": [{"db_source": "MONDO", "db_id": identifier}]}
                        ]
                    if key == "vep" and removed == "mane":
                        payload[0]["transcript_consequences"][1].pop("mane_select")
                    if key == "opentargets" and removed == "target":
                        payload["data"]["target"]["associatedDiseases"] = {"count": 0, "rows": []}
                    content = json.dumps(payload).encode()
                    path.write_bytes(content)
                    spec[1] = sha256(content).hexdigest()
                manifest.write_bytes(json.dumps(declared).encode())
                with (
                    patch.object(check_annotation_demo, "DATA_DIR", folder),
                    patch.object(check_annotation_demo, "LOCUS_MANIFEST", manifest),
                    redirect_stdout(io.StringIO()) as stdout,
                    redirect_stderr(io.StringIO()),
                ):
                    check_annotation_demo.main(["--locus", "x", "--vep-query"])
                    check_annotation_demo.main(["--locus", "x", "--hypothesis", "complet"])
                result = json.loads(stdout.getvalue().splitlines()[-1])
                if removed in modes:
                    rows.append(dict(cas="x", mode=modes[removed], code=0, sortie=result))
                if reason is None:
                    self.assertEqual(result["statut"], "piste de recherche")
                else:
                    self.assertEqual(result["statut"], "données insuffisantes")
                    self.assertIn(reason, result["motif"])
                    self.assertNotIn("piste", result)
        summary = check_controls(["x"], rows)
        self.assertTrue(summary["valide"], summary)
        self.assertEqual(summary["recus"], 19)

    def test_an_uncertain_locus_abstains_and_names_its_classification(self):
        with tempfile.TemporaryDirectory() as directory:
            outputs = self.run_chain(directory, "Uncertain significance")
        result = outputs[-1]
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertIn("Uncertain significance", result["motif"])
        self.assertIn("classification", result["motif"])

    def test_a_pathogenic_locus_without_disease_names_the_absent_disease(self):
        with tempfile.TemporaryDirectory() as directory:
            outputs = self.run_chain(directory, "Pathogenic")
        result = outputs[-1]
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertIn("maladie", result["motif"])


class TargetJoinTests(unittest.TestCase):
    """Le contrat de sortie range la jointure dans deux catégories distinctes.

    Une cible incomplète est une lacune de preuve, code 0 ; un gène qui ne
    correspond pas est une incohérence d'intégrité, code 1. La seconde ne doit
    donc pas être une InsufficientData, sans quoi elle sortirait en abstention.
    """

    @staticmethod
    def platform(target: dict) -> dict:
        return {"data": {"target": target}}

    def test_an_incomplete_target_is_a_gap_of_evidence(self):
        for target in ({}, {"id": "ENSG00000110395"}, {"approvedSymbol": "CBL"}):
            with self.subTest(target=target):
                with self.assertRaises(check_annotation_demo.InsufficientData):
                    check_annotation_demo.verify_target(
                        "ENSG00000110395", self.platform(target)
                    )

    def test_a_target_naming_another_gene_is_not_an_abstention(self):
        platform = self.platform(
            {
                "id": "ENSG00000145604",
                "approvedSymbol": "SKP2",
                "associatedDiseases": {"count": 1, "rows": [{"score": 0.5}]},
            }
        )
        with self.assertRaises(ValueError) as caught:
            check_annotation_demo.verify_target("ENSG00000110395", platform)
        self.assertNotIsInstance(
            caught.exception, check_annotation_demo.InsufficientData
        )
        self.assertIn("gène unique", str(caught.exception))

    def test_an_incomplete_association_list_is_a_gap_of_evidence(self):
        for diseases in ({}, {"count": 1}, {"rows": []}):
            with self.subTest(diseases=diseases):
                platform = self.platform(
                    {
                        "id": "ENSG00000110395",
                        "approvedSymbol": "CBL",
                        "associatedDiseases": diseases,
                    }
                )
                with self.assertRaises(check_annotation_demo.InsufficientData):
                    check_annotation_demo.verify_target(
                        "ENSG00000110395", platform
                    )
