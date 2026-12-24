"""Bornes de l'écart de MAE et sensibilité à une perte sélective sur DP7."""

import json

import numpy as np

from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/ROBUSTESSE-GAIN-DP7.md"
SHA = "d732840031112100146c6821c21fe58d3ea810c34f677221cb30184ab1acae74"
TAUX = (0, 1, 5, 10)


def bornes(y, a, b):
    """Les matrices rectangulaires donnent le même poids total à chaque origine."""
    if (y.ndim != 2 or not y.size or y.shape != a.shape or y.shape != b.shape
            or np.isinf(y).any() or not np.isfinite(a).all() or not np.isfinite(b).all()):
        return missing("panel ou prédictions incomplets")
    obs = np.isfinite(y)
    somme = float((np.abs(a[obs] - y[obs]) - np.abs(b[obs] - y[obs])).sum())
    rayon = float(np.abs(a[~obs] - b[~obs]).sum())
    n = int((~obs).sum())
    return dict(absents=n, contribution_observee=somme / y.size,
                seuil_absents=-somme / n if n else None,
                inferieure=(somme - rayon) / y.size, superieure=(somme + rayon) / y.size)


def prediction(train, poids):
    ok = np.isfinite(train).any(axis=0)
    med = np.full(train.shape[1], np.nan)
    med[ok] = np.nanmedian(train[:, ok], axis=0)
    a = med + poids @ np.where(np.isfinite(train), train - med, 0)
    return a, np.broadcast_to(med, a.shape)


def bilan(y, a, b, groupes):
    obs = np.isfinite(y)
    if not obs.any(axis=1).all() or not (np.isfinite(a[obs]).all() and np.isfinite(b[obs]).all()):
        return dict(statut="non mesurable", fragile=True)
    ma, mb = (np.where(obs, np.abs(pred - y), 0).sum(axis=1) / obs.sum(axis=1)
              for pred in (a, b))
    delta = ma - mb
    return dict(statut="descriptif", forte=float(ma.mean()), mediane=float(mb.mean()),
                delta=float(delta.mean()), fragile=bool(delta.mean() >= 0),
                ameliores=sum(int(delta[groupes == g].mean() < 0) for g in np.unique(groupes)))


def comparer(x, triplets, groupes, reference):
    groupes = np.asarray(groupes)
    y = base.medianes(triplets)
    if (groupes.shape != (len(x),) or len(y) != len(x) or len(np.unique(groupes)) < 2
            or not np.isfinite(x).all() or not np.isfinite(y).any(axis=1).all()):
        return missing("origines ou groupes invalides")
    plis = []
    a, b = np.empty_like(y), np.empty_like(y)
    for g in np.unique(groupes):
        test = groupes == g
        u, v = base.standardiser(x[~test], x[test])
        p = u.shape[1]
        poids = np.linalg.solve(u @ u.T / p + 10 * np.eye(len(u)), (v @ u.T / p).T).T
        a[test], b[test] = prediction(y[~test], poids)
        plis.append((test, poids))
    initial = bilan(y, a, b, groupes)
    if initial["statut"] != "descriptif" or not np.allclose(
            [initial["forte"], initial["mediane"]], reference, rtol=0, atol=1e-8):
        return missing("référence non reproduite")
    intervalle = bornes(y, a, b)
    essais = {0: initial}
    predictions = {t: (np.empty_like(y), np.empty_like(y)) for t in TAUX[1:]}
    for test, poids in plis:
        train = triplets[~test].copy(order="C")
        ordre = base.rangs_bas(train)
        for t, (a, b) in predictions.items():
            train.ravel()[ordre[:len(ordre) * t // 100]] = np.nan
            a[test], b[test] = prediction(base.medianes(train), poids)
    for t, (a, b) in predictions.items():
        essais[t] = bilan(y, a, b, groupes)
    return dict(statut="développement DP7", bornes=intervalle, pertes=essais)


def execution(data):
    if not base.autorise(PLAN, SHA):
        return missing("plan absent ou modifié")
    entrees = base.charger_dp7(data)
    if isinstance(entrees, dict):
        return entrees
    x, triplets, groupes, _ = entrees
    return comparer(x, triplets, groupes, (0.4466493139731756, 0.45066674601151263))


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "robustesse-gain-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "pertes" in rapport:
        rapport.update(plan=SHA, revision=base.revision(), numpy=np.__version__)
        with sortie.open("x", encoding="utf8") as f:
            json.dump(rapport, f, ensure_ascii=False, allow_nan=False, indent=2)
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
