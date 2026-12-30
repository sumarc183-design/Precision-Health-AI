import unittest
from unittest.mock import patch

from src.accord_vep import ARCHIVES, compare, replay
from src.check_annotation_demo import HBS


def response(multiple=False):
    row = dict(variant_allele="A", transcript_id=HBS.transcript, gene_id="GENE",
               consequence_terms=["missense_variant"],
               alphamissense=dict(am_class="likely_benign", am_pathogenicity=0.1))
    other = dict(variant_allele="A", transcript_id="OTHER", gene_id="GENE",
                 consequence_terms=["intron_variant"])
    rows = [row, other]
    if multiple:
        rows = [dict(row, variant_allele="C"), other, row]
    return [dict(assembly_name="GRCh38", seq_region_name="11", strand=1,
                 start=5227002, end=5227002, id="rs334",
                 allele_string="T/C/A" if multiple else "T/A",
                 transcript_consequences=rows)]


class AccordTests(unittest.TestCase):
    def test_select_by_allele_even_when_first_score_differs(self):
        left = response(True)
        left[0]["transcript_consequences"][0]["alphamissense"] = dict(
            am_class="likely_pathogenic", am_pathogenicity=0.99)
        result = compare(HBS, "rs334", left, response())
        self.assertEqual(result["statut"], "accord")
        self.assertEqual((result["communs"], result["scores_communs"]), (2, 1))

    def test_missing_unscored_transcript_is_visible(self):
        right = response()
        right[0]["transcript_consequences"].pop()
        result = compare(HBS, "rs334", response(True), right)
        self.assertEqual(result["statut"], "écart")
        self.assertEqual(result["identifiant_seul"], ["OTHER"])

    def test_change_in_gene_terms_or_score(self):
        for change in (dict(gene_id="OTHER"), dict(consequence_terms=["other"]),
                       dict(alphamissense=dict(am_class="likely_benign", am_pathogenicity=0.2))):
            right = response()
            right[0]["transcript_consequences"][0].update(change)
            result = compare(HBS, "rs334", response(True), right)
            self.assertEqual(result["divergences"], [HBS.transcript])
            self.assertEqual(result["statut"], "écart")

    def test_invalid_identity(self):
        for change in (dict(id="rs0"), dict(assembly_name="GRCh37"), dict(start=1),
                       dict(allele_string="T/C"), dict(strand=-1)):
            left = response(True)
            left[0].update(change)
            self.assertEqual(compare(HBS, "rs334", left, response())["statut"],
                             "données insuffisantes")

    def test_invalid_or_duplicate_target(self):
        for change in (dict(alphamissense={}), dict(variant_allele="C"),
                       dict(transcript_id="OTHER"), dict(consequence_terms=[])):
            left = response(True)
            left[0]["transcript_consequences"][-1].update(change)
            self.assertEqual(compare(HBS, "rs334", left, response())["statut"],
                             "données insuffisantes")

    def test_missing_and_corrupt_archives_are_distinct(self):
        with patch("src.accord_vep.load_verified_response", side_effect=FileNotFoundError):
            self.assertEqual(replay(*ARCHIVES[0])["statut"], "données insuffisantes")
        with patch("src.accord_vep.load_verified_response", side_effect=ValueError):
            with self.assertRaises(ValueError):
                replay(*ARCHIVES[0])
