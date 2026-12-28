import json
import tempfile
import unittest
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

if find_spec("scipy"):
    from src import aval_uree as pilot


@unittest.skipUnless(find_spec("scipy"), "Installer requirements-flux.txt")
class UreaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=pilot.ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_order_direction_and_single_pass(self):
        out = self.root / "archive"
        with patch.object(pilot, "downstream", return_value={"statut": "non mesurable"}) as calc, \
                patch("builtins.print"):
            pilot.execute(out, {}, None, {}, {})
            with self.assertRaises(FileExistsError):
                pilot.execute(out, {}, None, {}, {})
        self.assertEqual([(c.args[3], c.args[4], c.kwargs["reverse"])
                          for c in calc.call_args_list],
                         [("ENSG00000036473", "MAR03811", False),
                          ("ENSG00000130707", "MAR03813", True)])
        hashes = json.loads((out / "fin.json").read_bytes())
        self.assertEqual(set(hashes), {"debut", "OTC", "ASS1"})
        for key, digest in hashes.items():
            self.assertEqual(sha256((out / f"{key}.json").read_bytes()).hexdigest(), digest)

    def test_interruption_preserves_start_and_blocks_restart(self):
        out = self.root / "archive"
        with patch.object(pilot, "downstream", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                pilot.execute(out, {}, None, {}, {})
            with self.assertRaises(FileExistsError):
                pilot.execute(out, {}, None, {}, {})
        self.assertFalse((out / "fin.json").exists())

    def test_local_plan_change_refused(self):
        with patch.object(pilot.subprocess, "check_output", side_effect=[b"abc", b"different"]):
            with self.assertRaisesRegex(ValueError, "commit"):
                pilot.provenance()

    def test_tampered_source_refused(self):
        """Contrôle unitaire : révision fictive, aucun appel réel à Git."""
        folder = self.root / "sources-aval"
        folder.mkdir()
        (folder / "P04424.json").write_bytes(b"{}")
        with patch.multiple(pilot, LOCAL=self.root, FILES=()), \
                patch.object(pilot.subprocess, "check_output", return_value=b"0" * 40):
            with self.assertRaisesRegex(ValueError, "P04424"):
                pilot.provenance()

    def test_git_revision_read_inside_a_repository(self):
        """Contrôle d'intégration : la révision vient de Git, ignoré hors dépôt."""
        if not (pilot.ROOT / ".git").exists():
            self.skipTest("Hors dépôt Git : la provenance ne peut pas être établie.")
        revision = pilot.subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=pilot.ROOT).decode().strip()
        self.assertRegex(revision, r"^[0-9a-f]{40}$")

    def test_missing_source_abstains(self):
        with patch.object(pilot, "run", side_effect=FileNotFoundError), \
                patch("sys.argv", ["pilot", "--modele", "absent"]), patch("builtins.print") as output:
            pilot.main()
            self.assertEqual(json.loads(output.call_args.args[0]), {"statut": "données insuffisantes"})
