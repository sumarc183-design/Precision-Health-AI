"""Tests de la référence d'atteignabilité du moteur 3.

Les tests portent sur les propriétés dont dépend la valeur de la référence : la
sévérité du parcours, l'indépendance à l'ordre, le traitement des réactions
réversibles, et le fait qu'une voie de contournement empêche la perte.
"""

from __future__ import annotations

import random
import unittest

from src.classement_moteurs_1_2 import InsufficientData
from src.moteur3_reference_graphe import (
    Reaction,
    lost_metabolites,
    reachable_metabolites,
    reactions_of_gene,
    reference_prediction,
)


class ReachabilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.reactions = [
            Reaction("R1", ["A"], ["B"]),
            Reaction("R2", ["B", "C"], ["D"]),
            Reaction("R3", ["D"], ["E"]),
        ]

    def test_single_use_iterators(self):
        for seeds in (["A", "C"], iter(["A", "C"])):
            self.assertEqual(lost_metabolites(self.reactions, seeds, iter(["R3"])), {"E"})
        with self.assertRaises(InsufficientData):
            lost_metabolites(self.reactions, iter(["A"]), iter([]))

    def test_deferred_directions_fire_once(self):
        reactions = [
            Reaction("join", ["B", "C"], ["D"]),
            Reaction("b", ["A"], ["B"]),
            Reaction("duplicate", ["A"], ["B"]),
            Reaction("c", ["A"], ["C"]),
            Reaction("source", [], ["A"]),
        ]
        self.assertEqual(reachable_metabolites(reactions, []), set("ABCD"))
        self.assertEqual(reachable_metabolites(reactions, [], ["c"]), set("AB"))

    def test_same_closure_as_full_scan(self):
        rng = random.Random(2312)
        nodes = list("ABCDEFGHIJKL")
        for trial in range(500):
            reactions = [Reaction(str(i), rng.sample(nodes, rng.randrange(4)),
                                  rng.sample(nodes, rng.randrange(4)), rng.choice([True, False]))
                         for i in range(rng.randrange(25))]
            cut = {r.identifier for r in reactions if rng.random() < 0.2}
            seeds = rng.sample(nodes, rng.randrange(5))
            expected = set(seeds)
            previous = -1
            while previous != len(expected):
                previous = len(expected)
                for reaction in reactions:
                    if reaction.identifier not in cut:
                        for needed, produced in reaction.directions():
                            if needed <= expected:
                                expected.update(produced)
            self.assertEqual(reachable_metabolites(reactions, seeds, cut), expected, trial)

    def test_all_substrates_are_required(self) -> None:
        """Sans C, R2 ne peut pas avancer : la forme permissive serait fausse."""
        reached = reachable_metabolites(self.reactions, seeds=["A"])
        self.assertEqual(reached, frozenset({"A", "B"}))

    def test_a_complete_chain_is_followed_to_the_end(self) -> None:
        reached = reachable_metabolites(self.reactions, seeds=["A", "C"])
        self.assertEqual(reached, frozenset({"A", "B", "C", "D", "E"}))

    def test_the_result_does_not_depend_on_the_reaction_order(self) -> None:
        forward = reachable_metabolites(self.reactions, seeds=["A", "C"])
        backward = reachable_metabolites(list(reversed(self.reactions)), seeds=["A", "C"])
        self.assertEqual(forward, backward)

    def test_a_reversible_reaction_advances_both_ways(self) -> None:
        reactions = [Reaction("R", ["X"], ["Y"], reversible=True)]
        self.assertIn("X", reachable_metabolites(reactions, seeds=["Y"]))
        self.assertIn("Y", reachable_metabolites(reactions, seeds=["X"]))

    def test_an_irreversible_reaction_does_not(self) -> None:
        reactions = [Reaction("R", ["X"], ["Y"])]
        self.assertNotIn("X", reachable_metabolites(reactions, seeds=["Y"]))

    def test_a_cut_reaction_is_ignored(self) -> None:
        reached = reachable_metabolites(self.reactions, seeds=["A", "C"], blocked=["R2"])
        self.assertEqual(reached, frozenset({"A", "B", "C"}))


class LossTests(unittest.TestCase):
    def setUp(self) -> None:
        self.reactions = [
            Reaction("R1", ["A"], ["B"]),
            Reaction("R2", ["B"], ["C"]),
            Reaction("CONTOURNEMENT", ["A"], ["C"]),
        ]

    def test_a_bypass_prevents_the_loss(self) -> None:
        """C reste atteignable par l'autre voie : la référence ne doit rien perdre."""
        self.assertEqual(lost_metabolites(self.reactions, ["A"], ["R2"]), frozenset())

    def test_cutting_both_routes_loses_the_product(self) -> None:
        lost = lost_metabolites(self.reactions, ["A"], ["R2", "CONTOURNEMENT"])
        self.assertEqual(lost, frozenset({"C"}))

    def test_an_already_unreachable_metabolite_is_not_counted_as_lost(self) -> None:
        reactions = list(self.reactions) + [Reaction("R4", ["INCONNU"], ["Z"])]
        self.assertNotIn("Z", lost_metabolites(reactions, ["A"], ["R2", "CONTOURNEMENT"]))

    def test_cutting_nothing_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            lost_metabolites(self.reactions, ["A"], [])


class GeneRuleTests(unittest.TestCase):
    RULES = {
        "MAR1": "ENSG00000171759",
        "MAR2": "ENSG00000171759 or ENSG00000000001",
        "MAR3": "ENSG00000017175",
        "MAR4": "",
    }

    def test_a_gene_is_matched_whole_not_as_a_substring(self) -> None:
        found = reactions_of_gene(self.RULES, "ENSG00000017175")
        self.assertEqual(found, frozenset({"MAR3"}))

    def test_a_rule_naming_several_genes_is_matched(self) -> None:
        found = reactions_of_gene(self.RULES, "ENSG00000171759")
        self.assertEqual(found, frozenset({"MAR1", "MAR2"}))

    def test_parentheses_and_operators_are_not_mistaken_for_genes(self) -> None:
        rules = {"MAR5": "(ENSG1 and ENSG2) or ENSG3"}
        self.assertEqual(reactions_of_gene(rules, "ENSG2"), frozenset({"MAR5"}))
        self.assertEqual(reactions_of_gene(rules, "and"), frozenset())

    def test_an_empty_gene_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            reactions_of_gene(self.RULES, "  ")


class PredictionTests(unittest.TestCase):
    def test_a_gene_without_reaction_abstains(self) -> None:
        with self.assertRaises(InsufficientData):
            reference_prediction([], {"MAR1": "AUTRE"}, ["A"], "ENSG1")

    def test_the_prediction_names_the_cut_reactions(self) -> None:
        reactions = [Reaction("MAR1", ["A"], ["B"]), Reaction("MAR2", ["B"], ["C"])]
        rules = {"MAR1": "ENSG1", "MAR2": "ENSG2"}
        prediction = reference_prediction(reactions, rules, ["A"], "ENSG1")
        self.assertEqual(prediction["reactions_coupees"], ("MAR1",))
        self.assertEqual(prediction["metabolites_perdus"], ("B", "C"))

    def test_two_reactions_of_one_gene_are_cut_together(self) -> None:
        """Le cas G6PD : deux réactions de même stœchiométrie, l'une compenserait."""
        reactions = [Reaction("MAR1", ["A"], ["B"]), Reaction("MAR2", ["A"], ["B"])]
        rules = {"MAR1": "ENSG1", "MAR2": "ENSG1"}
        prediction = reference_prediction(reactions, rules, ["A"], "ENSG1")
        self.assertEqual(prediction["reactions_coupees"], ("MAR1", "MAR2"))
        self.assertEqual(prediction["metabolites_perdus"], ("B",))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()


MODEL = """metabolites:
  - !!omap
    - id: MAM00001c
reactions:
  - !!omap
    - id: MAR00001
    - metabolites: !!omap
      - MAM00001c: -1.0
      - MAM00002c: 1.0
    - lower_bound: 0.0
    - upper_bound: 1000.0
    - gene_reaction_rule: ENSG1
  - !!omap
    - id: MAR00002
    - metabolites: !!omap
      - MAM00002c: -1.0
      - MAM00003c: 1.0
    - lower_bound: -1000.0
    - upper_bound: 1000.0
    - gene_reaction_rule: ENSG2 or ENSG3
  - !!omap
    - id: MAR00003
    - metabolites: !!omap
      - MAM00001c: -1.0
    - lower_bound: -1000.0
    - upper_bound: 1000.0
    - gene_reaction_rule: ''
""".splitlines()


class ModelReadingTests(unittest.TestCase):
    """La lecture du modèle, dont dépendent les chiffres publiés."""

    def setUp(self) -> None:
        from src.moteur3_reference_graphe import parse_model

        self.reactions, self.rules, self.seeds = parse_model(MODEL)

    def test_an_exchange_reaction_becomes_a_seed_not_a_reaction(self) -> None:
        identifiers = {reaction.identifier for reaction in self.reactions}
        self.assertNotIn("MAR00003", identifiers)
        self.assertEqual(self.seeds, frozenset({"MAM00001c"}))

    def test_bounds_decide_reversibility(self) -> None:
        by_id = {reaction.identifier: reaction for reaction in self.reactions}
        self.assertFalse(by_id["MAR00001"].reversible)
        self.assertTrue(by_id["MAR00002"].reversible)

    def test_substrates_and_products_follow_the_sign(self) -> None:
        by_id = {reaction.identifier: reaction for reaction in self.reactions}
        self.assertEqual(by_id["MAR00001"].substrates, frozenset({"MAM00001c"}))
        self.assertEqual(by_id["MAR00001"].products, frozenset({"MAM00002c"}))

    def test_the_gene_rules_are_kept(self) -> None:
        self.assertEqual(self.rules["MAR00002"], "ENSG2 or ENSG3")

    def test_the_whole_chain_is_reachable_from_the_declared_seed(self) -> None:
        reached = reachable_metabolites(self.reactions, self.seeds)
        self.assertEqual(reached, frozenset({"MAM00001c", "MAM00002c", "MAM00003c"}))

    def test_a_file_without_reactions_is_refused(self) -> None:
        from src.moteur3_reference_graphe import parse_model

        with self.assertRaises(InsufficientData):
            parse_model(["metabolites:", "  - !!omap", "    - id: MAM00001c"])


class ComparisonSetTests(unittest.TestCase):
    """Le jeu de comparaison, fixé avant tout calcul de flux."""

    def setUp(self) -> None:
        self.candidates = [
            {"symbole": f"G{index:03d}", "reactions": 1, "perdus": 1}
            for index in range(30)
        ]

    def test_a_gene_with_several_reactions_is_excluded(self) -> None:
        from src.moteur3_reference_graphe import draw_comparison_set

        candidates = list(self.candidates) + [
            {"symbole": "MULTI", "reactions": 5, "perdus": 99}
        ]
        self.assertNotIn("MULTI", draw_comparison_set(candidates, cases=30))

    def test_a_gene_where_the_reference_is_silent_is_excluded(self) -> None:
        from src.moteur3_reference_graphe import draw_comparison_set

        candidates = list(self.candidates) + [
            {"symbole": "MUET", "reactions": 1, "perdus": 0}
        ]
        self.assertNotIn("MUET", draw_comparison_set(candidates, cases=30))

    def test_the_draw_is_reproducible_and_ordered(self) -> None:
        from src.moteur3_reference_graphe import draw_comparison_set

        first = draw_comparison_set(self.candidates, cases=10)
        self.assertEqual(first, draw_comparison_set(self.candidates, cases=10))
        self.assertEqual(first, sorted(first))

    def test_the_draw_does_not_depend_on_the_input_order(self) -> None:
        from src.moteur3_reference_graphe import draw_comparison_set

        self.assertEqual(
            draw_comparison_set(self.candidates, cases=10),
            draw_comparison_set(list(reversed(self.candidates)), cases=10),
        )

    def test_too_few_eligible_cases_is_refused(self) -> None:
        from src.moteur3_reference_graphe import draw_comparison_set

        with self.assertRaises(InsufficientData):
            draw_comparison_set(self.candidates[:5], cases=20)
