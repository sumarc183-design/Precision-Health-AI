import unittest

from src.preselection_preuves import screen


def refs(number):
    return {"pmids": [str(number)], "organismes": [f"demo:{number}"]}


class ScreeningTests(unittest.TestCase):
    def setUp(self):
        self.goal = dict(objectif="capacite_aval", gene="X", reaction="R2", sens="inverse",
                         contexte="milieu fictif", contraste="intact contre perte totale")
        self.row = dict(self.goal, origine="mesure_experimentale", references=refs(1))
        self.sources = {"modele": refs(2), "choix_des_reactions": refs(3)}

    def test_no_automatic_approval(self):
        self.assertEqual(screen(self.goal, self.row, self.sources),
                         {"statut": "revue manuelle requise"})

    def test_proxies_mismatches_and_outcomes_are_refused(self):
        for change in (dict(objectif="croissance"), dict(objectif="concentration"),
                       dict(reaction="R1"), dict(gene="Y"), dict(sens="direct"),
                       dict(contexte="autre"), dict(contraste="perte partielle"),
                       dict(resultat=0), dict(origine="simulation")):
            with self.subTest(change=change):
                result = screen(self.goal, dict(self.row, **change), self.sources)
                self.assertEqual(result["statut"], "données insuffisantes")

    def test_missing_inputs_abstain(self):
        for sources in (None, {}, {"modele": refs(2)}, dict(self.sources, modele={})):
            self.assertEqual(screen(self.goal, self.row, sources)["statut"], "données insuffisantes")
        self.row["references"] = {}
        self.assertEqual(screen(self.goal, self.row, self.sources)["statut"], "données insuffisantes")

    def test_all_declared_sources_checked_even_if_incomplete(self):
        self.sources["modele"]["pmids"] = [" PMID:1 "]
        self.sources["autre"] = {"organismes": ["DEMO:1"]}
        self.assertEqual(screen(self.goal, self.row, self.sources), {
            "statut": "données insuffisantes", "recouvrements": ["autre", "modele"],
            "lacunes": ["autre"]})

    def test_incompatible_contributor_registry(self):
        self.sources["modele"]["organismes"] = ["autre:2"]
        result = screen(self.goal, self.row, self.sources)
        self.assertEqual(result["statut"], "données insuffisantes")
        self.assertEqual(result["lacunes"], ["modele"])

    def test_phenotypes_have_separate_requirements(self):
        goal = dict(objectif="phenotype_variant", gene="X", variant="V")
        sources = dict(uniprot=refs(2), clinvar=refs(3), opentargets=refs(4))
        row = dict(goal, origine="observation_variant", references=refs(1))
        self.assertEqual(screen(goal, row, sources)["statut"], "revue manuelle requise")
        for change in (dict(origine="maladie"), dict(origine="patient"), dict(origine="gene"),
                       dict(variant="W"), dict(maladie_attendue="Z")):
            self.assertEqual(screen(goal, dict(row, **change), sources)["statut"],
                             "données insuffisantes")
        sources["uniprot"] = refs(1)
        self.assertEqual(screen(goal, row, sources)["recouvrements"], ["uniprot"])
