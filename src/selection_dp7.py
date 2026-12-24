"""Effet descriptif des masques DP7 sur les origines complètes."""

import hashlib
import json
from pathlib import Path

import numpy as np

from src import validation_interne_dp7 as base
from src.robustesse_gain_dp7 import prediction, bilan
from src.reponse_lignees import missing

PLAN = "docs/plans/SELECTION-DP7.md"
SHA = "ba8ca525901ae3b19ab555309269dfc80e73c83182f84ad7277af2d3744f6c30"


def extremes(v):
    return [float(v.min()), float(v.max())]


def redistribution(y, a, b, groupes):
    groupes = np.asarray(groupes)
    if (y.ndim != 2 or not y.size or y.shape != a.shape or y.shape != b.shape
            or groupes.shape != (len(y),) or not np.isfinite(a).all()
            or not np.isfinite(b).all() or np.isinf(y).any()):
        return missing("panel ou prédictions incomplets")
    obs = np.isfinite(y)
    completes = obs.all(axis=1)
    if not obs.any(axis=1).all() or not completes.any() or completes.all():
        return missing("couverture incompatible")
    d = np.abs(a - y) - np.abs(b - y)
    # La moyenne entre receveurs commute avec la moyenne des sorties du masque.
    profil = d[completes].mean(axis=0)
    avant = float(profil.mean())
    apres = (obs @ profil) / obs.sum(axis=1)
    apres[completes] = avant
    deplacement = apres - avant
    par_origine = np.nanmean(d, axis=1)
    distance = np.abs(a - b)
    details = []
    for g in np.unique(groupes):
        lignes = groupes == g
        details.append(dict(n=int(lignes.sum()), absence=float((~obs[lignes]).mean()),
                            deplacement=float(deplacement[lignes].mean())))
    return dict(avant=avant, apres=float(apres.mean()), deplacement=float(deplacement.mean()),
                extremes=extremes(deplacement),
                inversions=int((apres >= 0).sum()) if avant < 0 else None,
                absence_origine=extremes((~obs).mean(axis=1)),
                absence_sortie=extremes((~obs).mean(axis=0)),
                completes=int(completes.sum()), incompletes=int((~completes).sum()),
                delta_incompletes=float(par_origine[~completes].mean()),
                distance_presents=float(distance[obs].mean()),
                distance_absents=float(distance[~obs].mean()), groupes=details)


def execution(data):
    if not base.autorise(PLAN, SHA):
        return missing("plan absent ou modifié")
    entrees = base.charger_dp7(data)
    if isinstance(entrees, dict):
        return entrees
    x, triplets, groupes, _ = entrees
    y = base.medianes(triplets)
    groupes = np.asarray(groupes)
    if y.shape != (284, 4139) or np.isfinite(y).all(axis=1).sum() != 89:
        return missing("panel inattendu")
    a, b = np.empty_like(y), np.empty_like(y)
    for g in np.unique(groupes):
        test = groupes == g
        u, v = base.standardiser(x[~test], x[test])
        p = u.shape[1]
        poids = np.linalg.solve(u @ u.T / p + 10 * np.eye(len(u)), (v @ u.T / p).T).T
        a[test], b[test] = prediction(y[~test], poids)
    ref = bilan(y, a, b, groupes)
    if ref["statut"] != "descriptif" or not np.allclose(
            [ref["forte"], ref["mediane"]], [0.4466493139731756, 0.45066674601151263],
            rtol=0, atol=1e-8):
        return missing("référence non reproduite")
    return redistribution(y, a, b, groupes)


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "selection-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "deplacement" in rapport:
        rapport.update(plan=SHA, revision=base.revision(), numpy=np.__version__,
                       code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        with sortie.open("x", encoding="utf8") as f:
            json.dump(rapport, f, ensure_ascii=False, allow_nan=False, indent=2)
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
