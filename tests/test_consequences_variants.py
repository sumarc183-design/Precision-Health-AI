import unittest

from src.consequences_variants import describe


def fixture(term, ref="A", alt="T"):
    end = 9 + len(ref.replace("-", ""))
    query = dict(chromosome="FICTIF", start=10, end=end, ref=ref, alt=alt, transcript="TX")
    row = dict(transcript_id="TX", variant_allele=alt, consequence_terms=[term])
    return dict(assembly_name="GRCh38", seq_region_name="FICTIF", start=10, end=end,
                allele_string=ref + "/" + alt, transcript_consequences=[row]), query


class ConsequencesTests(unittest.TestCase):
    def test_without_prediction(self):
        for args in (("stop_gained",), ("splice_donor_variant",), ("splice_acceptor_variant",),
                     ("frameshift_variant", "A", "-"), ("inframe_deletion", "ACG", "-"),
                     ("inframe_insertion", "-", "ATC")):
            record, query = fixture(*args)
            result = describe(record, **query)
            self.assertEqual(result["statut"], "annotation descriptive")
            self.assertEqual(result["termes"], [args[0]])
            self.assertNotIn("score", result)

    def test_no_selection_between_duplicates(self):
        record, query = fixture("stop_gained")
        record["transcript_consequences"] *= 2
        self.assertEqual(describe(record, **query)["statut"], "données insuffisantes")

    def test_identity_required(self):
        record, query = fixture("stop_gained")
        for field, value in (("alt", "G"), ("transcript", "TY"), ("chromosome", "X"),
                             ("start", 11), ("end", 12), ("ref", "N")):
            self.assertEqual(describe(record, **{**query, field: value})["statut"],
                             "données insuffisantes")

    def test_preserve_other_terms(self):
        record, query = fixture("other")
        self.assertEqual(describe(record, **query)["statut"], "données insuffisantes")
        record["transcript_consequences"][0]["consequence_terms"].append("stop_gained")
        self.assertEqual(describe(record, **query)["termes"], ["other", "stop_gained"])
