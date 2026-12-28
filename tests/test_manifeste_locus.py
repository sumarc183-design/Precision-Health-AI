import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from src import manifeste_locus as manifeste

ROOT = Path(__file__).resolve().parents[1]


class TestManifesteLocus(unittest.TestCase):
    def test_empreinte_du_depot(self):
        """Le contrat porte sur les octets présents dans le dépôt."""
        raw = manifeste.CHEMIN.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), manifeste.SHA256)

    def test_aucune_fin_de_ligne_windows(self):
        """Les octets vérifiés ne contiennent aucun retour chariot."""
        self.assertNotIn(b"\r", manifeste.CHEMIN.read_bytes())

    def test_quinze_loci(self):
        self.assertEqual(len(set(json.loads(manifeste.octets())["loci"])),
                         manifeste.LOCI_ATTENDUS)

    def test_alteration_refusee(self):
        with tempfile.TemporaryDirectory() as dossier:
            copie = Path(dossier) / manifeste.NOM
            copie.write_bytes(manifeste.CHEMIN.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "manifeste"):
                manifeste.octets(copie)

    def test_equivalence_de_la_copie_crlf_historique(self):
        """La copie CRLF a le même contenu, et reste refusée par la vérification."""
        lf = manifeste.CHEMIN.read_bytes()
        crlf = lf.replace(b"\n", b"\r\n")
        self.assertEqual(json.loads(crlf), json.loads(lf))
        self.assertEqual(hashlib.sha256(crlf).hexdigest(),
                         manifeste.SHA256_CRLF_HISTORIQUE)
        with tempfile.TemporaryDirectory() as dossier:
            copie = Path(dossier) / manifeste.NOM
            copie.write_bytes(crlf)
            with self.assertRaisesRegex(ValueError, "manifeste"):
                manifeste.octets(copie)

    def test_aucun_ecart_de_fins_de_ligne_sur_les_fichiers_suivis(self):
        """Intégration : index et copie de travail doivent coïncider, ignoré hors dépôt."""
        if not (ROOT / ".git").exists():
            self.skipTest("Hors dépôt Git : l'état de l'index n'est pas lisible.")
        lignes = subprocess.check_output(
            ["git", "ls-files", "--eol"], cwd=ROOT).decode("utf-8", "replace").splitlines()
        ecarts = [ligne.split("\t")[-1] for ligne in lignes
                  if ligne.startswith("i/lf") and "w/crlf" in ligne.split("\t")[0]]
        self.assertEqual(ecarts, [])


if __name__ == "__main__":
    unittest.main()
