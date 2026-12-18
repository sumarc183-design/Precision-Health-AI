import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import retour_flux as reader


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

        def save(name, value):
            raw = json.dumps(value).encode()
            (self.root / name).write_bytes(raw)
            return sha256(raw).hexdigest()

        start = save("debut.json", {"modele": "fictif", "hypothese": "simulation"})
        hashes = {}
        for symbol, (gene, reactions, reverse) in reader.CASES.items():
            hashes[symbol] = save(symbol + ".json", {
                "gene": gene, "bornes_initiales": dict.fromkeys(reactions, [0, 1]),
                "sens": "inverse" if reverse else "direct", "courbe": [],
                "statut": "non mesurable",
            })
        self.enterContext(patch.multiple(reader, START=start, END=save("fin.json", hashes)))

    def test_no_invented_sensitivity(self):
        result = reader.feedback(self.root)
        self.assertEqual(len(result["cas"]), 6)
        case = result["cas"][reader.CASES["OTC"][0]]
        self.assertEqual(case["sens"], "inverse")
        self.assertEqual(case["statut"], "non mesurable")
        self.assertIsNone(case["uniquement_a_zero"])

    def test_incomplete_batch_abstains(self):
        (self.root / "G6PD.json").unlink()
        self.assertEqual(reader.feedback(self.root), {"statut": "données insuffisantes"})

    def test_integrity_errors_are_not_abstentions(self):
        for name in ("debut.json", "fin.json", "FAH.json"):
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "Empreinte invalide"):
                reader.feedback(self.root)
            path.write_bytes(original)
