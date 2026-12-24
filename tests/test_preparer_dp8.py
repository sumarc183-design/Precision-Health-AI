import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src import preparer_dp8 as p
from src import validation_dp8 as v


class TestProfils(unittest.TestCase):
    def lire(self, brut, train, reserve, largeur=2):
        return p.profils(io.BytesIO(brut), hashlib.sha256(brut).hexdigest(),
                         train, reserve, largeur)

    def test_ordre_origines_et_colonnes(self):
        brut = b",z,a\nc,9,10\nb,3,4\nhors,x,x\na,1,2\nd,7,8\n"
        x, z = self.lire(brut, ["a", "b"], ["d", "c"])
        np.testing.assert_equal(x, [[1, 2], [3, 4]])
        np.testing.assert_equal(z, [[7, 8], [9, 10]])

    def test_aucun_profil_impute(self):
        for fin in (b"", b"b,3,\n", b"b,NaN,4\n", b"b,inf,4\n", b"b,1,2\nb,3,4\n"):
            with self.subTest(fin=fin), self.assertRaises(ValueError):
                self.lire(b",x,y\na,1,2\n" + fin, ["a"], ["b"])

    def test_refus_empreinte_partage_et_largeur(self):
        brut = b",x,y\na,1,2\nb,3,4\n"
        with self.assertRaises(ValueError):
            p.profils(io.BytesIO(brut), "0" * 64, ["a"], ["b"], 2)
        with self.assertRaises(ValueError):
            self.lire(brut, ["a"], ["a"])
        with self.assertRaises(ValueError):
            self.lire(brut, ["a"], ["b"], 3)


    def test_raccordement_des_deux_lots_sans_cibles_reservees(self):
        brut = b",z,a\nd,4,0\nb,2,1\nc,3,7\na,1,8\n"
        axes = (["c", "d"], ["s", "t"], ["g1", "g2"])
        plan = (None, None, {"s": (), "t": ()})
        reps = np.array([[[1., 3., 2.], [1., np.nan, 3.]],
                         [[3., 4., 5.], [5., 6., 7.]]])
        with tempfile.TemporaryDirectory(dir=v.base.RACINE) as tmp:
            data = Path(tmp)
            (data / "matrices-prism").mkdir()
            nom = p.controle.axes.ARN
            (data / "matrices-prism" / nom).write_bytes(brut)
            with (patch.multiple(p, FORME_DP7=(2, 2), COUPLES_DP7=4, VARIABLES_ARN=2),
                  patch.object(p.base, "autorise", return_value=True),
                  patch.object(p, "metadonnees", return_value=(axes, plan, {})),
                  patch.object(p.controle, "selection", return_value=({"b", "a"}, plan)),
                  patch.object(p.base, "charger", return_value=(reps, {}, plan)),
                  patch.object(p.base, "triplets", return_value=(reps, None, None)),
                  patch.dict(p.controle.axes.EMPREINTES, {nom: hashlib.sha256(brut).hexdigest()})):
                _, x, z, y = p.entrees(data)
                np.testing.assert_equal(x, [[1, 8], [2, 1]])
                np.testing.assert_equal(z, [[3, 7], [4, 0]])
                np.testing.assert_equal(y, [[2, 2], [4, 6]])
                axes[1].reverse()
                with self.assertRaises(ValueError):
                    p.entrees(data)


class TestPreparation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=v.base.RACINE)
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.dossier = self.racine / "data" / "controle-depmap" / "validation-dp8"
        self.manifeste = self.racine / v.MANIFESTE
        self.dossier.parent.mkdir(parents=True)
        self.manifeste.parent.mkdir(parents=True)
        self.axes = (["c", "d"], ["s", "t"], ["g1", "g2"])
        self.x = np.array([[-1., 1], [1., 1], [4., 1]])
        self.z = np.array([[0., 2], [2., 4]])
        self.y = np.array([[1., 4], [3., np.nan], [8., 2]])
        self.git = {nom: nom.encode() for nom in v.DEPENDANCES}
        for simul in (patch.object(p.controle, "RACINE", self.racine),
                      patch.object(p.base, "revision", return_value="version"),
                      patch.object(v, "_versionnee", side_effect=lambda rev, nom: self.git[nom])):
            simul.start()
            self.addCleanup(simul.stop)
        entree = patch.object(p, "entrees", return_value=(self.axes, self.x, self.z, self.y))
        self.entrees = entree.start()
        self.addCleanup(entree.stop)

    def test_scellement_relecture_et_non_ecrasement(self):
        with patch.object(v, "passage_reserve") as passage:
            self.assertEqual(p.preparer()["statut"], "prédictions scellées")
            passage.assert_not_called()
        self.git[v.MANIFESTE] = self.manifeste.read_bytes()
        doc = json.loads(self.git[v.MANIFESTE])
        self.assertEqual(doc["revision_preparation"], "version")
        self.assertEqual(set(doc["predictions"]), {"axes", *v.BRAS})
        valeurs = v.verifier(self.dossier, self.axes, v.manifeste_commite())
        for nom, attendu in v.prevoir(self.x, self.z, self.y).items():
            np.testing.assert_array_equal(valeurs[nom], attendu)
        self.assertFalse((self.dossier / "passage.lock").exists())
        self.assertEqual(p.preparer()["statut"], "données insuffisantes")
        self.entrees.assert_called_once()
        self.assertEqual(self.manifeste.read_bytes(), self.git[v.MANIFESTE])

    def test_plan_absent_avant_lecture(self):
        with patch.object(v, "_versionnee", side_effect=ValueError):
            self.assertEqual(p.preparer()["statut"], "données insuffisantes")
        self.entrees.assert_not_called()

    def test_changement_de_revision_ou_de_fichier(self):
        with patch.object(p.base, "revision", side_effect=["avant", "après"]):
            self.assertIn("modifié", p.preparer()["motif"])
        initial = self.entrees.return_value

        def modifier(data):
            self.git[v.PLAN] += b"!"
            return initial

        self.entrees.side_effect = modifier
        self.assertIn("modifié", p.preparer()["motif"])
        self.assertFalse(self.dossier.exists())
        self.assertFalse(self.manifeste.exists())

    def test_interruption_apres_ecriture_bloque_la_reprise(self):
        with patch.object(v, "verifier", side_effect=ValueError):
            self.assertEqual(p.preparer()["statut"], "données insuffisantes")
        self.assertFalse(self.manifeste.exists())
        self.assertEqual(p.preparer()["motif"], "préparation déjà engagée")
        self.entrees.assert_called_once()
