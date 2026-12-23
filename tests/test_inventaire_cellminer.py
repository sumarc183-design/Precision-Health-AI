import hashlib
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZipFile

from src.inventaire_cellminer import inventaire, verifier


def exemple(nom="output/demo.xlsx"):
    flux = BytesIO()
    with ZipFile(flux, "w") as archive:
        archive.writestr(nom, b"x")
        archive.writestr("output/documentation/Drug_data_explained.xls", b"x")
        archive.writestr("output/documentation/NCI60_CELL_LINE_METADATA.xls", b"x")
    flux.seek(0)
    chemin = Mock(stem="demo")
    chemin.open.return_value = flux
    return chemin, hashlib.sha256(flux.getvalue()).hexdigest()


class TestInventaire(unittest.TestCase):
    def test_sans_lecture_des_classeurs(self):
        chemin, sha = exemple()
        with patch.object(ZipFile, "open", side_effect=AssertionError):
            self.assertEqual(verifier(chemin, sha)["sha256"], sha)

    def test_refus_avant_ouverture(self):
        chemin, _ = exemple()
        with patch("src.inventaire_cellminer.ZipFile") as archive:
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                verifier(chemin, "0" * 64)
            archive.assert_not_called()

    def test_membre_inattendu(self):
        with self.assertRaisesRegex(ValueError, "Contenu"):
            verifier(*exemple("../demo.xlsx"))

    def test_absence(self):
        with patch("pathlib.Path.open", side_effect=FileNotFoundError):
            self.assertEqual(inventaire(Path("demo")), {"statut": "données insuffisantes"})
