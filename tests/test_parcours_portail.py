import unittest
from unittest.mock import patch

from src import parcours_portail as parcours
from src.livraison import page, scenario


class ParcoursTests(unittest.TestCase):
    def test_le_rang_ne_fuit_pas_dans_les_scores(self):
        a, b = parcours.executer("cite"), parcours.executer("non_cite")
        self.assertEqual(a["m2"]["ordre"][0], "DEMO:C")
        self.assertEqual(b["m2"]["ordre"][2], "DEMO:C")
        self.assertEqual(a["m3"], b["m3"])
        self.assertEqual(a["m4"]["statut"], "appel documenté")
        self.assertEqual(a["statut"], "exemple complet")

    def test_profil_seul_inverse_la_preference(self):
        a, b = parcours.executer("cite"), parcours.executer("profil_inverse")
        for cle in ("m1", "m2", "m4"):
            self.assertEqual(a[cle], b[cle])
        self.assertEqual(a["m3"]["reference"], b["m3"]["reference"])
        self.assertEqual(a["m3"]["par_origine"]["r"][0][0], "DEMO:C")
        self.assertEqual(b["m3"]["par_origine"]["r"][0][0], "DEMO:A")

    def test_branche_incomplete(self):
        with patch.object(parcours, "transfert") as modele:
            a = parcours.executer("sans_profil")
            modele.assert_not_called()
        b = parcours.executer("sans_appel")
        for r, cle in ((a, "m3"), (b, "m4")):
            self.assertEqual(r["statut"], "données insuffisantes")
            self.assertEqual(r[cle]["statut"], r["statut"])
        self.assertEqual(a["m4"]["statut"], "appel documenté")
        self.assertEqual(b["m3"]["statut"], "exploratoire")
        self.assertNotIn("<table>", scenario("sans_profil"))
        self.assertNotIn("Un seul appel", scenario("sans_appel"))

    def test_arret_amont(self):
        with (patch.object(parcours, "rank_combined") as classement,
              patch.object(parcours, "transfert") as transfert,
              patch.object(parcours, "controle_appel") as appel):
            r = parcours.executer("manquant")
            for fonction in (classement, transfert, appel):
                fonction.assert_not_called()
        for k in ("m1", "m2", "m3", "m4"):
            self.assertEqual(r[k]["statut"], "données insuffisantes")

    def test_cas_fermes_et_affichage(self):
        with self.assertRaises(ValueError):
            parcours.executer("libre")
        html = page().decode()
        self.assertEqual(html.count('name="cas"'), len(parcours.CAS))
        for mode in parcours.CAS:
            self.assertIn(scenario(mode), html)
        self.assertNotIn("FICTIF-1", html)
