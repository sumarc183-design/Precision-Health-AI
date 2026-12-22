import unittest
from unittest.mock import Mock, patch

from src import recouvrement_pah as audit


class OverlapTests(unittest.TestCase):
    def setUp(self):
        location = {end: {"value": 408} for end in ("start", "end")}
        feature = dict(featureId="VAR_001035", type="Natural variant", location=location,
                       alternativeSequence=dict(originalSequence="R", alternativeSequences=["W"]),
                       evidences=[dict(source="PubMed", id="123")] * 2)
        self.uniprot = dict(primaryAccession="P00439", features=[
            dict(feature, featureId="VAR_001034", evidences=[dict(source="PubMed", id="444")]),
            feature])
        refs = [dict(db_source="UniProtKB", db_id="P00439#VAR_001035"),
                dict(db_source="dbSNP", db_id="5030858")]
        self.clinvar = {"result": {"577": dict(accession_version="VCV000000577.156",
                                               variation_set=[dict(variation_xrefs=refs)])}}
        self.links = dict(linksets=[dict(dbfrom="clinvar", ids=["577"], linksetdbs=[
            dict(dbto="pubmed", linkname="clinvar_pubmed", links=["444", "123"])])])
        self.targets = dict(data=dict(target=dict(approvedSymbol="PAH", id="ENSG00000171759",
                            associatedDiseases=dict(rows=[dict(disease=dict(id="MONDO_0009861"),
                            datasourceScores=[dict(id="uniprot_variants", score=1)])]))))

    def result(self):
        return audit.extract(self.uniprot, self.clinvar, self.links, self.targets)

    def test_exact_feature_and_distinct_pmids(self):
        result = self.result()
        self.assertEqual(result["pmids_uniprot"], 1)
        self.assertEqual(result["communs"], ["123"])
        self.assertEqual(result["statut"], "recouvrement détecté")
        self.assertEqual(result["lacunes"][0]["sources"], ["uniprot", "clinvar", "opentargets"])

    def test_disjoint_citations_do_not_prove_independence(self):
        self.links["linksets"][0]["linksetdbs"][0]["links"] = ["444"]
        result = self.result()
        self.assertFalse(result["independance_etablie"])
        self.assertEqual(result["statut"], "données insuffisantes")

    def test_wrong_variant_or_link_is_rejected(self):
        self.links["linksets"][0]["ids"] = ["578"]
        with self.assertRaisesRegex(ValueError, "ELink"):
            self.result()
        self.uniprot["features"][1]["alternativeSequence"]["alternativeSequences"] = ["Q"]
        with self.assertRaisesRegex(ValueError, "Substitution"):
            self.result()

    def test_hash_check_precedes_decode(self):
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            audit.verified(Mock(read_bytes=lambda: b"bad"), "0" * 64)

    def test_missing_data_abstains(self):
        with patch.object(audit, "verified", side_effect=FileNotFoundError), patch("builtins.print") as out:
            audit.main()
            self.assertIn("données insuffisantes", out.call_args.args[0])
