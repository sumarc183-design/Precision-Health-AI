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
        self.assertEqual(manifeste["version"], 2)
        self.assertEqual(manifeste["licence_sha256"],
                         app.empreinte((app.ROOT / "LICENSE").read_bytes()))
        self.assertEqual(sorted(manifeste["code_sha256"]), sorted(app.CODE))
        for nom, digest in manifeste["code_sha256"].items():
            self.assertEqual(digest, app.empreinte((app.ROOT / nom).read_bytes()))
        self.assertIn(b"default-src 'none'", page)
        self.assertIn("les rapports agrégés ne sont pas inclus", page.decode())
        for interdit in (b"<script", b"<form", b"https:", b"http:", b"file:", b"data/"):
            self.assertNotIn(interdit, page)

    def test_revision_suit_le_contenu_du_code(self):
        """Un fichier modifié change la révision inscrite au manifeste."""
        avant = app.revision_du_code()
        with patch.object(app, "CODE", ("LICENSE",)):
            autre = app.revision_du_code()
        self.assertEqual(sorted(autre), ["LICENSE"])
        self.assertNotEqual(set(autre.values()), set(avant.values()))

    def rapport_dix(self):
        return {"statut": "développement DP7", "origines": 284, "groupes": 12,
                "precision": {"frequence": .45, "appartenance": .40, "mediane": .24,
                              "amplitude": .21, "echange": .32},
                "delta": -.05, "panel_complet": {"bornes": [-.09, .04]},
                "texte": "NE_PAS_INCLURE"}

    def test_precision_incoherente_refusee(self):
        for modification in ({"delta": .05}, {"origines": 283}, {"precision": {}},
                             {"panel_complet": {"bornes": [.1, -.1]}},
                             {"panel_complet": {"bornes": [float("nan"), .1]}}):
            with self.subTest(modification=modification), self.assertRaises(ValueError):
                app.liste_courte(self.rapport_dix() | modification)

    def test_seuls_les_indicateurs_prevus_sont_rendus(self):
        bilan = {b: {"mae": 0.5} for b in app.BRAS}
        bilan["forte"]["mae"] = 0.49
        rapports = [
            {"statut": "données insuffisantes", "motif": "origine sans cible",
             "couverture": {"sans_cible": 2, "absents": 154709}},
            {"bilan": bilan, "libre": "TEXTE_INTERDIT"},
            {"accords": dict.fromkeys(app.BRAS, 0.5), "groupes_ameliores": 0},
            {"bornes": {"absents": 10, "inferieure": -0.5, "superieure": 0.5}},
            self.rapport_dix(),
        ]
        page = app.page(rapports).decode()
        self.assertNotIn("TEXTE_INTERDIT", page)
        self.assertNotIn("NE_PAS_INCLURE", page)
        self.assertIn("45,00 %", page)
        self.assertIn("-5,000 point", page)
        self.assertIn("-9,000 à 4,000 points", page)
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

    def test_element_supplementaire_signale_et_conserve(self):
        with patch.object(app, "DOSSIER", self.dossier):
            sortie = app.livrer()
            extra = app.ROOT / sortie["dossier"] / "extra.txt"
            extra.write_bytes(b"fichier de l'utilisateur")
            with self.assertRaisesRegex(ValueError, "supplementaires : extra.txt"):
                app.livrer()
            bilan = app.verifier()
        self.assertEqual(bilan["statut"], "non conforme")
        self.assertEqual(bilan["supplementaires"], ["extra.txt"])
        self.assertEqual(extra.read_bytes(), b"fichier de l'utilisateur")

    def test_element_manquant_non_recree(self):
        with patch.object(app, "DOSSIER", self.dossier):
            sortie = app.livrer()
            page = app.ROOT / sortie["dossier"] / "index.html"
            page.unlink()
            with self.assertRaisesRegex(ValueError, "manquants : index.html"):
                app.livrer()
            self.assertEqual(app.verifier()["manquants"], ["index.html"])
        self.assertFalse(page.exists())

    def test_verification_sans_ecriture(self):
        with patch.object(app, "DOSSIER", self.dossier):
            self.assertEqual(app.verifier()["statut"], "absente")
            self.assertEqual(list(self.dossier.iterdir()), [])
            app.livrer()
            avant = sorted(p.name for p in self.dossier.rglob("*"))
            bilan = app.verifier()
            self.assertEqual(sorted(p.name for p in self.dossier.rglob("*")), avant)
        self.assertEqual(bilan["statut"], "conforme")
        self.assertEqual((bilan["manquants"], bilan["alteres"], bilan["supplementaires"]),
                         ([], [], []))

    def test_arret_en_cours_sans_version_partielle(self):
        class Coupure(dict):
            def items(self):
                yield next(iter(dict.items(self)))
                raise RuntimeError("coupure")

        reels = app.attendus
        with patch.object(app, "DOSSIER", self.dossier):
            with patch.object(app, "attendus", lambda brut: Coupure(reels(brut))), \
                    self.assertRaises(RuntimeError):
                app.livrer()
            self.assertEqual(list(self.dossier.iterdir()), [])
            sortie = app.livrer()
            self.assertEqual(app.verifier()["statut"], "conforme")
        self.assertEqual(len(list((app.ROOT / sortie["dossier"]).iterdir())), 4)

    def test_relance_concurrente_meme_version(self):
        with patch.object(app, "DOSSIER", self.dossier):
            sortie = app.livrer()
            cible = app.ROOT / sortie["dossier"]
            reel = Path.exists
            premier = []

            def exists(chemin):
                # Simule une seconde construction qui ne voit pas encore la première.
                if chemin == cible and not premier:
                    premier.append(chemin)
                    return False
                return reel(chemin)

            with patch.object(Path, "exists", exists):
                self.assertEqual(app.livrer(), sortie)
            self.assertEqual([p.name for p in self.dossier.iterdir()], [cible.name])
            self.assertEqual(app.verifier()["statut"], "conforme")
