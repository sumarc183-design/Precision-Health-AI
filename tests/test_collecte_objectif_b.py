"""Tests de la collecte des cas de l'objectif B.

Aucune requête n'est faite : les tests portent sur la lecture des réponses et sur
les règles qui décident d'une abstention. C'est là que se jouent les erreurs qui
fausseraient la mesure sans la faire échouer.
"""

from __future__ import annotations

import unittest
import json
from unittest.mock import patch
from src.collecte_objectif_b import fetch_case

from src.classement_moteurs_1_2 import InsufficientData
from src.collecte_objectif_b import (
    candidate_rows,
    clinvar_uid,
    ensembl_identifier,
    search_term,
    summarise,
)


class LookupTests(unittest.TestCase):
    def test_a_gene_is_accepted(self) -> None:
        payload = {"id": "ENSG00000005471", "object_type": "Gene"}
        self.assertEqual(ensembl_identifier(payload), "ENSG00000005471")

    def test_a_transcript_is_refused(self) -> None:
        """Interroger Open Targets avec un transcrit rendrait une liste vide."""
        payload = {"id": "ENST00000265316", "object_type": "Transcript"}
        with self.assertRaises(InsufficientData):
            ensembl_identifier(payload)

    def test_an_empty_answer_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            ensembl_identifier({})


class CandidateTests(unittest.TestCase):
    PAYLOAD = {
        "data": {
            "target": {
                "id": "ENSG1",
                "associatedDiseases": {
                    "count": 552,
                    "rows": [
                        {"score": 0.842, "disease": {"id": "MONDO_0011382", "name": "A"}},
                        {"score": 0.813, "disease": {"id": "EFO_0000095", "name": "B"}},
                    ],
                },
            }
        }
    }

    def test_the_order_is_not_resorted(self) -> None:
        rows = candidate_rows(self.PAYLOAD)
        self.assertEqual([row["id"] for row in rows], ["MONDO:0011382", "EFO:0000095"])

    def test_the_separator_is_unified(self) -> None:
        self.assertEqual(candidate_rows(self.PAYLOAD)[0]["id"], "MONDO:0011382")

    def test_an_unknown_gene_abstains(self) -> None:
        with self.assertRaises(InsufficientData):
            candidate_rows({"data": {"target": None}})

    def test_a_gene_without_association_abstains(self) -> None:
        payload = {"data": {"target": {"associatedDiseases": {"rows": []}}}}
        with self.assertRaises(InsufficientData):
            candidate_rows(payload)

    def test_a_row_without_identifier_is_dropped_not_guessed(self) -> None:
        payload = {
            "data": {
                "target": {
                    "associatedDiseases": {
                        "rows": [
                            {"score": 1.0, "disease": {"name": "sans identifiant"}},
                            {"score": 0.5, "disease": {"id": "MONDO_1", "name": "B"}},
                        ]
                    }
                }
            }
        }
        self.assertEqual([row["id"] for row in candidate_rows(payload)], ["MONDO:1"])


class ClinVarTests(unittest.TestCase):
    def test_exactly_one_record_is_required(self) -> None:
        payload = {"esearchresult": {"idlist": ["15333"]}}
        self.assertEqual(clinvar_uid(payload), "15333")

    def test_no_record_abstains(self) -> None:
        with self.assertRaises(InsufficientData):
            clinvar_uid({"esearchresult": {"idlist": []}})

    def test_several_records_abstain_rather_than_choose(self) -> None:
        payload = {"esearchresult": {"idlist": ["1", "2", "3"]}}
        with self.assertRaises(InsufficientData):
            clinvar_uid(payload)

    def test_the_search_term_uses_the_dbsnp_identifier(self) -> None:
        self.assertEqual(search_term("rs121918549"), "rs121918549[Variant ID]")

    def test_a_variant_without_dbsnp_identifier_abstains(self) -> None:
        """UniProt ecrit « - » : on s'abstient plutot que de chercher autrement."""
        with self.assertRaises(InsufficientData):
            search_term("-")

    def test_a_malformed_identifier_is_refused(self) -> None:
        for mauvais in ("rs", "rsABC", "121918549", ""):
            with self.subTest(identifiant=mauvais):
                with self.assertRaises(InsufficientData):
                    search_term(mauvais)


class SummaryTests(unittest.TestCase):
    def test_abstentions_are_counted_by_cause(self) -> None:
        reports = [
            {"gene": "A"},
            {"gene": "B", "abstention": "candidates : Open Targets ne connaît pas ce gène."},
            {"gene": "C", "abstention": "conditions : la recherche rend 3 enregistrements."},
            {"gene": "D", "abstention": "conditions : la recherche rend 0 enregistrements."},
        ]
        state = summarise(reports)
        self.assertEqual(state["cas"], 4)
        self.assertEqual(state["complets"], 1)
        self.assertEqual(state["abstentions"], 3)
        self.assertEqual(state["motifs"], {"candidates": 1, "conditions": 2})

    def test_a_full_collection_reports_no_cause(self) -> None:
        self.assertEqual(summarise([{"gene": "A"}])["motifs"], {})


class FetchTests(unittest.TestCase):
    case = dict(gene="DEMO", variant="V", change="p.Ala1Gly", dbsnp="rs123")

    def setUp(self):
        self.target = dict(id="ENSG1", associatedDiseases=dict(count=1, rows=[
            dict(disease=dict(id="MONDO_1", name="demo"), score=0)]))
        self.record = dict(uid="1", genes=[dict(symbol="DEMO")],
                           variation_set=[dict(variation_name="demo (p.Ala1Gly)",
                                               variation_xrefs=[dict(db_source="dbSNP", db_id="123")])],
                           germline_classification=dict(trait_set=[dict(trait_xrefs=[])]))
        self.version = dict(year="26", month="09")

    def collect(self):
        payloads = [dict(id="ENSG1", object_type="Gene"),
                    dict(data=dict(target=self.target, meta=dict(dataVersion=self.version))),
                    dict(esearchresult=dict(idlist=["1"])), dict(result={"1": self.record})]
        with patch("src.collecte_objectif_b.request_json", side_effect=list(map(json.dumps, payloads))):
            return fetch_case(self.case)

    def test_scientific_and_technical_failures_are_distinct(self):
        with patch("src.collecte_objectif_b.request_json", side_effect=TimeoutError()) as request:
            self.assertIn("abstention", fetch_case(dict(self.case, dbsnp="-")))
            request.assert_not_called()
            self.assertTrue(fetch_case(self.case)["echec_technique"])
        self.assertEqual(self.collect()["conditions"], [])
        self.record["germline_classification"]["trait_set"] = []
        self.assertIn("abstention", self.collect())

    def test_wrong_target_release_count_and_score(self):
        associations = self.target["associatedDiseases"]
        for obj, change in [(self.target, dict(id="ENSG2")), (self.version, dict(month=None)),
                            (associations, dict(count=2)), (associations["rows"][0], dict(score=False))]:
            with patch.dict(obj, change):
                self.assertTrue(self.collect()["echec_technique"])

    def test_mismatch_rejects_clinvar(self):
        for change in (dict(genes=[dict(symbol="OTHER")]),
                       dict(variation_set=[dict(self.record["variation_set"][0], variation_name="p.Ala1Glyfs")])):
            with patch.dict(self.record, change):
                self.assertIn("abstention", self.collect())

    def test_same_protein_change_does_not_replace_variant_identity(self):
        variant = self.record["variation_set"][0]
        for ids in ([], ["999"], ["123", "999"], ["123", None], ["0123"]):
            refs = [dict(db_source="dbSNP", db_id=v) for v in ids]
            refs.append(dict(db_source="other", db_id="123"))
            with self.subTest(ids=ids), patch.dict(variant, variation_xrefs=refs):
                result = self.collect()
                self.assertIn("dbSNP", result["abstention"])
                self.assertNotIn("conditions", result)
                self.assertNotIn("echec_technique", result)

    def test_repeated_equivalent_xrefs_are_unambiguous(self):
        variant = self.record["variation_set"][0]
        variant["variation_xrefs"].append(dict(db_source="dbSNP", db_id="rs123"))
        self.assertEqual(self.collect()["dbsnp_verifie"], "rs123")

    def test_wrong_summary_uid_is_a_technical_failure(self):
        self.record["uid"] = "2"
        result = self.collect()
        self.assertTrue(result["echec_technique"])
        self.assertNotIn("conditions", result)

    def test_invalid_identifiers_are_never_sent(self):
        for ids in ("1", ["x"], ["0"], [None]):
            with self.assertRaises(ValueError):
                clinvar_uid({"esearchresult": {"idlist": ids}})
        with patch("src.collecte_objectif_b.request_json") as request:
            for value in ("rs0", "rs001", "rs１２３"):
                self.assertIn("abstention", fetch_case(dict(self.case, dbsnp=value)))
            request.assert_not_called()


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
