"""Validation inter-lots sur matrices alignées. Aucun accès aux sources réelles."""

import hashlib
import io
import json
import os
import platform
import subprocess

import numpy as np

from src import validation_interne_dp7 as base
from src.reponse_lignees import missing
from src.robustesse_gain_dp7 import bornes, prediction

BRAS = ("forte", "mediane", "moyenne", "voisin")


def prevoir(x, z, y):
    """x et y proviennent de l'apprentissage, z contient uniquement les profils réservés."""
    if (any(m.ndim != 2 or not m.size for m in (x, z, y))
            or len(x) != len(y) or x.shape[1] != z.shape[1]
            or not np.isfinite(x).all() or not np.isfinite(z).all()
            or np.isinf(y).any() or not np.isfinite(y).any(axis=0).all()
            or not np.isfinite(y).any(axis=1).all()):
        raise ValueError("Apprentissage ou profils incomplets.")
    u, v = base.standardiser(x, z)
    p = u.shape[1]
    poids = np.linalg.solve(u @ u.T / p + 10 * np.eye(len(u)), (v @ u.T / p).T).T
    forte, mediane = prediction(y, poids)
    moyenne = np.nanmean(y, axis=0)
    valeurs = np.where(np.isfinite(y), y, moyenne)
    voisin = np.empty_like(forte)
    # Soustraire avant division évite de rompre une égalité par le centrage.
    ecart = x.std(axis=0)
    garder = ecart > 0
    actifs = x[:, garder]
    for i, ligne in enumerate(z[:, garder]):
        distances = np.sum(((actifs - ligne) / ecart[garder]) ** 2, axis=1)
        voisin[i] = valeurs[distances == distances.min()].mean(axis=0)
    return dict(forte=forte, mediane=mediane,
                moyenne=np.broadcast_to(moyenne, forte.shape), voisin=voisin)


def intervalle(delta, groupes):
    """Rééchantillonner des groupes entiers, à poids égal par origine tirée."""
    noms, inverse = np.unique(groupes, return_inverse=True)
    sommes = np.bincount(inverse, weights=delta)
    tailles = np.bincount(inverse)
    tirages = np.random.default_rng(24122026).integers(len(noms), size=(10000, len(noms)))
    sim = sommes[tirages].sum(axis=1) / tailles[tirages].sum(axis=1)
    return np.quantile(sim, [0.025, 0.975], method="linear").tolist()


def evaluer(pred, y, groupes):
    obs = np.isfinite(y)
    groupes = np.asarray(groupes)
    if (y.ndim != 2 or not y.size or np.isinf(y).any() or groupes.shape != (len(y),)
            or len(np.unique(groupes)) < 2):
        return missing("panel ou groupes invalides")
    taux = obs.mean(axis=1)
    couverture = dict(par_groupe=[float(taux[groupes == g].mean()) for g in np.unique(groupes)],
                      minimum=float(taux.min()), maximum=float(taux.max()),
                      sans_cible=int((taux == 0).sum()), absents=int((~obs).sum()))
    if couverture["sans_cible"]:
        return dict(missing("origine sans cible"), couverture=couverture)
    erreurs = {b: np.where(obs, np.abs(pred[b] - y), 0).sum(axis=1) / obs.sum(axis=1)
               for b in BRAS}
    ecarts = {b: erreurs["forte"] - erreurs[b] for b in BRAS[1:]}
    ic = intervalle(ecarts["mediane"], groupes)
    limites = bornes(y, pred["forte"], pred["mediane"])
    signal = ic[1] < 0 and all(d.mean() < 0 for d in ecarts.values())
    return dict(statut="signal de transfert" if signal else "gain non établi",
                couverture=couverture, mae={b: float(e.mean()) for b, e in erreurs.items()},
                ecarts={b: float(d.mean()) for b, d in ecarts.items()},
                intervalle=ic, bornes=limites)


def _axe(axes):
    if len(axes) != 3:
        raise ValueError("Trois axes requis.")
    origines, sorties, groupes = axes
    if (not len(origines) or not len(sorties) or len(origines) != len(groupes)
            or any(not isinstance(s, str) or not s.strip() for axe in axes for s in axe)
            or len(set(origines)) != len(origines) or len(set(sorties)) != len(sorties)
            or len(set(groupes)) < 2):
        raise ValueError("Axes incomplets ou ambigus.")
    brut = json.dumps(axes, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(brut).hexdigest()


def _octets(matrice, forme):
    if (matrice.shape != forme or matrice.dtype.kind != "f"
            or not np.isfinite(matrice).all()):
        raise ValueError("Prédiction incomplète.")
    flux = io.BytesIO()
    np.save(flux, np.ascontiguousarray(matrice, dtype="<f8"), allow_pickle=False)
    return flux.getvalue()


def _ecrire(fichier, contenu):
    with fichier.open("xb") as f:
        f.write(contenu)
        f.flush()
        os.fsync(f.fileno())


def sceller(dossier, axes, pred):
    """Créer un répertoire neuf et retourner les empreintes à conserver séparément."""
    if set(pred) != set(BRAS):
        raise ValueError("Quatre bras requis.")
    manifeste = {"axes": _axe(axes)}
    forme = (len(axes[0]), len(axes[1]))
    fichiers = {b: _octets(pred[b], forme) for b in BRAS}
    dossier.mkdir()
    for b, contenu in fichiers.items():
        _ecrire(dossier / (b + ".npy"), contenu)
        manifeste[b] = hashlib.sha256(contenu).hexdigest()
    return manifeste


def verifier(dossier, axes, manifeste):
    if set(manifeste) != {"axes", *BRAS} or manifeste["axes"] != _axe(axes):
        raise ValueError("Axes ou manifeste modifiés.")
    pred = {}
    for b in BRAS:
        contenu = (dossier / (b + ".npy")).read_bytes()
        if hashlib.sha256(contenu).hexdigest() != manifeste[b]:
            raise ValueError("Prédiction modifiée.")
        m = np.load(io.BytesIO(contenu), allow_pickle=False)
        if _octets(m, (len(axes[0]), len(axes[1]))) != contenu:
            raise ValueError("Format de prédiction inattendu.")
        pred[b] = m
    return pred


def passage(dossier, axes, manifeste, lire_cibles):
    """Le lecteur différé renvoie les axes et les triplets après contrôle local."""
    verrou = dossier / "passage.lock"
    rapport = dossier / "rapport.json"
    if verrou.exists() or rapport.exists():
        return missing("passage déjà engagé")
    try:
        pred = verifier(dossier, axes, manifeste)
    except (ValueError, FileNotFoundError):
        return missing("prédictions ou axes non vérifiés")
    try:
        _ecrire(verrou, json.dumps(manifeste, sort_keys=True).encode())
    except FileExistsError:
        return missing("passage déjà engagé")
    try:
        axes_lus, triplets = lire_cibles()
        if (_axe(axes_lus) != manifeste["axes"]
                or triplets.shape != (*pred["forte"].shape, 3)
                or triplets.dtype.kind != "f" or np.isinf(triplets).any()):
            resultat = missing("axes ou répétitions invalides")
        else:
            with np.errstate(over="raise", invalid="raise"):
                resultat = evaluer(pred, base.medianes(triplets), axes_lus[2])
    except (OSError, ValueError, FloatingPointError):
        resultat = missing("lecture ou calcul impossible")
    _ecrire(rapport, json.dumps(resultat, ensure_ascii=False, allow_nan=False).encode())
    return resultat


PLAN = "docs/plans/VALIDATION-DP8.md"
MANIFESTE = "docs/plans/EMPREINTES-DP8.json"
DEPENDANCES = (
    PLAN, "docs/plans/VALIDATION-INTERNE-DP7.md", "docs/plans/QUALITE-HTS.md", "docs/plans/LISTES-PRISM.md",
    "docs/plans/COMPARAISON-MODELES-DP7.md", "docs/plans/ROBUSTESSE-GAIN-DP7.md",
    "src/preparer_dp8.py", "tests/test_preparer_dp8.py",
    "src/validation_dp8.py", "src/lecteur_dp8.py", "src/validation_interne_dp7.py",
    "src/robustesse_gain_dp7.py", "src/sensibilite_dp7.py", "src/absences_dp7.py",
    "src/controle_dp7.py", "src/axes_matrices_prism.py", "src/listes_prism.py",
    "src/origines_prism.py", "src/recouvrement_prism.py", "src/separation_prism.py",
    "src/controles_hts.py", "src/qualite_hts.py", "src/pretraitement_prism.py",
    "src/reponse_lignees.py", "tests/test_validation_dp8.py", "tests/test_lecteur_dp8.py",
)


def _versionnee(revision, chemin):
    resultat = subprocess.run(["git", "show", f"{revision}:{chemin}"],
                              cwd=base.RACINE, capture_output=True)
    if resultat.returncode or (base.RACINE / chemin).read_bytes() != resultat.stdout:
        raise ValueError("Fichier absent du commit ou modifié.")
    return resultat.stdout


def engagement(revision):
    """Même contrôle des fichiers avant la préparation et avant le passage."""
    if not revision:
        raise ValueError("Protocoles non vérifiés.")
    empreintes = {p: hashlib.sha256(_versionnee(revision, p)).hexdigest() for p in DEPENDANCES}
    return dict(dependances=empreintes, numpy=np.__version__, python=platform.python_version())


def manifeste_commite():
    revision = base.revision()
    attendu = engagement(revision)
    document = json.loads(_versionnee(revision, MANIFESTE))
    if (not isinstance(document, dict) or any(document.get(k) != v for k, v in attendu.items())
            or not isinstance(document.get("predictions"), dict)):
        raise ValueError("Engagement incomplet.")
    return document["predictions"]


def passage_reserve(axes, lire_cibles):
    """Point d'entrée réservé au lecteur validé, sans lecteur par défaut."""
    if len(axes) != 3 or tuple(map(len, axes)) != (265, 4139, 265):
        return missing("dimensions réservées incorrectes")
    try:
        manifeste = manifeste_commite()
    except (ValueError, OSError, subprocess.CalledProcessError):
        return missing("engagement Git non vérifié")
    return passage(base.RACINE / "data" / "controle-depmap" / "validation-dp8",
                   axes, manifeste, lire_cibles)
