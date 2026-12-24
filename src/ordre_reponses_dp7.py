"""Ordre relatif des réponses de développement. Aucune sortie nominative."""

import json
from math import sqrt

import numpy as np
from scipy.stats import kendalltau

from src import comparaison_modeles_dp7 as modeles
from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/ORDRE-REPONSES-DP7.md"
SHA = "9201aae40cdccc8d79ba03ac94147b191765bc7fb6d7881089e0e45f6036bbae"
REFERENCES = {"forte": 0.4466493139731756, "mediane": 0.45066674601151263,
              "moyenne": 0.4539488556077034, "permutation": 0.452025282826203}


def paires_distinctes(valeurs):
    effectifs = np.unique(valeurs, return_counts=True)[1]
    n = len(valeurs)
    return (n * (n - 1) - int(effectifs @ (effectifs - 1))) // 2


def accord(cibles, predictions, paires):
    """Accord sur les paires non liées de la cible, sans matrice quadratique.

    Tau-b = (concordances - inversions) / racine(paires_y * paires_pred).
    Une prédiction liée apporte zéro au numérateur signé, donc un demi-point.
    """
    distinctes = paires_distinctes(predictions)
    if not distinctes:
        return 0.5
    tau = kendalltau(cibles, predictions, variant="b", method="auto").statistic
    difference = round(float(tau) * sqrt(distinctes * paires))
    return (paires + difference) / (2 * paires)


def comparer(y, predictions, groupes):
    groupes = np.asarray(groupes)
    if (y.ndim != 2 or not y.size or np.isinf(y).any()
            or groupes.shape != (len(y),) or len(np.unique(groupes)) < 2
            or set(predictions) != set(REFERENCES)
            or any(p.shape != y.shape for p in predictions.values())):
        return missing("panel ou groupes incompatibles")
    scores = {bras: np.empty(len(y)) for bras in REFERENCES}
    total = 0
    for i, ligne in enumerate(y):
        ok = np.isfinite(ligne)
        valeurs = ligne[ok]
        n = paires_distinctes(valeurs)
        if not n:
            return missing("origine sans paire comparable")
        total += n
        for bras, p in predictions.items():
            estimees = p[i, ok]
            if not np.isfinite(estimees).all():
                return missing("prédiction requise absente")
            scores[bras][i] = accord(valeurs, estimees, n)
    if not all(np.isfinite(s).all() for s in scores.values()):
        return missing("accord non fini")
    ecart = scores["forte"] - scores["mediane"]
    noms = np.unique(groupes)
    retraits = [float(ecart[groupes != g].mean()) for g in noms]
    accords = {bras: float(s.mean()) for bras, s in scores.items()}
    piste = min(retraits) > 0 and all(accords["forte"] > accords[b]
                                      for b in accords if b != "forte")
    return dict(statut="développement DP7", origines=len(y), paires=total,
                accords=accords, delta=float(ecart.mean()), piste=piste,
                groupes_ameliores=sum(int(ecart[groupes == g].mean() > 0) for g in noms),
                retraits=[min(retraits), max(retraits)])


def previsions(x, y, groupes):
    """Un groupe entier à l'écart de chaque ajustement, comme le 24 décembre."""
    groupes = np.asarray(groupes)
    resultats = {bras: np.full(y.shape, np.nan) for bras in REFERENCES}
    for pli, nom in enumerate(np.unique(groupes)):
        test = groupes == nom
        train = ~test
        obs = np.isfinite(y[train])
        n = obs.sum(axis=0)
        if np.any((n == 0) & np.isfinite(y[test]).any(axis=0)):
            return None
        bras = modeles.corrections(x[train], x[test], y[train], groupes[train], pli)
        bras["moyenne"] = np.nansum(y[train], axis=0) / np.maximum(n, 1)
        for cle in resultats:
            resultats[cle][test] = bras[cle]
    return resultats


def execution(data):
    if not base.autorise(PLAN, SHA) or not base.autorise(modeles.PLAN, modeles.SHA):
        return missing("plan absent ou modifié")
    entrees = base.charger_dp7(data)
    if isinstance(entrees, dict):
        return entrees
    x, triplets, groupes, _ = entrees
    y = base.medianes(triplets)
    if y.shape != (284, 4139) or not np.isfinite(y).any(axis=1).all():
        return missing("panel incomplet")
    pred = previsions(x, y, groupes)
    if pred is None:
        return missing("sortie sans apprentissage")
    obs = np.isfinite(y)
    for bras, attendu in REFERENCES.items():
        erreurs = np.where(obs, np.abs(pred[bras] - y), 0).sum(axis=1) / obs.sum(axis=1)
        if not np.isclose(erreurs.mean(), attendu, rtol=0, atol=1e-8):
            return missing("référence non reproduite")
    return comparer(y, pred, groupes)


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "ordre-reponses-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "accords" in rapport:
        rapport.update(plan=SHA, revision=base.revision())
        with sortie.open("x", encoding="utf8") as f:
            json.dump(rapport, f, ensure_ascii=False, allow_nan=False, indent=2)
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
