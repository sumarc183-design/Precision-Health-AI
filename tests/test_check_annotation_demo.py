import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src import check_annotation_demo


class AnnotationDemoTests(unittest.TestCase):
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
                        check_annotation_demo.main()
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
                            check_annotation_demo.main()
                        self.assertEqual(stdout.getvalue(), "")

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

        insufficient = {"statut": "données insuffisantes"}
        self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, None), insufficient)
        variant["variation_set"] = [{"canonical_spdi": "NC_000011.10:5227001:T:C"}]
        self.assertEqual(check_annotation_demo.compare_hbs_evidence(vep, clinvar), insufficient)
