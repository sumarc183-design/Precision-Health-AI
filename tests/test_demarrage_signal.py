"""Contrat de lecture des profils sans dépendances de calcul."""
import subprocess
import sys
import unittest
from pathlib import Path


class SignalStartupTests(unittest.TestCase):
    def test_same_tolerance_as_archived_solver(self):
        from src import flux_integration, signal_capacite
        self.assertEqual(signal_capacite.TOL, flux_integration.TOL)

    def test_read_without_site_packages(self):
        result = subprocess.run(
            [sys.executable, "-B", "-S", "-c", """
from src.signal_capacite import capacity_signal
report = dict(statut="mesurable", gene="X", reaction="R", sens="direct", contraintes=["C"],
              profil=[dict(activite_pct=p, capacite=p) for p in (100, 0, 1, 5, 10, 25, 50)])
print(capacity_signal(report, "X"))
"""], cwd=Path(__file__).resolve().parents[1], check=True, capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), "{'capacite/R/direct': -1}")
