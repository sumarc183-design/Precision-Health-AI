import unittest
from importlib.util import find_spec

if find_spec("scipy"):
    from src.mesure_classement_metabolique import measure_development
    from src.precontrole_moteur_1_3 import ACTIVITIES


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class MetabolicRankingTests(unittest.TestCase):
    def setUp(self):
        self.profiles = {"DEMO:1": {"capacite/R/direct": 1}, "DEMO:2": {"capacite/R/direct": -1}}
        self.cases, self.reports = [], []
        for i, truth in enumerate(("DEMO:2", "DEMO:1", "DEMO:3", "DEMO:1", "DEMO:2")):
            key = dict(gene=f"G{i}", variant=f"V{i}")
            self.cases.append(dict(key, verite=[truth]))
            sim = dict(key, statut="mesurable", reaction="R", sens="direct", contraintes=["X"],
                       profil=[dict(activite_pct=p, capacite=p if i != 3 else 100)
                               for p in (100, *ACTIVITIES)])
            if i != 4:
                self.reports.append(dict(key, candidates=[{"id": k} for k in self.profiles],
                                         conditions=[], simulation=sim))

    def test_selective_abstention_and_harm_remain_visible(self):
        result = measure_development(self.cases, self.reports[::-1], self.profiles)
        self.assertEqual(result["comparables"], 3)
        self.assertEqual(result["couverture"], 3 / 5)
        self.assertEqual(result["sans_comparateur_c"], 1)
        self.assertEqual(result["mrr_c_sur_abstentions_d"], 1)
        self.assertEqual(result["mrr_apparies"]["C"], .5)
        self.assertEqual(result["D-C"]["difference"], 0)
        self.assertLess(result["D-C"]["borne_basse"], 0)
        self.assertEqual([result[k] for k in ("ameliorations", "degradations", "egalites")], [1, 1, 1])

    def test_mismatch_and_absent_profiles_never_copy_c(self):
        self.reports[0]["simulation"]["variant"] = "autre"
        self.reports[1]["simulation"]["gene"] = "autre"
        result = measure_development(self.cases, self.reports, self.profiles)
        self.assertEqual(result["comparables"], 1)
        self.assertIsNone(result["D-C"])
        result = measure_development(self.cases, self.reports, {})
        self.assertEqual(result["comparables"], 0)
        self.assertIsNone(result["mrr_apparies"]["D"])
        self.assertEqual(sum(result["abstentions_d_sur_c"].values()), 4)

    def test_duplicate_gene_is_not_a_second_observation(self):
        repeated = self.cases + self.cases[:1]
        result = measure_development(repeated, self.reports, self.profiles)
        self.assertEqual(result["statut"], "données insuffisantes")

    def test_secondary_measure_is_distinct_and_no_gain_verdict(self):
        self.reports[0]["conditions"] = ["DEMO:2"]
        result = measure_development(self.cases, self.reports, self.profiles)
        self.assertLess(result["D-C"]["difference"], 0)
        self.assertEqual(result["D-B"]["difference"], 0)
        self.assertEqual(result["statut"], "descriptif")

    def comparer(self):
        return measure_development(self.cases, self.reports, self.profiles,
                                   fixed_axis="capacite/R/direct")

    def test_gain_sur_c_sans_gain_sur_regle_fixe(self):
        self.cases[1]["verite"] = ["DEMO:2"]
        result = self.comparer()
        self.assertGreater(result["D-C"]["difference"], 0)
        fixed = result["comparaison_fixe"]
        self.assertEqual(fixed["comparables"], 3)
        self.assertEqual(fixed["ordres_differents"], 0)
        self.assertEqual(fixed["D-fixe"]["difference"], 0)
        self.assertEqual(fixed["fixe_seule"], 1)
        self.assertEqual(fixed["fixe_face_a_c_sur_abstentions_d"]["degradations"], 1)

    def test_abstention_peut_masquer_une_amelioration(self):
        self.cases[3]["verite"] = ["DEMO:2"]
        fixed = self.comparer()["comparaison_fixe"]
        self.assertEqual(fixed["fixe_face_a_c_sur_abstentions_d"]["ameliorations"], 1)
        self.profiles.clear()
        fixed = self.comparer()["comparaison_fixe"]
        self.assertEqual(fixed["abstentions_communes"], 4)
        self.assertIsNone(fixed["D-fixe"])

    def test_pas_de_choix_de_reference_apres_simulation(self):
        result = measure_development(self.cases, self.reports, self.profiles)
        self.assertIsNone(result["comparaison_fixe"])
        for axis in ("", "capacite/R/inverse", "capacite/X/direct", 3):
            with self.subTest(axis=axis):
                result = measure_development(self.cases, self.reports, self.profiles,
                                             fixed_axis=axis)
                self.assertEqual(result["statut"], "données insuffisantes")
