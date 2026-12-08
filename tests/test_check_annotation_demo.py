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
                        side_effect=(annotations, platform),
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
                        })
                    else:
                        with self.assertRaisesRegex(SystemExit, "gène unique"):
                            check_annotation_demo.main()
                        self.assertEqual(stdout.getvalue(), "")
