import unittest

from src.fusion_preuves import HBS, fuse


def example():
    return {
        "statut": "piste de recherche", "allele": HBS.spdi,
        "niveau_de_preuve": {
            "source": "ClinVar", "version": "VCV000015333.1",
            "classification": "Pathogenic/Likely pathogenic",
            "statut_de_revue": "fictif", "condition": "MONDO:0011382"},
        "prediction_alphamissense": {
            "source": "Ensembl VEP + AlphaMissense", "version_ensembl": "116",
            "am_class": "likely_benign", "am_pathogenicity": 0.1},
        "comparaison_des_sources": "discordance",
        "contexte_gene_maladie": {
            "source": "Open Targets", "score": 0.5,
            "version": {"year": "26", "month": "09", "iteration": None},
            "disease": {"id": HBS.disease_id},
            "datasourceScores": [{"id": "eva", "score": 0.2}]}}


def scenario():
    return {"statut": "mesurable", "modele": "fictif-v1", "allele": HBS.spdi,
            "gene": "HBB", "reaction": "R", "sens": "direct", "contraintes": ["X"],
            "profil": [{"activite_pct": p, "capacite": p} for p in (100, 0, 1, 5, 10, 25, 50)]}


class FusionTests(unittest.TestCase):
    def test_disagreement_survives_simulation(self):
        result = fuse("HBB", example(), scenario())
        self.assertEqual(result["statut"], "dossier documenté")
        self.assertEqual(result["m1"]["statut"], "discordance")
        self.assertEqual(result["m2"]["recouvrements_possibles"], ["eva"])
        self.assertEqual(result["independance"], "non démontrée")
        self.assertEqual(len(result["m3"]["profil"]), 7)

    def test_unmatched_or_incomplete_simulation(self):
        for sim in (None, dict(scenario(), allele=None), dict(scenario(), gene="PAH"),
                    dict(scenario(), profil=[]), dict(scenario(), modele="")):
            result = fuse("HBB", example(), sim)
            self.assertEqual(result["statut"], "données insuffisantes")
            self.assertEqual(result["motif"], "m3")
            self.assertEqual(result["m1"]["statut"], "discordance")

    def test_crossed_cases_and_upstream_abstention(self):
        for report in (example(), None, {"statut": "données insuffisantes"}):
            result = fuse("PAH", report)
            self.assertEqual(result["statut"], "données insuffisantes")
            self.assertNotIn("m1", result)

    def test_wrong_version_score_or_comparison(self):
        for key, field, value in (("niveau_de_preuve", "version", "VCV000000577.1"),
                                  ("prediction_alphamissense", "am_pathogenicity", True),
                                  ("prediction_alphamissense", "am_class", "likely_pathogenic")):
            report = example()
            report[key][field] = value
            self.assertEqual(fuse("HBB", report, scenario())["motif"], "m1")

    def test_duplicate_contributions_or_wrong_disease(self):
        for key, value in (("disease", {"id": "other"}), ("datasourceScores",
                           [{"id": "eva", "score": 0.2}] * 2)):
            report = example()
            report["contexte_gene_maladie"][key] = value
            self.assertEqual(fuse("HBB", report, scenario())["motif"], "m2")
