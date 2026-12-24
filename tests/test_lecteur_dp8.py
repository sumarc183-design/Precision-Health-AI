import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src import lecteur_dp8 as lecteur
from src import validation_dp8 as v
from src.controles_hts import MESURE, POSITIF, VEHICULE


def ligne(n):
    return dict(modele=n, origine=[n], pool="g" + n, profil="p" + n, condition="c" + n)


def fictif():
    plaques, valeurs = {}, {}
    for i in range(3):
        p = str(i)
        plaques[p] = {MESURE: ["s" + p]}
        valeurs["s" + p] = 8
        for role, centre in ((POSITIF, 2), (VEHICULE, 16)):
            cols = [f"{role}{p}_{j}" for j in range(32)]
            plaques[p][role] = cols
            valeurs.update({c: centre + j % 3 - 1 for j, c in enumerate(cols)})
    plan = ((plaques, {}), {"support": list(plaques)}, {"s": ("s0", "s1", "s2")}, "")
    axes = (["a", "b"], ["s"], ["g1", "g2"])
    cols = list(reversed(valeurs))
    lignes = ["," + ",".join(cols)]
    for nom in ("b", "hors", "a"):
        d = dict(valeurs)
        if nom == "b":
            d.update(s0=0, s1=16, s2=16)
        lignes.append(nom + "," + ",".join(str(d[c]) for c in cols))
    brut = ("\n".join(lignes) + "\n").encode()
    return axes, plan, brut, hashlib.sha256(brut).hexdigest()


class TestLecteur(unittest.TestCase):
    def test_refus_chevauchement(self):
        for cle in ("modele", "pool", "profil", "condition", "origine"):
            a, b = ligne("a"), ligne("b")
            if cle == "origine":
                a[cle].append("parent")
                b[cle].append("parent")
            else:
                b[cle] = a[cle]
            with self.subTest(cle=cle), self.assertRaises(ValueError):
                lecteur.separation([a], [b])

    def test_ordre_et_controles_locaux(self):
        axes, plan, brut, sha = fictif()
        _, y = lecteur._reponses(io.BytesIO(brut), sha, axes, plan)
        np.testing.assert_allclose(y[0], [[-1., -1., -1.]])
        np.testing.assert_allclose(y[1], [[np.nan, 0., 0.]])
        with self.assertRaises(ValueError):
            lecteur._reponses(io.BytesIO(brut + b"!"), sha, axes, plan)
        axes[0].reverse()
        with self.assertRaises(ValueError):
            lecteur._reponses(io.BytesIO(brut), sha, axes, plan)

    def test_aucun_acces_matrice_sans_engagement(self):
        axes = ([str(i) for i in range(265)], [str(i) for i in range(4139)],
                [str(i % 11) for i in range(265)])
        with patch.object(lecteur, "metadonnees", return_value=(axes, None, {})), \
                patch.object(v, "manifeste_commite", side_effect=ValueError), \
                patch.object(Path, "open") as ouvrir:
            self.assertEqual(lecteur.valider_reserve()["statut"], "données insuffisantes")
            ouvrir.assert_not_called()

    def test_lecture_apres_verrou_uniquement(self):
        axes, plan, brut, sha = fictif()
        with tempfile.TemporaryDirectory(dir=v.base.RACINE) as tmp:
            d = Path(tmp) / "fictif"
            sceau = v.sceller(d, axes, {b: np.zeros((2, 1)) for b in v.BRAS})

            def lire():
                self.assertTrue((d / "passage.lock").exists())
                return lecteur._reponses(io.BytesIO(brut), sha, axes, plan)

            r = v.passage(d, axes, sceau, lire)
            self.assertEqual(r["mae"]["forte"], 0.5)
            self.assertEqual(r["couverture"]["absents"], 0)
            self.assertEqual(r["statut"], "gain non établi")
