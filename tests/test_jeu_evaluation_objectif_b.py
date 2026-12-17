"""Tests du constructeur du jeu d'évaluation de l'objectif B.

Chaque test vérifie une règle du protocole, pas une commodité d'implémentation :
la classification retenue, l'appariement exact, l'exclusion des gènes déjà lus,
la restriction aux gènes à plusieurs maladies, et le fait qu'un effectif
insuffisant soit rapporté au lieu d'être masqué.
"""

from __future__ import annotations

import unittest

from src.classement_moteurs_1_2 import InsufficientData
from src.jeu_evaluation_objectif_b import (
    MIN_CASES,
    build_cases,
    describe,
    draw_cases,
    diseases_by_gene,
    excluded_genes,
    parse_humsavar,
    parse_mondo_mappings,
)

HUMSAVAR = [
    "   LP/P = likely pathogenic or pathogenic",
    "AAAS        Q9NRG9     VAR_012804  p.Gln15Lys     LP/P     rs121918549    Syndrome A (AAAS) [MIM:231550]",
    "AAAS        Q9NRG9     VAR_012805  p.His160Arg    LP/P     rs1297831120   Syndrome B (AAAS) [MIM:615065]",
    "A1CF        Q9NQ94     VAR_059821  p.Ala558Ser    LB/B     rs11817448     -",
    "ZZZZ        P00000     VAR_000001  p.Ala1Gly      LP/P     rs1            Maladie sans identifiant",
]

MONDO = [
    "# license: https://w3id.org/sssom/license/unspecified",
    "subject_id\tsubject_label\tpredicate_id\tobject_id\tobject_label\tmapping_justification",
    "MONDO:0009279\tsyndrome a\tskos:exactMatch\tOMIM:231550\tA\tsemapv:UnspecifiedMatching",
    "MONDO:0014021\tsyndrome b\tskos:exactMatch\tOMIM:615065\tB\tsemapv:UnspecifiedMatching",
    "MONDO:0000001\tdisease\tskos:closeMatch\tOMIM:999999\tZ\tsemapv:UnspecifiedMatching",
]


class HumsavarTests(unittest.TestCase):
    def test_only_pathogenic_lines_are_read(self) -> None:
        genes = {record["gene"] for record in parse_humsavar(HUMSAVAR)}
        self.assertNotIn("A1CF", genes, "une ligne bénigne ne peut pas servir de vérité")

    def test_a_line_without_mim_is_dropped(self) -> None:
        genes = {record["gene"] for record in parse_humsavar(HUMSAVAR)}
        self.assertNotIn("ZZZZ", genes, "sans identifiant, la maladie n'est pas appariable")

    def test_prose_and_legend_are_not_mistaken_for_records(self) -> None:
        self.assertEqual(len(parse_humsavar(HUMSAVAR)), 2)

    def test_both_variants_of_a_gene_are_kept(self) -> None:
        variants = {record["variant"] for record in parse_humsavar(HUMSAVAR)}
        self.assertEqual(variants, {"VAR_012804", "VAR_012805"})


class MappingTests(unittest.TestCase):
    def test_only_exact_matches_are_kept(self) -> None:
        mapping = parse_mondo_mappings(MONDO)
        self.assertNotIn("999999", mapping, "un appariement approchant déplacerait la vérité")

    def test_header_and_comments_are_ignored(self) -> None:
        self.assertEqual(set(parse_mondo_mappings(MONDO)), {"231550", "615065"})

    def test_a_mim_with_two_mondo_keeps_both(self) -> None:
        lines = list(MONDO) + [
            "MONDO:0000002\tautre\tskos:exactMatch\tOMIM:231550\tA\tsemapv:UnspecifiedMatching"
        ]
        self.assertEqual(
            parse_mondo_mappings(lines)["231550"],
            frozenset({"MONDO:0009279", "MONDO:0000002"}),
        )


class ExclusionTests(unittest.TestCase):
    def test_locus_symbol_is_read_from_the_variation_name(self) -> None:
        manifest = {
            "loci": {
                "tire-1": {"variation_clinvar": "NM_005188.4(CBL):c.1540T>G (p.Ser514Ala)"}
            }
        }
        self.assertIn("CBL", excluded_genes(manifest))

    def test_prepared_variants_are_always_excluded(self) -> None:
        excluded = excluded_genes({"loci": {}})
        self.assertIn("HBB", excluded)
        self.assertIn("PAH", excluded)

    def test_a_manifest_without_loci_section_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            excluded_genes({"loci": "aucune"})

    def test_a_locus_without_variation_name_does_not_crash(self) -> None:
        self.assertEqual(excluded_genes({"loci": {"tire-1": {}}}), frozenset({"HBB", "PAH"}))


class CaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.records = parse_humsavar(HUMSAVAR)
        self.mapping = parse_mondo_mappings(MONDO)

    def test_a_gene_with_two_diseases_is_kept(self) -> None:
        cases = build_cases(self.records, self.mapping)
        self.assertEqual({case["gene"] for case in cases}, {"AAAS"})

    def test_a_gene_with_one_disease_is_dropped(self) -> None:
        single = [self.records[0]]
        self.assertEqual(build_cases(single, self.mapping), [])

    def test_an_excluded_gene_is_dropped_even_if_it_qualifies(self) -> None:
        self.assertEqual(build_cases(self.records, self.mapping, excluded=["aaas"]), [])

    def test_the_truth_is_the_variant_disease_not_the_gene_diseases(self) -> None:
        cases = {case["variant"]: case["verite"] for case in build_cases(self.records, self.mapping)}
        self.assertEqual(cases["VAR_012804"], ("MONDO:0009279",))
        self.assertEqual(cases["VAR_012805"], ("MONDO:0014021",))

    def test_the_order_does_not_depend_on_a_seed(self) -> None:
        first = build_cases(self.records, self.mapping)
        second = build_cases(list(reversed(self.records)), self.mapping)
        self.assertEqual(first, second)

    def test_a_disease_without_exact_match_does_not_count_toward_the_restriction(self) -> None:
        records = [
            {"gene": "GENE", "accession": "P1", "variant": "VAR_1", "change": "p.A1G", "mims": ("231550",)},
            {"gene": "GENE", "accession": "P1", "variant": "VAR_2", "change": "p.A2G", "mims": ("999999",)},
        ]
        self.assertEqual(diseases_by_gene(records, self.mapping), {"GENE": frozenset({"MONDO:0009279"})})
        self.assertEqual(build_cases(records, self.mapping), [])


class DescribeTests(unittest.TestCase):
    def test_an_insufficient_set_is_reported_not_raised(self) -> None:
        state = describe(build_cases(parse_humsavar(HUMSAVAR), parse_mondo_mappings(MONDO)))
        self.assertFalse(state["effectif_suffisant"])
        self.assertEqual(state["minimum_requis"], MIN_CASES)

    def test_genes_are_counted_once(self) -> None:
        state = describe(build_cases(parse_humsavar(HUMSAVAR), parse_mondo_mappings(MONDO)))
        self.assertEqual(state["cas"], 2)
        self.assertEqual(state["genes"], 1)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()


class DrawTests(unittest.TestCase):
    """Le tirage de la section 14, qui est fixé avant toute mesure."""

    def setUp(self) -> None:
        self.cases = [
            {"gene": f"GENE{index:03d}", "variant": f"VAR_{index:03d}{sub}", "verite": ("MONDO:1",)}
            for index in range(10)
            for sub in "abc"
        ]

    def test_one_case_per_gene(self) -> None:
        drawn = draw_cases(self.cases, genes=5)
        self.assertEqual(len({case["gene"] for case in drawn}), 5)
        self.assertEqual(len(drawn), 5)

    def test_a_heavily_annotated_gene_does_not_dominate(self) -> None:
        cases = list(self.cases) + [
            {"gene": "GENE000", "variant": f"VAR_900{n}", "verite": ("MONDO:1",)}
            for n in range(300)
        ]
        drawn = draw_cases(cases, genes=10)
        self.assertEqual(sum(1 for case in drawn if case["gene"] == "GENE000"), 1)

    def test_the_draw_is_reproducible(self) -> None:
        self.assertEqual(draw_cases(self.cases, genes=4), draw_cases(self.cases, genes=4))

    def test_the_draw_does_not_depend_on_the_input_order(self) -> None:
        self.assertEqual(
            draw_cases(self.cases, genes=4),
            draw_cases(list(reversed(self.cases)), genes=4),
        )

    def test_asking_for_more_genes_than_the_set_holds_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            draw_cases(self.cases, genes=11)

    def test_an_empty_draw_is_refused(self) -> None:
        with self.assertRaises(InsufficientData):
            draw_cases(self.cases, genes=0)

    def test_the_drawn_cases_come_from_the_set(self) -> None:
        originals = {(case["gene"], case["variant"]) for case in self.cases}
        for case in draw_cases(self.cases, genes=6):
            self.assertIn((case["gene"], case["variant"]), originals)


class CliTests(unittest.TestCase):
    """L'interface en ligne de commande, qui n'écrit aucun fichier."""

    def test_the_module_opens_no_file_for_writing(self) -> None:
        import inspect

        import src.jeu_evaluation_objectif_b as module

        source = inspect.getsource(module)
        for interdit in ("write_text(", ".write(", "open(", "mkdir("):
            self.assertNotIn(
                interdit,
                source.replace("read_text(", "").replace("# ", ""),
                f"le module ne doit pas écrire : {interdit}",
            )
