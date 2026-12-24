import hashlib
import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

from src import validation_dp8 as v


class ValidationDP8(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=v.base.RACINE)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name) / "fictif"
        self.axes = (["o1", "o2", "o3"], ["s1", "s2"], ["a", "a", "b"])
        self.pred = {b: np.full((3, 2), float(i)) for i, b in enumerate(v.BRAS)}
        self.sceau = v.sceller(self.d, self.axes, self.pred)
        self.y = np.zeros((3, 2, 3))

    def lancer(self, lecteur):
        return v.passage(self.d, self.axes, self.sceau, lecteur)

    def test_modeles_et_voisins_ex_aequo(self):
        x = np.array([[-1., 1], [1., 1], [4., 1]])
        z = np.array([[0., 120.]])
        y = np.array([[1., 4], [3., np.nan], [8., 2]])
        pred = v.prevoir(x, z, y)
        np.testing.assert_allclose(pred["voisin"], [[2., 3.5]])
        np.testing.assert_allclose(pred["moyenne"], [[4., 3.]])
        np.testing.assert_allclose(pred["mediane"], [[3., 3.]])
        np.testing.assert_allclose(pred["forte"], v.prevoir(x, z * 2, y)["forte"])
        y[:, 1] = np.nan
        with self.assertRaises(ValueError):
            v.prevoir(x, z, y)

    def test_verrou_avant_lecture_et_rapport(self):
        def lire():
            self.assertTrue((self.d / "passage.lock").exists())
            return self.axes, self.y
        r = self.lancer(lire)
        self.assertEqual(r["statut"], "signal de transfert")
        self.assertEqual(r["intervalle"], [-1., -1.])
        self.assertEqual(r, json.loads((self.d / "rapport.json").read_bytes()))
        lecteur = Mock()
        self.assertEqual(self.lancer(lecteur)["statut"], "données insuffisantes")
        lecteur.assert_not_called()

    def test_alteration_ou_permutation_avant_verrou(self):
        lecteur = Mock()
        self.axes[0].reverse()
        self.assertIn("motif", self.lancer(lecteur))
        self.axes[0].reverse()
        with (self.d / "voisin.npy").open("ab") as f:
            f.write(b"x")
        self.assertIn("motif", self.lancer(lecteur))
        lecteur.assert_not_called()
        self.assertFalse((self.d / "passage.lock").exists())

    def test_interruption_ne_libere_pas_le_verrou(self):
        lecteur = Mock(side_effect=KeyboardInterrupt)
        with self.assertRaises(KeyboardInterrupt):
            self.lancer(lecteur)
        self.assertEqual(self.lancer(lecteur)["motif"], "passage déjà engagé")
        lecteur.assert_called_once()

    def test_course_apres_verification(self):
        barriere = threading.Barrier(2)
        original = v.verifier

        def ensemble(*args):
            resultat = original(*args)
            barriere.wait(timeout=5)
            return resultat

        lire = Mock(return_value=(self.axes, self.y))
        with patch.object(v, "verifier", ensemble), ThreadPoolExecutor(2) as pool:
            resultats = list(pool.map(self.lancer, [lire, lire]))
        lire.assert_called_once()
        self.assertCountEqual([r["statut"] for r in resultats],
                              ["signal de transfert", "données insuffisantes"])

    def test_ordre_cibles_incorrect_consomme_passage(self):
        axes = (self.axes[0], ["s2", "s1"], self.axes[2])
        r = self.lancer(lambda: (axes, self.y))
        self.assertEqual(r["statut"], "données insuffisantes")
        self.assertTrue((self.d / "passage.lock").exists())

    def test_origine_sans_cible(self):
        self.y[1, :, :2] = np.nan
        r = self.lancer(lambda: (self.axes, self.y))
        self.assertEqual(r["couverture"]["sans_cible"], 1)
        self.assertNotIn("mae", r)

    def test_ponderation_et_bornes(self):
        self.y[0, 0, :] = 1
        self.y[0, 1, :2] = np.nan
        r = self.lancer(lambda: (self.axes, self.y))
        self.assertAlmostEqual(r["ecarts"]["mediane"], -1 / 3)
        self.assertEqual(r["couverture"]["par_groupe"], [0.75, 1.])
        self.assertEqual(r["bornes"]["absents"], 1)
        self.assertEqual(r["statut"], "gain non établi")

    def test_aucun_ecrasement_ou_nan(self):
        with self.assertRaises(FileExistsError):
            v.sceller(self.d, self.axes, self.pred)
        self.pred["forte"][0, 0] = np.nan
        with self.assertRaises(ValueError):
            v.sceller(self.d.parent / "invalide", self.axes, self.pred)

    def test_engagement_git_manquant_interdit_la_lecture(self):
        lire = Mock()
        axes = (["o"] * 265, ["s"] * 4139, ["g"] * 265)
        with patch.object(v.base, "revision", return_value="fictif"), patch.object(
                v, "_versionnee", side_effect=ValueError):
            self.assertIn("motif", v.passage_reserve(axes, lire))
            self.assertIn("motif", v.passage_reserve(self.axes, lire))
        lire.assert_not_called()

    def test_version_git_et_dependances(self):
        fichiers = {p: p.encode() for p in v.DEPENDANCES}
        doc = dict(numpy=np.__version__, python=v.platform.python_version(),
                   predictions=self.sceau, dependances={
            p: hashlib.sha256(brut).hexdigest() for p, brut in fichiers.items()})
        fichiers[v.MANIFESTE] = json.dumps(doc).encode()
        with patch.object(v.base, "revision", return_value="fictif"), patch.object(
                v, "_versionnee", side_effect=lambda rev, nom: fichiers[nom]):
            self.assertEqual(v.manifeste_commite(), self.sceau)
            fichiers[v.PLAN] += b"!"
            with self.assertRaises(ValueError):
                v.manifeste_commite()

    def test_bootstrap_pondere_les_origines(self):
        delta = np.array([0., 0., 3., 1., 1., 1., 1.])
        groupes = np.array([0, 0, 1, 2, 2, 2, 2])
        tirages = np.random.default_rng(24122026).integers(3, size=(10000, 3))
        blocs = [delta[groupes == i] for i in range(3)]
        brut = [np.concatenate([blocs[i] for i in t]).mean() for t in tirages]
        np.testing.assert_allclose(v.intervalle(delta, groupes), np.quantile(brut, [.025, .975]))
