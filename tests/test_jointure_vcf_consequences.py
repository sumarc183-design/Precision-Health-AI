import unittest

from src.check_annotation_demo import SYNTHETIC_VCF_HEADER
from src.jointure_vcf_consequences import describe_synthetic_vcf


def vcf(ref, alt):
    return "\n".join(["##fileformat=VCFv4.2", "##reference=GRCh38", SYNTHETIC_VCF_HEADER,
                       f"FICTIF\t20\t.\t{ref}\t{alt}\t.\tPASS\t.\tGT\t0/1"])


def annotation(start, end, alleles, term):
    return dict(assembly_name="GRCh38", seq_region_name="FICTIF", start=start, end=end,
                allele_string=alleles, transcript_consequences=[
                    dict(variant_allele=alleles.split("/")[1], transcript_id="TX",
                         consequence_terms=[term])])


class VcfJoinTests(unittest.TestCase):
    def test_exact_coordinates(self):
        for ref, alt, record in [
            ("A", "T", annotation(20, 20, "A/T", "splice_acceptor_variant")),
            ("A", "ACGT", annotation(21, 20, "-/CGT", "inframe_insertion")),
            ("ACGT", "A", annotation(21, 23, "CGT/-", "inframe_deletion")),
            ("AA", "A", annotation(21, 21, "A/-", "frameshift_variant")),
        ]:
            with self.subTest(ref=ref, alt=alt):
                result = describe_synthetic_vcf(vcf(ref, alt), record, "TX")
                self.assertEqual(result["statut"], "annotation descriptive")
                shifted = dict(record, start=record["start"] + 1, end=record["end"] + 1)
                self.assertEqual(describe_synthetic_vcf(vcf(ref, alt), shifted, "TX")["statut"],
                                 "données insuffisantes")

    def test_refuse_unusable_input_even_with_matching_annotation(self):
        good = vcf("A", "ACGT")
        record = annotation(21, 20, "-/CGT", "inframe_insertion")
        for value in (None, good.replace("0/1", "./."), good.replace("0/1", "0/0"),
                      good.replace("PASS", "FAIL"), good.replace("GRCh38", "GRCh37"),
                      good.replace("SYNTHETIQUE", "AUTRE"), good + "\n" + good.splitlines()[-1],
                      good.replace("20", "0"), vcf("T", "ACGT"), vcf("A", "ACGT,T"),
                      vcf("AA", "AACGT"), vcf("A", "<INS>")):
            with self.subTest(value=value):
                self.assertEqual(describe_synthetic_vcf(value, record, "TX")["statut"],
                                 "données insuffisantes")

    def test_wrong_transcript_or_allele(self):
        record = annotation(21, 20, "-/CGT", "inframe_insertion")
        for transcript, alt in (("TX2", "ACGT"), ("TX", "ACGA")):
            result = describe_synthetic_vcf(vcf("A", alt), record, transcript)
            self.assertEqual(result["statut"], "données insuffisantes")
