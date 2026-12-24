import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from src import livraison as app


class Livraison(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=app.ROOT)
        self.addCleanup(tmp.cleanup)
        self.dossier = Path(tmp.name)

    def test_sans_donnees_ni_reseau(self):
        with patch.object(app, "lire_agregats") as lecture:
            brut = app.construire()
        lecture.assert_not_called()
        self.assertEqual(brut, app.construire())
        with zipfile.ZipFile(io.BytesIO(brut)) as z:
            self.assertEqual(sorted(z.namelist()), ["LICENSE.txt", "index.html", "manifest.json"])
            page = z.read("index.html")
            manifeste = json.loads(z.read("manifest.json"))
        self.assertEqual(manifeste["index_sha256"], app.empreinte(page))
        self.assertEqual(manifeste["rapports_sha256"], {})
        self.assertIn(b"default-src 'none'", page)
        self.assertIn("les rapports agrégés ne sont pas inclus", page.decode())
        for interdit in (b"<script", b"<form", b"https:", b"http:", b"file:", b"data/"):
            self.assertNotIn(interdit, page)

    def test_seuls_les_indicateurs_prevus_sont_rendus(self):
        bilan = {b: {"mae": 0.5} for b in app.BRAS}
        bilan["forte"]["mae"] = 0.49
        rapports = [
            {"statut": "données insuffisantes", "motif": "origine sans cible",
             "couverture": {"sans_cible": 2, "absents": 154709}},
            {"bilan": bilan, "libre": "TEXTE_INTERDIT"},
            {"accords": dict.fromkeys(app.BRAS, 0.5), "groupes_ameliores": 0},
            {"bornes": {"absents": 10, "inferieure": -0.5, "superieure": 0.5}},
        ]
        page = app.page(rapports).decode()
        self.assertNotIn("TEXTE_INTERDIT", page)
        self.assertIn("2,00 %", page)
        self.assertIn("0,49000", page)
        self.assertIn("Comparaison non mesurable", page)
        self.assertIn("85,89 %", page)
        self.assertIn("263 ont au moins", page)
        rapports[0]["mae"] = {}
        with self.assertRaises(ValueError):
            app.page(rapports)

    def test_empreinte_avant_decodage(self):
        nom = next(iter(app.RAPPORTS))
        (self.dossier / nom).parent.mkdir(exist_ok=True)
        (self.dossier / nom).write_bytes(b"{}")
        with patch.object(app.json, "loads") as decoder, self.assertRaises(ValueError):
            app.lire_agregats(self.dossier)
        decoder.assert_not_called()

    def test_les_scenarios_sont_fermes(self):
        self.assertIn("1 sur 3", app.scenario("cite"))
        self.assertIn("3 sur 3", app.scenario("non_cite"))
        self.assertNotIn("<ol>", app.scenario("manquant"))
        self.assertIn("données insuffisantes", app.scenario("manquant"))
        with self.assertRaises(ValueError):
            app.scenario("inconnu")

    def test_livraison_alteree_non_ecrasee(self):
        with patch.object(app, "DOSSIER", self.dossier):
            sortie = app.livrer()
            self.assertEqual(sortie, app.livrer())
            page = app.ROOT / sortie["dossier"] / "index.html"
            page.write_bytes(b"altere")
            with self.assertRaises(ValueError):
                app.livrer()
            self.assertEqual(page.read_bytes(), b"altere")
