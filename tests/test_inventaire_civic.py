import hashlib
import unittest
from pathlib import Path
from unittest.mock import patch

from src import inventaire_civic as civic


class TestInventaireCivic(unittest.TestCase):
    def test_comptage_sans_conclusion(self):
        raw = b'{"data":{"a":{"totalCount":2},"b":{"totalCount":7}}}'
        with patch.object(civic, "SHA256", hashlib.sha256(raw).hexdigest()):
            bilan = civic.compter(raw)
        self.assertEqual((bilan["fiches_A"], bilan["fiches_B"]), (2, 7))
        self.assertEqual(bilan["cas_independants"], "données insuffisantes")

    def test_refus_avant_decodage(self):
        with patch.object(civic.json, "loads") as decode:
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                civic.compter(b"alteration")
            decode.assert_not_called()

    def test_absence(self):
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError):
            self.assertEqual(civic.inventaire(Path("demo")), {"statut": "données insuffisantes"})
