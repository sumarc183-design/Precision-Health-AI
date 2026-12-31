import unittest

from src import classement_moteurs_1_2 as cl


def germline(*traits):
    return {"germline_classification": {"trait_set": list(traits)}}


def platform(*diseases):
    return {
        "data": {
            "target": {
                "associatedDiseases": {
                    "rows": [{"disease": {"id": d, "name": d}} for d in diseases]
                }
            }
        }
    }


class IdentifierTests(unittest.TestCase):
    def test_both_separators_give_the_same_identifier(self):
        self.assertEqual(
            cl.normalise_identifier("MONDO_0012866"), cl.normalise_identifier("MONDO:0012866")
        )
        self.assertEqual(cl.normalise_identifier("mondo_0012866"), "MONDO:0012866")

    def test_an_unusable_identifier_is_a_gap_of_evidence(self):
        for value in ("", "   ", "0012866", "MONDO:", ":1", "x::", "MONDO: 1", "X:Y:1", None, 42):
            with self.subTest(value=value):
                with self.assertRaises(cl.InsufficientData):
                    cl.normalise_identifier(value)


class ClinVarConditionTests(unittest.TestCase):
    def test_bad_trait_containers_do_not_count_as_valid_conditions(self):
        for traits in ("wrong", [None], [{"trait_xrefs": {}}], [{"trait_xrefs": [False]}]):
            with self.subTest(traits=traits), self.assertRaises(cl.InsufficientData):
                cl.clinvar_conditions({"germline_classification": {"trait_set": traits}})

    def test_invalid_shared_reference_is_not_a_valid_absence_of_match(self):
        for value in (None, "MONDO:", "MONDO: 1", "EFO:1", "EFO_1", True):
            record = germline({"trait_xrefs": [{"db_source": "MONDO", "db_id": value}]})
            with self.subTest(value=value), self.assertRaises(cl.InsufficientData):
                cl.clinvar_conditions(record)

    def test_a_prefixed_db_id_is_not_prefixed_twice(self):
        record = germline({"trait_xrefs": [{"db_source": "MONDO", "db_id": "MONDO:0020989"}]})
        self.assertEqual(cl.clinvar_conditions(record), ["MONDO:0020989"])

    def test_a_bare_db_id_receives_its_prefix(self):
        record = germline({"trait_xrefs": [{"db_source": "MONDO", "db_id": "0020989"}]})
        self.assertEqual(cl.clinvar_conditions(record), ["MONDO:0020989"])

    def test_ontologies_open_targets_does_not_use_are_ignored(self):
        record = germline({"trait_xrefs": [
            {"db_source": "MedGen", "db_id": "C0019025"},
            {"db_source": "OMIM", "db_id": "141749"},
            {"db_source": "MONDO", "db_id": "MONDO:0020989"},
        ]})
        self.assertEqual(cl.clinvar_conditions(record), ["MONDO:0020989"])

    def test_a_condition_is_not_repeated(self):
        record = germline(
            {"trait_xrefs": [{"db_source": "MONDO", "db_id": "MONDO:0020989"}]},
            {"trait_xrefs": [{"db_source": "MONDO", "db_id": "mondo_0020989"}]},
        )
        self.assertEqual(cl.clinvar_conditions(record), ["MONDO:0020989"])

    def test_no_germline_classification_is_a_gap_of_evidence(self):
        with self.assertRaises(cl.InsufficientData):
            cl.clinvar_conditions({})
        with self.assertRaises(cl.InsufficientData):
            cl.clinvar_conditions({"germline_classification": {}})

    def test_a_variant_without_shared_ontology_has_no_condition(self):
        record = germline({"trait_xrefs": [{"db_source": "MedGen", "db_id": "C0019025"}]})
        self.assertEqual(cl.clinvar_conditions(record), [])


class CandidateTests(unittest.TestCase):
    def test_the_open_targets_order_is_kept_untouched(self):
        rows = platform("MONDO_0000003", "MONDO_0000001", "MONDO_0000002")
        self.assertEqual(
            cl.candidate_diseases(rows),
            ["MONDO:0000003", "MONDO:0000001", "MONDO:0000002"],
        )

    def test_the_list_is_cut_at_the_limit(self):
        rows = platform(*[f"MONDO_{i:07d}" for i in range(30)])
        self.assertEqual(len(cl.candidate_diseases(rows)), cl.CANDIDATES)
        self.assertEqual(len(cl.candidate_diseases(rows, limit=5)), 5)

    def test_no_association_is_a_gap_of_evidence(self):
        with self.assertRaises(cl.InsufficientData):
            cl.candidate_diseases(platform())
        with self.assertRaises(cl.InsufficientData):
            cl.candidate_diseases({})


class ArmTests(unittest.TestCase):
    def setUp(self):
        self.candidates = [f"MONDO:{i:07d}" for i in range(1, 9)]
        self.truth = "MONDO:0000006"

    def test_the_floor_is_reproducible_and_is_not_the_open_targets_order(self):
        once = cl.rank_floor(self.candidates)
        twice = cl.rank_floor(self.candidates)
        self.assertEqual(once, twice)
        self.assertEqual(sorted(once), sorted(self.candidates))
        self.assertNotEqual(once, self.candidates)

    def test_engine_2_returns_the_open_targets_order(self):
        self.assertEqual(cl.rank_engine_2(self.candidates), self.candidates)

    def test_engine_1_puts_clinvar_first_and_does_not_borrow_open_targets(self):
        ranking = cl.rank_engine_1(self.candidates, [self.truth])
        self.assertEqual(ranking[0], self.truth)
        # Le reste suit le plancher, pas Open Targets : sans quoi le moteur 2
        # entrerait dans le bras censé mesurer le moteur 1 seul.
        rest = [c for c in cl.rank_floor(self.candidates) if c != self.truth]
        self.assertEqual(ranking[1:], rest)

    def test_the_combination_keeps_the_open_targets_order_inside_each_group(self):
        conditions = ["MONDO:0000006", "MONDO:0000003"]
        ranking = cl.rank_combined(self.candidates, conditions)
        self.assertEqual(ranking[:2], ["MONDO:0000003", "MONDO:0000006"])
        self.assertEqual(ranking[2:], [c for c in self.candidates if c not in conditions])

    def test_a_condition_outside_the_candidates_changes_nothing(self):
        ranking = cl.rank_combined(self.candidates, ["MONDO:9999999"])
        self.assertEqual(ranking, self.candidates)

    def test_every_arm_ranks_exactly_the_same_candidates(self):
        conditions = [self.truth]
        arms = (
            cl.rank_floor(self.candidates),
            cl.rank_engine_1(self.candidates, conditions),
            cl.rank_engine_2(self.candidates),
            cl.rank_combined(self.candidates, conditions),
        )
        for ranking in arms:
            with self.subTest(ranking=ranking[0]):
                self.assertEqual(sorted(ranking), sorted(self.candidates))


class InertTests(unittest.TestCase):
    def setUp(self):
        self.candidates = ["MONDO:0000001", "MONDO:0000002", "MONDO:0000003"]

    def test_no_matching_condition_leaves_the_combination_inert(self):
        self.assertTrue(cl.combination_is_inert(self.candidates, []))
        self.assertTrue(cl.combination_is_inert(self.candidates, ["MONDO:9999999"]))

    def test_a_condition_already_first_leaves_the_combination_inert(self):
        self.assertTrue(cl.combination_is_inert(self.candidates, ["MONDO:0000001"]))

    def test_a_condition_further_down_makes_the_combination_act(self):
        self.assertFalse(cl.combination_is_inert(self.candidates, ["MONDO:0000003"]))


class MeasureTests(unittest.TestCase):
    def test_the_reciprocal_rank_follows_the_position(self):
        ranking = ["MONDO:0000001", "MONDO:0000002", "MONDO:0000003"]
        self.assertEqual(cl.reciprocal_rank(ranking, "MONDO:0000001"), 1.0)
        self.assertEqual(cl.reciprocal_rank(ranking, "MONDO_0000002"), 0.5)
        self.assertAlmostEqual(cl.reciprocal_rank(ranking, "MONDO:0000003"), 1 / 3)

    def test_an_absent_truth_scores_zero_and_caps_the_measure(self):
        self.assertEqual(cl.reciprocal_rank(["MONDO:0000001"], "MONDO:0000009"), 0.0)

    def test_the_mean_needs_one_truth_per_case(self):
        with self.assertRaises(ValueError):
            cl.mean_reciprocal_rank([["MONDO:0000001"]], ["MONDO:0000001", "MONDO:0000002"])
        with self.assertRaises(cl.InsufficientData):
            cl.mean_reciprocal_rank([], [])

    def test_the_mean_is_the_average_of_the_reciprocal_ranks(self):
        rankings = [["A:1", "B:2"], ["C:3", "D:4"]]
        self.assertEqual(cl.mean_reciprocal_rank(rankings, ["A:1", "D:4"]), 0.75)


if __name__ == "__main__":
    unittest.main()


class IntervalTests(unittest.TestCase):
    """Les intervalles et la comparaison appariée de la section 5."""

    def test_an_interval_brackets_the_mean(self) -> None:
        from src.classement_moteurs_1_2 import bootstrap_interval

        values = [0.1, 0.5, 1.0, 0.25, 0.2, 0.0, 1.0, 0.33]
        low, high = bootstrap_interval(values, draws=2000)
        mean = sum(values) / len(values)
        self.assertLessEqual(low, mean)
        self.assertGreaterEqual(high, mean)

    def test_a_single_case_gives_no_interval(self) -> None:
        from src.classement_moteurs_1_2 import InsufficientData, bootstrap_interval

        with self.assertRaises(InsufficientData):
            bootstrap_interval([1.0])

    def test_the_interval_is_reproducible(self) -> None:
        from src.classement_moteurs_1_2 import bootstrap_interval

        values = [0.1, 0.5, 1.0, 0.25]
        self.assertEqual(
            bootstrap_interval(values, draws=500), bootstrap_interval(values, draws=500)
        )

    def test_two_identical_arms_show_no_difference(self) -> None:
        from src.classement_moteurs_1_2 import paired_difference

        values = [0.1, 0.5, 1.0, 0.25, 0.2]
        result = paired_difference(values, values, draws=500)
        self.assertEqual(result["difference"], 0.0)
        self.assertEqual((result["borne_basse"], result["borne_haute"]), (0.0, 0.0))

    def test_the_difference_is_computed_case_by_case(self) -> None:
        """Soustraire deux moyennes rééchantillonnées à part n'est pas la même chose."""
        from src.classement_moteurs_1_2 import paired_difference

        first = [1.0, 0.0, 1.0, 0.0]
        second = [0.5, 0.5, 0.5, 0.5]
        self.assertAlmostEqual(paired_difference(first, second, draws=500)["difference"], 0.0)

    def test_arms_of_different_length_are_refused(self) -> None:
        from src.classement_moteurs_1_2 import InsufficientData, paired_difference

        with self.assertRaises(InsufficientData):
            paired_difference([1.0, 0.0], [1.0], draws=100)

    def test_a_constant_gain_is_detected_without_crossing_zero(self) -> None:
        from src.classement_moteurs_1_2 import paired_difference

        first = [0.6, 0.7, 0.8, 0.9, 1.0, 0.65, 0.75, 0.85]
        second = [value - 0.2 for value in first]
        result = paired_difference(first, second, draws=2000)
        self.assertGreater(result["borne_basse"], 0.0)
