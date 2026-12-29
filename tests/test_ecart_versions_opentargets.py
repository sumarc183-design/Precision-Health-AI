import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import ecart_versions_opentargets as ecarts

ANCIENS = {
    "eva": {("ENSG1", "MONDO:1"), ("ENSG2", "MONDO:2")},
    "clingen": {("ENSG1", "MONDO:1")},
    "impc": {("ENSG9", "MONDO:9")},
}
RECENTS = {
    "eva": {("ENSG1", "MONDO:1"), ("ENSG2", "MONDO:2"), ("ENSG3", "MONDO:3")},
    "clingen": {("ENSG1", "MONDO:1"), ("ENSG4", "MONDO:4")},
    "impc": {("ENSG9", "MONDO:9")},
    "crispr": {("ENSG5", "MONDO:5")},
}


class TestComparabilite(unittest.TestCase):
    def test_source_disparue_rend_le_perimetre_incomparable(self):
        bilan = ecarts.comparabilite(ANCIENS, {k: v for k, v in RECENTS.items() if k != "impc"})
        self.assertEqual(bilan["sources_disparues"], ["impc"])
        self.assertFalse(bilan["perimetre_comparable"])

    def test_source_effondree_rend_le_perimetre_incomparable(self):
        anciens = {"eva": {("E", f"M{i}") for i in range(100)}}
        recents = {"eva": {("E", f"M{i}") for i in range(80)}}
        bilan = ecarts.comparabilite(anciens, recents)
        self.assertEqual(bilan["sources_en_baisse"], ["eva"])
        self.assertFalse(bilan["perimetre_comparable"])

    def test_baisse_dans_la_tolerance_reste_comparable(self):
        anciens = {"eva": {("E", f"M{i}") for i in range(100)}}
        recents = {"eva": {("E", f"M{i}") for i in range(95)}}
        self.assertTrue(ecarts.comparabilite(anciens, recents)["perimetre_comparable"])

    def test_source_apparue_seule_reste_comparable(self):
        bilan = ecarts.comparabilite(ANCIENS, RECENTS)
        self.assertEqual(bilan["sources_apparues"], ["crispr"])
        self.assertEqual(bilan["sources_disparues"], [])
        self.assertTrue(bilan["perimetre_comparable"])


class TestEcart(unittest.TestCase):
    def test_couples_absents_et_soutien_hors_clingen(self):
        mesure = ecarts.ecart(ANCIENS, RECENTS)
        self.assertEqual(mesure["couples_ancienne"], 3)
        self.assertEqual(mesure["couples_recente"], 6)
        # ENSG3, ENSG4 et ENSG5 sont absents de l'ancienne version.
        self.assertEqual(mesure["couples_absents_de_l_ancienne"], 3)
        # ENSG4 n'est soutenu que par clingen : il sort du compte hors ClinGen.
        self.assertEqual(mesure["dont_soutenus_hors_clingen"], 2)
        avec_clingen = ecarts.ecart(ANCIENS, RECENTS, hors_source=("eva", "crispr"))
        self.assertEqual(avec_clingen["dont_soutenus_hors_eva_crispr"], 1)

    def test_solde_nul_avec_renouvellement_et_recouvrement(self):
        a, b, c = ("A", "1"), ("B", "2"), ("C", "3")
        mesure = ecarts.ecart({"eva": {a, b}, "autre": {b}},
                              {"eva": {b, c}, "autre": {a, c}})
        mouvements = mesure["mouvements_par_source"]
        self.assertEqual(mouvements["eva"], {
            "entrees": 1, "sorties": 1, "solde": 0, "absents_de_toute_source_ancienne": 1})
        self.assertEqual(mouvements["autre"]["entrees"], 2)
        self.assertEqual(mouvements["autre"]["absents_de_toute_source_ancienne"], 1)
        self.assertEqual(mesure["dont_soutenus_hors_clingen"], 1)

    def test_aucun_perimetre_vide_ou_identique(self):
        self.assertFalse(ecarts.comparabilite({}, RECENTS)["perimetre_comparable"])
        self.assertEqual(ecarts.bilan(ancienne="26.12")["statut"], "données insuffisantes")

    def test_versions_vides(self):
        mesure = ecarts.ecart({}, {})
        self.assertEqual(mesure["couples_absents_de_l_ancienne"], 0)


class TestBilan(unittest.TestCase):
    def test_version_absente(self):
        with tempfile.TemporaryDirectory() as dossier:
            (Path(dossier) / "26.09").mkdir()
            (Path(dossier) / "26.12").mkdir()
            sortie = ecarts.bilan(dossier=Path(dossier))
        self.assertEqual(sortie["statut"], "données insuffisantes")
        self.assertEqual(sortie["motif"], "version absente")

    def test_perimetre_incomparable_interdit_de_conclure(self):
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            for nom in ("26.09", "26.12"):
                (racine / nom).mkdir()
                (racine / nom / "part-00000.parquet").write_bytes(b"factice")
            amputes = {k: v for k, v in RECENTS.items() if k != "impc"}
            with patch.object(ecarts, "couples", side_effect=[ANCIENS, amputes]), \
                    patch.object(ecarts, "genes_du_modele", return_value=None):
                sortie = ecarts.bilan(dossier=racine)
        self.assertFalse(sortie["perimetre_comparable"])
        self.assertEqual(sortie["nouveautes_etablies"], "données insuffisantes")
        self.assertEqual(sortie["couples_metaboliques"], "données insuffisantes")

    def test_intersection_metabolique_quand_le_modele_est_present(self):
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            for nom in ("26.09", "26.12"):
                (racine / nom).mkdir()
                (racine / nom / "part-00000.parquet").write_bytes(b"factice")
            with patch.object(ecarts, "couples", side_effect=[ANCIENS, RECENTS]), \
                    patch.object(ecarts, "genes_du_modele", return_value={"ENSG3", "ENSG9"}):
                sortie = ecarts.bilan(dossier=racine)
        # ENSG3 est nouveau et métabolique ; ENSG9 est métabolique mais déjà connu.
        self.assertEqual(sortie["couples_metaboliques"], 1)
        self.assertNotIn("nouveautes_etablies", sortie)


class TestGenesDuModele(unittest.TestCase):
    def test_absence_du_modele(self):
        self.assertIsNone(ecarts.genes_du_modele(Path("absent.tsv")))

    def test_lecture_des_identifiants(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "genes.tsv"
            chemin.write_text("genes\tgeneSymbols\nENSG1\tA\n\tB\nENSG2\tC\n",
                              encoding="utf-8")
            self.assertEqual(ecarts.genes_du_modele(chemin), {"ENSG1", "ENSG2"})


if __name__ == "__main__":
    unittest.main()
