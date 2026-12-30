"""Spécificité d'un classement par échange exhaustif dans chaque groupe DP7."""

import json
from math import fsum

import numpy as np

from src import ordre_reponses_dp7 as ordre
from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/APPARIEMENT-ARN-DP7.md"
SHA = "59cce00b352d150e0fc97e964f3d70a958d6738a9ccaa7ac20564cd87a1852cc"
TOL = 1e-12


def comparer(y, predictions, groupes):
    """Chaque ligne conserve ses observations quel que soit le profil proposé."""
    groupes = np.asarray(groupes)
    if (y.ndim != 2 or not y.size or np.isinf(y).any()
            or groupes.shape != (len(y),) or set(predictions) != set(ordre.REFERENCES)
            or any(p.shape != y.shape for p in predictions.values())):
        return missing("panel incompatible")
    noms, effectifs = np.unique(groupes, return_counts=True)
    if len(noms) < 2 or min(effectifs) < 2:
        return missing("échange impossible")
    scores = {bras: np.empty(len(y)) for bras in predictions}
    autres = np.empty(len(y))
    paires = echanges = 0
    for nom in noms:
        indices = np.flatnonzero(groupes == nom)
        med = predictions["mediane"][indices]
        if not np.array_equal(med, np.broadcast_to(med[0], med.shape), equal_nan=True):
            return missing("médiane variable dans un groupe")
        for i in indices:
            masque = np.isfinite(y[i])
            cible = y[i, masque]
            n = ordre.paires_distinctes(cible)
            if not n:
                return missing("origine sans paire comparable")
            paires += n
            for bras, p in predictions.items():
                valeurs = p[i, masque]
                if not np.isfinite(valeurs).all():
                    return missing("prédiction requise absente")
                scores[bras][i] = ordre.accord(cible, valeurs, n)
            donneurs = indices[indices != i]
            valeurs = predictions["forte"][donneurs][:, masque]
            if not np.isfinite(valeurs).all():
                return missing("prédiction échangée absente")
            autres[i] = fsum(ordre.accord(cible, v, n) for v in valeurs) / len(donneurs)
            echanges += len(donneurs)
    delta = scores["forte"] - autres
    moyennes = {k: float(v.mean()) for k, v in scores.items()}
    retraits = [float(delta[groupes != g].mean()) for g in noms]
    return dict(
        statut="développement DP7", origines=len(y), groupes=len(noms),
        observations=int(np.isfinite(y).sum()), paires=paires, echanges=echanges,
        accords=moyennes, accord_echange=float(autres.mean()), delta=float(delta.mean()),
        ameliorations=int((delta > TOL).sum()), degradations=int((delta < -TOL).sum()),
        egalites=int((np.abs(delta) <= TOL).sum()),
        groupes_ameliores=sum(int(delta[groupes == g].mean() > TOL) for g in noms),
        retraits=[min(retraits), max(retraits)],
        piste=min(retraits) > TOL and all(moyennes["forte"] > v + TOL
                                          for k, v in moyennes.items() if k != "forte"),
    )


def panel_verifie(data, *, avec_profils=False):
    """Reproduire les témoins historiques avant tout contrôle du classement."""
    plans = [(PLAN, SHA), (ordre.PLAN, ordre.SHA), (ordre.modeles.PLAN, ordre.modeles.SHA)]
    if not all(base.autorise(p, sha) for p, sha in plans):
        return missing("plan absent ou modifié")
    entrees = base.charger_dp7(data)
    if isinstance(entrees, dict):
        return entrees
    x, triplets, groupes, _ = entrees
    y = base.medianes(triplets)
    obs = np.isfinite(y)
    if (y.shape != (284, 4139) or obs.sum() != 1054093 or not obs.any(axis=1).all()
            or len(set(groupes)) != 12):
        return missing("panel différent du plan")
    pred = ordre.previsions(x, y, groupes)
    if pred is None:
        return missing("sortie sans apprentissage")
    for bras, attendu in ordre.REFERENCES.items():
        erreurs = np.where(obs, np.abs(pred[bras] - y), 0).sum(axis=1) / obs.sum(axis=1)
        if not np.isclose(erreurs.mean(), attendu, rtol=0, atol=1e-8):
            return missing("référence non reproduite")
    panel = y, pred, np.asarray(groupes)
    return (*panel, x) if avec_profils else panel


def execution(data):
    panel = panel_verifie(data)
    if isinstance(panel, dict):
        return panel
    bilan = comparer(*panel)
    if "paires" in bilan and bilan["paires"] != 1993810082:
        return missing("paires différentes du plan")
    return bilan


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "appariement-arn-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "accords" in rapport:
        rapport.update(plan=SHA, revision=base.revision())
        with sortie.open("x", encoding="utf8") as flux:
            json.dump(rapport, flux, ensure_ascii=False, allow_nan=False, indent=2)
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
