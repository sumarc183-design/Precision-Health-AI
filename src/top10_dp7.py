"""Précision à dix sur DP7. Uniquement des bilans agrégés."""

import json
from math import fsum

import numpy as np

from src import appariement_arn_dp7 as app
from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/TOP10-DP7.md"
SHA = "35c0a04c7a6703d810f1fa2c3b833e3c52a0fa21409f50c8e0feefe76bede373"
K = 10


def poids(v, k=K):
    """Probabilité de sélection avec départage uniforme à la coupure."""
    if k == 0:
        return np.zeros(len(v))
    seuil = np.partition(v, k - 1)[k - 1]
    egal = v == seuil
    w = (v < seuil).astype(float)
    w[egal] = (k - w.sum()) / egal.sum()
    return w


def sensibilite(y, forte, mediane):
    """Extrêmes appariés. Les deux prédictions restent fixées sur le panel complet."""
    obs = np.isfinite(y)
    f, m = poids(forte), poids(mediane)
    diff = f - m
    inconnus = np.sort(diff[~obs])
    bas = np.r_[0, np.cumsum(inconnus)]
    haut = np.r_[0, np.cumsum(inconnus[::-1])]
    connus = diff[obs]
    valeurs = y[obs]
    contributions = np.array([poids(valeurs, K - n) @ connus
                              for n in range(min(K, len(inconnus)) + 1)])
    taille = len(contributions)
    return np.array([f[obs].sum(), m[obs].sum(),
                     min(contributions + bas[:taille]),
                     max(contributions + haut[:taille])]) / K


def comparer(y, predictions, groupes):
    if set(predictions) != set(app.ordre.REFERENCES):
        return missing("panel incompatible")
    return comparer_ordres(y, predictions, groupes, "forte", "mediane")


def comparer_ordres(y, predictions, groupes, modele, reference):
    """Toutes les méthodes sont orientées par ordre croissant de score."""
    groupes = np.asarray(groupes)
    if (y.ndim != 2 or not y.size or np.isinf(y).any()
            or groupes.shape != (len(y),) or not {modele, reference} <= predictions.keys() or "echange" in predictions
            or any(p.shape != y.shape for p in predictions.values())):
        return missing("panel incompatible")
    noms, tailles = np.unique(groupes, return_counts=True)
    if len(noms) < 2 or min(tailles) < 2:
        return missing("échange impossible")
    scores = {k: np.empty(len(y)) for k in (*predictions, "echange")}
    forte, mediane = predictions[modele], predictions[reference]
    complet = np.isfinite(forte).all() and np.isfinite(mediane).all()
    bornes = []
    for nom in noms:
        indices = np.flatnonzero(groupes == nom)
        if not np.isfinite(y[groupes != nom]).any(axis=0).all():
            complet = False
        for i in indices:
            masque = np.isfinite(y[i])
            cible = y[i, masque]
            if len(cible) <= K or cible.min() == cible.max():
                return missing("origine sans classement exploitable")
            verite = poids(cible)
            for bras, p in predictions.items():
                v = p[i, masque]
                if not np.isfinite(v).all():
                    return missing("prédiction requise absente")
                scores[bras][i] = verite @ poids(v) / K
            autres = forte[indices[indices != i]][:, masque]
            if not np.isfinite(autres).all():
                return missing("prédiction échangée absente")
            scores["echange"][i] = fsum(verite @ poids(v) / K for v in autres) / len(autres)
            if complet:
                bornes.append(sensibilite(y[i], forte[i], mediane[i]))
    if complet:
        f, m, bas, haut = np.mean(bornes, axis=0).tolist()
        panel = {f"couverture_{modele}": f, f"couverture_{reference}": m,
                 "bornes": [bas, haut], "robuste": bas > app.TOL}
    else:
        panel = missing("prédiction ou apprentissage incomplet sur le panel entier")
    delta = scores[modele] - scores[reference]
    moyennes = {k: float(v.mean()) for k, v in scores.items()}
    retraits = [float(delta[groupes != g].mean()) for g in noms]
    return dict(statut="développement DP7", origines=len(y), groupes=len(noms),
                precision=moyennes, delta=float(delta.mean()), panel_complet=panel,
                ameliorations=int((delta > app.TOL).sum()),
                degradations=int((delta < -app.TOL).sum()),
                egalites=int((np.abs(delta) <= app.TOL).sum()),
                groupes_ameliores=sum(int(delta[groupes == g].mean() > app.TOL) for g in noms),
                retraits=[min(retraits), max(retraits)],
                piste=min(retraits) > app.TOL and all(moyennes[modele] > v + app.TOL
                                                      for k, v in moyennes.items() if k != modele))


def execution(data):
    if not base.autorise(PLAN, SHA):
        return missing("plan absent ou modifié")
    panel = app.panel_verifie(data)
    return panel if isinstance(panel, dict) else comparer(*panel)


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "top10-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "precision" in rapport:
        rapport.update(plan=SHA, revision=base.revision())
        with sortie.open("x", encoding="utf8") as flux:
            json.dump(rapport, flux, ensure_ascii=False, allow_nan=False, indent=2)
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
