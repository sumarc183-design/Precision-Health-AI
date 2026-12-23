import hashlib
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from src.axes_matrices_prism import audit, axes, verifier


def lire(brut):
    return axes(BytesIO(brut), hashlib.sha256(brut).hexdigest())


class TestAxesMatrices(unittest.TestCase):
    def test_valeurs_non_decodees(self):
        self.assertEqual(lire(b",x,y\na,\xff,\n"), ({"a"}, {"x", "y"}))

    def test_empreinte_avant_decodage(self):
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            axes(BytesIO(b"\xff"), "0" * 64)

    def test_formes_invalides(self):
        for brut in (b",x,x\na,1,2", b",x\na,1\na,2", b",x,y\na,1",
                     b",x\n,1", b",x\n", b",x\na,\"1,2\""):
            with self.subTest(brut=brut), self.assertRaises(ValueError):
                lire(brut)

    def test_jointure_exacte_meme_si_ordre_different(self):
        args = (({"a"}, {"g"}), ({"r"}, {"x", "y"}), {"a"},
                [{"row_name": "r"}], [{"column_name": "y", "screen_id": "HTS"},
                                      {"column_name": "x", "screen_id": "autre"}],
                {"a", "b"})
        bilan = verifier(*args)
        self.assertEqual(bilan["modeles_hts_sans_arn"], 1)
        self.assertEqual(bilan["colonnes_hts"], 1)
        self.assertFalse(bilan["valeurs_verifiees"])
        with self.assertRaises(ValueError):
            verifier(args[0], ({"r"}, {"x", "z"}), *args[2:])

    def test_absence(self):
        with patch("src.axes_matrices_prism.table", side_effect=FileNotFoundError):
            self.assertEqual(audit(Path("fictif")), {"statut": "données insuffisantes"})
