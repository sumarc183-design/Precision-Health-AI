"""Apprentissage de l'appartenance aux dix premières positions sur DP7."""

import json

import numpy as np

from src import appariement_arn_dp7 as app
from src import top10_dp7 as top
from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/APPRENTISSAGE-TOP10-DP7.md"
SHA = "20f977091c2293322bc8d1996808ad454cec86f1f64e5bc6f66abc00f721783e"


def ajuster(x, z, y):
    """Prédire sans accès aux réponses ou aux masques des origines écartées."""
    obs = np.isfinite(y)
    if (len(x) != len(y) or np.isinf(y).any() or (obs.sum(axis=1) <= top.K).any()
            or not np.isfinite(x).all() or not np.isfinite(z).all()):
        return None
    cibles = np.zeros_like(y, dtype=float)
    for i, masque in enumerate(obs):
        valeurs = y[i, masque]
        if valeurs.min() == valeurs.max():
            return None
        cibles[i, masque] = top.poids(valeurs)
    n = obs.sum(axis=0)
    freq = np.divide(cibles.sum(axis=0), n, out=np.full(len(n), np.nan), where=n > 0)
    residus = np.where(obs, cibles - freq, 0)
    a, b = base.standardiser(x, z)
    gram = a @ a.T / a.shape[1]
    croise = b @ a.T / a.shape[1]
    coefficients = np.linalg.solve(gram + 10 * np.eye(len(a)), croise.T).T
    # Le comparateur commun sélectionne les plus petites valeurs.
    return -(freq + coefficients @ residus), -freq


def previsions(x, y, groupes):
    groupes = np.asarray(groupes)
    if groupes.shape != (len(y),) or len(np.unique(groupes)) < 2:
        return None
    modele = np.full(y.shape, np.nan)
    frequence = np.full(y.shape, np.nan)
    for nom in np.unique(groupes):
        reserve = groupes == nom
        resultat = ajuster(x[~reserve], x[reserve], y[~reserve])
        if resultat is None:
            return None
        modele[reserve], frequence[reserve] = resultat
    return modele, frequence


def execution(data):
    if not base.autorise(PLAN, SHA) or not base.autorise(top.PLAN, top.SHA):
        return missing("plan absent ou modifié")
    panel = app.panel_verifie(data, avec_profils=True)
    if isinstance(panel, dict):
        return panel
    y, temoins, groupes, x = panel
    anciens = top.comparer(y, temoins, groupes).get("precision", {})
    attendus = {"forte": 0.272887323943662, "mediane": 0.273943661971831}
    if not all(np.isclose(anciens.get(k, np.nan), v, rtol=0, atol=1e-10)
               for k, v in attendus.items()):
        return missing("précisions historiques non reproduites")
    predictions = previsions(x, y, groupes)
    if predictions is None:
        return missing("apprentissage incomplet")
    modele, freq = predictions
    bras = dict(appartenance=modele, frequence=freq,
                amplitude=temoins["forte"], mediane=temoins["mediane"])
    return top.comparer_ordres(y, bras, groupes, "appartenance", "frequence")


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "apprentissage-top10-dp7.json"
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
