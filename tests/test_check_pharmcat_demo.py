import unittest

from src.check_pharmcat_demo import (
    check_clinpgx_variant,
    check_contrast,
    check_multigene,
    check_phase,
    gene_result,
    require_call,
)


def gene(calls, missing=(), required=(), uncallable=(), warnings=()):
    """Reprend les champs que PharmCAT 3.4.0 renvoie pour un gène."""
    return {"results": [{
        "gene": "CYP2C19",
        "diplotypes": [{"name": name} for name in calls],
        "uncallableHaplotypes": list(uncallable),
        "warnings": list(warnings),
        "matchData": {
            "missingPositions": list(missing),
            "missingRequiredPositions": list(required),
            "effectivelyPhased": True,
        },
    }]}


class GeneResultTests(unittest.TestCase):
    def test_appel_unique(self):
        result = gene_result(gene(["*1/*2"]), "CYP2C19")
        self.assertEqual((result["statut"], result["diplotype"]), ("appel documenté", "*1/*2"))

    def test_invalid_call_or_metadata_cannot_document_a_diplotype(self):
        for value in (None, "", " ", 0, ".", "./.", "*1/.", "NA", "*1/*2 "):
            with self.subTest(value=value):
                result = gene_result(gene([value]), "CYP2C19")
                self.assertEqual(result["statut"], "données insuffisantes")
        for field in ("warnings", "diplotypes", "missingPositions",
                      "missingRequiredPositions", "effectivelyPhased", "uncallableHaplotypes"):
            output = gene(["*1/*2"])
            entry = output["results"][0]
            target = entry if field in entry else entry["matchData"]
            target[field] = "false" if field == "effectivelyPhased" else {}
            with self.subTest(field=field):
                self.assertEqual(gene_result(output, "CYP2C19")["statut"], "données insuffisantes")

    def test_required_position_prevents_a_positive_control(self):
        output = gene(["*1/*2"], required=["chr1:1"])
        with self.assertRaises(ValueError):
            require_call(output, "CYP2C19", "*1/*2")

    def test_abstentions(self):
        cases = {
            "aucun appel": gene([]),
            "positions manquantes": gene([], [{"position": 1}]),
            "positions manquantes ": gene(["*1/*1"], [{"position": 1}]),
            "positions requises manquantes": gene([], required=["chr8:18400194"]),
            "plusieurs diplotypes": gene(["*1/*1", "*1/*2"]),
            "résultat PharmCAT absent": {"results": []},
            "résultat PharmCAT absent,": {},
        }
        for reason, output in cases.items():
            with self.subTest(reason=reason):
                result = gene_result(output, "CYP2C19")
                self.assertEqual(result["statut"], "données insuffisantes")
                self.assertTrue(result["motif"].startswith(reason.strip()))


    def test_mute_output_is_distinguished_from_the_causes_pharmcat_provides(self):
        """La sortie muette du cas partiel, et les causes que PharmCAT nomme."""
        mute = gene_result(gene([]), "CYP2C19")
        self.assertEqual(mute["motif"], "aucun appel renvoyé par PharmCAT, cause non fournie")

        named = {
            "positions requises manquantes signalées par PharmCAT":
                gene([], required=["chr8:18400194"]),
            "aucun appel ; PharmCAT déclare des haplotypes non appelables":
                gene([], uncallable=["*70", "*71"]),
            "aucun appel ; PharmCAT a émis un avertissement":
                gene([], warnings=["avertissement de démonstration"]),
        }
        for reason, output in named.items():
            with self.subTest(reason=reason):
                result = gene_result(output, "CYP2C19")
                self.assertEqual(result["statut"], "données insuffisantes")
                self.assertEqual(result["motif"], reason)

    def test_a_missing_field_is_incomplete_not_mute(self):
        output = gene([])
        del output["results"][0]["warnings"]
        result = gene_result(output, "CYP2C19")
        self.assertEqual(result["motif"], "résultat PharmCAT absent, dupliqué ou incomplet")


class PharmcatContrastTests(unittest.TestCase):
    def test_phase_control_distinguishes_inferred_call_from_explicit_opposite_phase(self):
        cyp3a5 = {
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*3"}],
            "matchData": {"missingPositions": []},
        }
        opposite_gene = {
            "gene": "CYP2C19",
            "diplotypes": [],
            "matchData": {"missingPositions": [], "effectivelyPhased": True},
        }
        unphased_gene = {
            "gene": "CYP2C19",
            "diplotypes": [{"name": "*2/*38"}],
            "matchData": {"missingPositions": [], "effectivelyPhased": False},
        }
        opposite = {"results": [cyp3a5, opposite_gene]}
        unphased = {"results": [cyp3a5, unphased_gene]}

        check_phase(opposite, unphased)
        unphased_gene["matchData"]["effectivelyPhased"] = True
        with self.assertRaisesRegex(ValueError, "cas non phasé"):
            check_phase(opposite, unphased)

    def test_multigene_requires_complete_calls_and_partial_abstention(self):
        cyp3a5 = {
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*3"}],
            "matchData": {"missingPositions": []},
        }
        cyp2c19 = {
            "gene": "CYP2C19",
            "diplotypes": [{"name": "*2/*38"}],
            "matchData": {"missingPositions": []},
        }
        complete = {"results": [cyp3a5, cyp2c19]}
        partial = {"results": [cyp3a5, {**cyp2c19, "diplotypes": []}]}
        intermediate = {"results": [cyp3a5, {**cyp2c19, "diplotypes": []}]}

        check_multigene(partial, intermediate, complete)
        with self.assertRaisesRegex(ValueError, "contraste partiel"):
            check_multigene(partial, complete, complete)
        with self.assertRaisesRegex(ValueError, "contraste partiel"):
            check_multigene(complete, intermediate, complete)

    def test_clinpgx_requires_matching_reference_assembly_and_alleles(self):
        location = {
            "assembly": "GRCh38",
            "begin": 99672916,
            "end": 99672916,
            "sequence": {"name": "[GRCh38]chr7"},
            "referenceAllele": "T",
            "variantAlleles": ["C"],
        }
        variant = {
            "id": "PA166157267",
            "version": 7,
            "symbol": "rs776746",
            "relatedGenes": [{"symbol": "CYP3A5"}],
            "locations": [location],
        }
        check_clinpgx_variant({"data": variant})
        for field, value in (("assembly", "GRCh37"), ("referenceAllele", "C")):
            with self.subTest(field=field):
                variant["locations"] = [{**location, field: value}]
                with self.assertRaisesRegex(ValueError, "GRCh38 incompatible"):
                    check_clinpgx_variant({"data": variant})

    def test_requires_an_observed_call_and_an_observed_abstention(self):
        called = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*1"}],
            "matchData": {"missingPositions": []},
        }]}
        missing = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [],
            "matchData": {"missingPositions": [{"position": 101}]},
        }]}

        variant = {"results": [{
            "gene": "CYP3A5",
            "diplotypes": [{"name": "*1/*3"}],
            "matchData": {"missingPositions": []},
        }]}
        check_contrast(called, missing, variant)
        with self.assertRaisesRegex(ValueError, "positions manquantes"):
            check_contrast(missing, missing, variant)
        with self.assertRaisesRegex(ValueError, "abstention non démontrée"):
            check_contrast(called, called, variant)
        with self.assertRaisesRegex(ValueError, r"diplotype attendu \*1/\*3"):
            check_contrast(called, missing, called)
