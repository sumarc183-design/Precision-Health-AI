import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from src.development_demo import evaluate_synthetic_vcf, evaluate_variant


class DevelopmentDemoTests(unittest.TestCase):
    def test_command_line_prints_json_for_both_synthetic_cases(self):
        script = Path(__file__).resolve().parents[1] / "src" / "development_demo.py"
        for case, status in (
            ("appelé", "piste de recherche"),
            ("manquant", "données insuffisantes"),
        ):
            with self.subTest(case=case):
                result = subprocess.run(
                    [sys.executable, str(script), "--synthetic-vcf", case],
                    check=True,
                    capture_output=True,
                    encoding="utf-8",
                    env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                )
                self.assertEqual(json.loads(result.stdout)["statut"], status)

    def test_synthetic_vcf_with_called_genotype_uses_existing_rule(self):
        self.assertEqual(
            evaluate_synthetic_vcf(), evaluate_variant("VARIANT_FICTIF_001")
        )

    def test_synthetic_vcf_with_missing_genotype_abstains(self):
        self.assertEqual(
            evaluate_synthetic_vcf(missing_genotype=True),
            {"statut": "données insuffisantes"},
        )

    def test_known_synthetic_variant_returns_traceable_hypothesis(self):
        result = evaluate_variant("VARIANT_FICTIF_001")

        self.assertEqual(result["statut"], "piste de recherche")
        self.assertEqual(result["variant"], "VARIANT_FICTIF_001")
        self.assertTrue(result["source"])
        self.assertEqual(result["version"], "1")
        self.assertEqual(
            result["niveau_de_preuve"], "exemple synthétique sans preuve biologique"
        )

    def test_missing_or_unrecognized_variant_returns_insufficient_data(self):
        for variant in (None, "", "VARIANT_FICTIF_INCONNU"):
            with self.subTest(variant=variant):
                self.assertEqual(
                    evaluate_variant(variant), {"statut": "données insuffisantes"}
                )
