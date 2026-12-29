import hashlib
import unittest
from pathlib import Path
from unittest.mock import patch

from src import faisabilite_clingen_temporel as clingen

ENTETE = (
    b'"CLINGEN GENE DISEASE VALIDITY CURATIONS","","",""\n'
    b'"FILE CREATED: 2026-12-29","","",""\n'
    b'"+++++++++++","+++","+++","+++"\n'
    b'"GENE SYMBOL","DISEASE ID (MONDO)","CLASSIFICATION","CLASSIFICATION DATE"\n'
    b'"+++++++++++","+++","+++","+++"\n'
)
FICHES = (
    b'"PC","MONDO:0009949","Definitive","2026-09-30T16:00:00.000Z"\n'
    b'"GLUL","MONDO:0012345","Moderate","2026-12-11T16:00:00.000Z"\n'
    b'"BRCA2","MONDO:0007254","Definitive","2026-12-01T16:00:00.000Z"\n'
    b'"PAH","MONDO:0009861","Limited","2026-12-02T16:00:00.000Z"\n'
    b'"GSTZ1","MONDO:0009938","Moderate","2024-01-01T16:00:00.000Z"\n'
)
MODELE = (b"genes\tgeneSymbols\n"
          b"ENSG00000173599\tPC\n"
          b"ENSG00000135821\tGLUL\n"
          b"ENSG00000171759\tPAH\n"
          b"ENSG00000000001\t\n")


class TestFaisabiliteClingenTemporel(unittest.TestCase):
    def test_empreinte_verifiee_avant_decodage(self):
        with patch.object(Path, "read_bytes", return_value=b"alteration"):
            with self.assertRaisesRegex(ValueError, "Empreinte invalide"):
                clingen.verifie(Path("x.csv"), clingen.SHA256)

    def test_entete_de_presentation_ignore(self):
        fiches = clingen.curations(ENTETE + FICHES)
        self.assertEqual(len(fiches), 5)
        self.assertEqual(fiches[0]["GENE SYMBOL"], "PC")
        self.assertEqual(fiches[0]["CLASSIFICATION DATE"][:10], "2026-09-30")

    def test_symboles_sans_valeur_vide(self):
        self.assertEqual(clingen.symboles_metaboliques(MODELE), {"PC", "GLUL", "PAH"})

    def test_coupure_classification_et_intersection(self):
        bilan = clingen.bilan(clingen.curations(ENTETE + FICHES),
                              clingen.symboles_metaboliques(MODELE))
        self.assertEqual(bilan["curations"], 5)
        detail = bilan["par_coupure"]["2026-09-01"]
        # BRCA2 est solide mais hors modèle ; PAH est dans le modèle mais Limited ;
        # GSTZ1 est antérieur à la coupure.
        self.assertEqual((detail["posterieures"], detail["solides"]), (4, 3))
        self.assertEqual(detail["couples"], ["GLUL MONDO:0012345", "PC MONDO:0009949"])
        self.assertEqual(bilan["par_coupure"]["2026-11-01"]["metaboliques"], 1)

    def test_aucune_conclusion_de_population_independante(self):
        bilan = clingen.bilan(clingen.curations(ENTETE + FICHES),
                              clingen.symboles_metaboliques(MODELE))
        self.assertEqual(bilan["population_independante"], "données insuffisantes")

    def test_source_absente(self):
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError):
            self.assertEqual(clingen.inventaire(),
                             {"statut": "données insuffisantes", "motif": "source absente"})

    def test_empreintes_declarees_sont_celles_des_copies_locales(self):
        """Ignoré si les copies hors Git ne sont pas présentes sur le poste."""
        for chemin, digest in ((clingen.DOSSIER / clingen.FICHIER, clingen.SHA256),
                               (clingen.GEM, clingen.GEM_SHA256)):
            if not chemin.is_file():
                self.skipTest(f"Copie locale absente : {chemin.name}")
            with self.subTest(fichier=chemin.name):
                self.assertEqual(hashlib.sha256(chemin.read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
