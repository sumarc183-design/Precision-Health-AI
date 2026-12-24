"""Comparaison interne par groupes DP7. Aucune entrée numérique DP8."""

import hashlib
import json
from pathlib import Path

import numpy as np

from src.absences_dp7 import charger
from src.controle_dp7 import RACINE, axes, listes, revision
from src.reponse_lignees import missing
from src.sensibilite_dp7 import triplets

PROTOCOLE = "docs/plans/VALIDATION-INTERNE-DP7.md"
EMPREINTE = "256e279a3ab0f44346e8cf78124ee8f2af725429227fc5c1a4fd45a5a2b2a19c"
BRAS = ("regression", "moyenne", "voisin")


def medianes(y):
    """Deux ou trois répétitions, jamais d'imputation dans les cibles observées."""
    v = np.sort(y, axis=2)
    return np.where(np.isfinite(v[:, :, 2]), v[:, :, 1], v[:, :, :2].mean(axis=2))


def standardiser(x, z):
    centre, ecart = x.mean(axis=0), x.std(axis=0)
    garder = ecart > 0
    if not garder.any():
        raise ValueError("Aucune variable informative.")
    a = (x[:, garder] - centre[garder]) / ecart[garder]
    b = (z[:, garder] - centre[garder]) / ecart[garder]
    return a, b


def poids(x, z):
    a, b = standardiser(x, z)
    gram = a @ a.T
    croise = b @ a.T
    ridge = np.linalg.solve(gram + np.eye(len(a)), croise.T).T
    dist = np.array([np.sum((a - ligne) ** 2, axis=1) for ligne in b])
    proches = dist == dist.min(axis=1, keepdims=True)
    return ridge, proches / proches.sum(axis=1, keepdims=True)


def predire(train, coefficients):
    observables = np.isfinite(train)
    n = observables.sum(axis=0)
    moyenne = np.divide(np.nansum(train, axis=0), n, out=np.zeros(len(n)), where=n > 0)
    centre = np.where(observables, train - moyenne, 0)
    ridge, voisins = coefficients
    return (ridge @ centre + moyenne, np.broadcast_to(moyenne, (len(ridge), len(n))),
            voisins @ centre + moyenne), n > 0


def erreurs(train, coefficients, cible):
    predictions, disponibles = predire(train, coefficients)
    requis = np.isfinite(cible)
    if np.any(requis & ~disponibles) or not requis.any(axis=1).all():
        return None
    scores = np.array([np.where(requis, np.abs(p - cible), 0).sum(axis=1)
                       / requis.sum(axis=1) for p in predictions])
    return scores if np.isfinite(scores).all() else None


def rangs_bas(y):
    """Indices de suppression propres à l'apprentissage du pli."""
    indices = np.flatnonzero(np.isfinite(y))
    return indices[np.argsort(y.ravel()[indices], kind="stable")]


def synthese(essais):
    groupes = {}
    for ligne in essais:
        groupes.setdefault((ligne["mode"], ligne["taux"]), []).append(ligne)
    bilan = []
    for (mode, taux), lignes in groupes.items():
        echecs = sum(r["statut"] != "descriptif" for r in lignes)
        groupe = dict(mode=mode, taux=taux, essais=len(lignes), non_mesurables=echecs,
                      fragile=any(r["fragile"] for r in lignes))
        if not echecs:
            deltas = [r["delta"] for r in lignes]
            groupe.update(delta_moyen=float(np.mean(deltas)), delta_min=min(deltas),
                          delta_max=max(deltas), erreurs_moyennes={
                              b: float(np.mean([r["erreurs"][b] for r in lignes])) for b in BRAS})
        bilan.append(groupe)
    return bilan


def scenarios(x, y, groupes, plaques, graines=range(2312, 2322)):
    if (len(x) != len(y) or len(groupes) != len(x) or len(set(groupes)) < 2
            or not np.isfinite(x).all() or y.shape[1:] != plaques.shape):
        raise ValueError("Dimensions ou groupes invalides.")
    groupes = np.asarray(groupes)
    plis = []
    cible = medianes(y)
    couverture = np.isfinite(cible).sum(axis=1)
    if not couverture.all():
        return missing("origine sans référence")
    for g in np.unique(groupes):
        train, ecart = np.flatnonzero(groupes != g), np.flatnonzero(groupes == g)
        plis.append((train, ecart, poids(x[train], x[ecart])))

    def comparer(valeurs):
        scores = np.empty((3, len(x)))
        for train, ecart, coeff in plis:
            bloc = erreurs(valeurs[train], coeff, cible[ecart])
            if bloc is None:
                return None
            scores[:, ecart] = bloc
        return scores

    base = comparer(cible)
    if base is None or base[0].mean() <= 0:
        return missing("référence non mesurable ou erreur initiale nulle")
    rapports = []

    def ajouter(mode, taux, graine, scores):
        ligne = dict(mode=mode, taux=taux, graine=graine)
        if scores is None:
            ligne.update(statut="non mesurable", fragile=True)
        else:
            delta = float((scores[0] - base[0]).mean())
            augmentation = float(delta / base[0].mean())
            inverse = base[0].mean() < base[1].mean() and scores[0].mean() >= scores[1].mean()
            ligne.update(statut="descriptif", erreurs=dict(zip(BRAS, scores.mean(axis=1).tolist())),
                         delta=delta, hausse_relative=augmentation,
                         fragile=bool(augmentation > .05 or inverse))
        rapports.append(ligne)

    taux = (1, 5, 10)
    for mode in ("uniforme", "plaque"):
        for graine in graines:
            rng = np.random.default_rng(graine)
            if mode == "uniforme":
                rangs = rng.random(y.shape)
            else:
                rangs = rng.random((len(y), int(plaques.max()) + 1))[:, plaques]
            for t in taux:
                masque = np.where(rangs < t / 100, np.nan, y)
                ajouter(mode, t, graine, comparer(medianes(masque)))

    bas = {t: np.empty_like(base) for t in taux}
    for train, ecart, coeff in plis:
        subset = y[train].copy(order="C")
        ordre = rangs_bas(subset)
        for t in taux:
            subset.ravel()[ordre[:len(ordre) * t // 100]] = np.nan
            bloc = erreurs(medianes(subset), coeff, cible[ecart])
            if bloc is None:
                bas[t] = None
            elif bas[t] is not None:
                bas[t][:, ecart] = bloc
    for t in taux:
        ajouter("basses", t, None, bas[t])
    return {"statut": "développement DP7", "plis": len(plis),
            "couverture": couverture.tolist(), "reference": dict(zip(BRAS, base.mean(axis=1).tolist())),
            "references_non_battues": [b for i, b in enumerate(BRAS[1:], 1)
                                       if base[0].mean() >= base[i].mean()],
            "synthese": synthese(rapports), "essais": rapports}


def autorise(protocole=PROTOCOLE, empreinte=EMPREINTE):
    import subprocess
    commit = revision()
    if not commit:
        return False
    plan = subprocess.run(["git", "show", f"{commit}:{protocole}"], cwd=RACINE,
                          capture_output=True)
    return (plan.returncode == 0 and hashlib.sha256(plan.stdout).hexdigest() == empreinte
            and (RACINE / protocole).read_bytes() == plan.stdout)


def charger_dp7(data):
    if not autorise():
        return missing("protocole interne non commité ou modifié")
    brut = (data / "controle-depmap" / "liste-DP7.json").read_bytes()
    if hashlib.sha256(brut).hexdigest() != listes.LISTES["DP7"]:
        raise ValueError("Liste DP7 modifiée.")
    lots = {r["modele"]: r["pool"] for r in json.loads(brut)["lignes"]}
    ids = sorted(lots)
    if len(ids) != 284 or len(set(lots.values())) != 12:
        raise ValueError("Groupes inattendus.")
    y, plaques, _ = triplets(*charger(data))
    if np.isfinite(medianes(y)).sum() != 1054093:
        raise ValueError("Couverture inattendue.")
    from src.controle_dp7 import lignes
    with (data / "matrices-prism" / axes.ARN).open("rb") as f:
        profils = {m: list(v.values()) if v else [] for m, v in
                   lignes(f, axes.EMPREINTES[axes.ARN], set(ids))}
    if any(len(profils.get(m, [])) != 19193 for m in ids):
        return missing("profil incomplet")
    return (np.array([profils[m] for m in ids]), y, [lots[m] for m in ids], plaques)


def execution(data):
    entrees = charger_dp7(data)
    return entrees if isinstance(entrees, dict) else scenarios(*entrees)


if __name__ == "__main__":
    try:
        resultat = execution(RACINE / "data")
    except FileNotFoundError:
        resultat = missing("source absente")
    print(json.dumps(resultat, ensure_ascii=False, allow_nan=False))
