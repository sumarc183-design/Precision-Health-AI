import unittest

from src.mesure_objectif_b import measure
from src.provenance_objectif_b import check_provenance


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.case = {"gene": "G", "variant": "V"}
        self.pairs = [(self.case, {})]
        self.entry = dict(
            self.case,
            uniprot={"pmids": ["PMID:123"], "organismes": ["DEMO:A"]},
            clinvar={"pmids": ["456"], "organismes": ["demo:b"]},
            opentargets={"pmids": ["789"], "organismes": ["demo:c"]},
        )

    def test_distinct_references_are_not_a_verdict(self):
        summary = check_provenance(self.pairs, [self.entry])
        self.assertEqual(summary, {"effectif": 1, "recouvrements": [], "lacunes": []})

    def test_shared_publication_and_contributor_are_both_reported(self):
        self.entry["clinvar"]["pmids"] = [" 123 "]
        self.entry["opentargets"]["organismes"] = ["demo:a"]
        details = check_provenance(self.pairs, [self.entry])["recouvrements"]
        self.assertEqual([row["source"] for row in details], ["clinvar", "opentargets"])
        self.assertEqual(details[0]["references"], ["pmids/123"])
        self.assertEqual(details[1]["references"], ["organismes/demo:a"])

    def test_different_registries_cannot_rule_out_a_shared_contributor(self):
        self.entry["clinvar"]["organismes"] = ["autre:b"]
        self.entry["opentargets"]["organismes"] = ["demo:c", "autre:d"]
        self.entry["opentargets"]["pmids"] = ["123"]
        result = check_provenance(self.pairs, [self.entry])
        self.assertEqual(result["lacunes"][0]["sources"], ["clinvar", "opentargets"])
        self.assertEqual(result["recouvrements"][0]["references"], ["pmids/123"])

    def test_partial_evidence_preserves_known_overlap(self):
        self.entry["clinvar"] = {"pmids": ["123", "inconnu"]}
        summary = check_provenance(self.pairs, [self.entry])
        self.assertEqual(summary["lacunes"][0]["sources"], ["clinvar"])
        self.assertEqual(len(summary["recouvrements"]), 1)

    def test_malformed_or_empty_metadata_blocks_provenance(self):
        for value in (None, {}, {"pmids": "123", "organismes": []},
                      {"pmids": ["123"], "organismes": ["nom libre"]}):
            with self.subTest(value=value):
                summary = check_provenance(self.pairs, [dict(self.entry, uniprot=value)])
                self.assertEqual(summary["lacunes"][0]["sources"], ["uniprot"])

    def test_duplicate_and_unknown_keys_stop_the_check(self):
        for rows in ([self.entry, self.entry], [dict(self.entry, variant="W")]):
            with self.assertRaises(ValueError):
                check_provenance(self.pairs, rows)

    def test_missing_provenance_does_not_remove_cases_or_change_ranks(self):
        cases = [dict(self.case, gene=gene, verite=["DEMO:1"]) for gene in ("G", "H")]
        reports = [dict(gene=c["gene"], variant="V", conditions=[],
                        candidates=[{"id": "DEMO:1"}]) for c in cases]
        result = measure(cases, reports[::-1], evidence=[self.entry])
        self.assertEqual(result["cas_mesurables"], 2)
        self.assertEqual(result["bras"]["C"]["mrr"], 1.)
        self.assertEqual(result["provenance"]["lacunes"][0]["gene"], "H")
