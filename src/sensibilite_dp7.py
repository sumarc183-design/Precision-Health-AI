"""Développement DP7 uniquement. Sensibilité des médianes aux pertes de répétitions."""

import json
from pathlib import Path

import numpy as np

from src.absences_dp7 import charger
from src.controles_hts import POSITIF, VEHICULE
from src.qualite_hts import separation_temoins
from src.reponse_lignees import missing


def triplets(x, index, plan):
    (plaques, _), supports, sorties, _ = plan
    ordre = sorted(plaques)
    affectation = {c: i for i, p in enumerate(ordre)
                   for cols in plaques[p].values() for c in cols}
    controle = np.full((len(x), len(ordre)), np.nan)
    for groupe in supports.values():
        for i, ligne in enumerate(x):
            locaux = {}
            for p in sorted(groupe):
                v, w = [ligne[[index[c] for c in plaques[p][role]]]
                        for role in (VEHICULE, POSITIF)]
                v, w = v[np.isfinite(v)], w[np.isfinite(w)]
                if min(len(v), len(w)) >= 24:
                    locaux[p] = (v, w)
            if len(locaux) < 2:
                continue
            score = separation_temoins(*(np.concatenate(cols) for cols in zip(*locaux.values())))
            if score is not None and np.isfinite(score) and score >= 2:
                for p, (v, _) in locaux.items():
                    controle[i, ordre.index(p)] = np.median(np.log2(v))
    cols = list(sorties.values())
    groupes = np.array([[affectation[c] for c in t] for t in cols])
    mesures = np.array([[index[c] for c in t] for t in cols])
    y = np.log2(x[:, mesures]) - controle[:, groupes]
    return y, groupes, int(np.isfinite(controle).sum())


def pertes(mode, valeurs, blocs, rng):
    if mode == "uniforme":
        return rng.random(valeurs.shape)
    if mode == "plaque":
        return rng.random(int(blocs.max()) + 1)[blocs]
    if mode != "basses":
        raise ValueError("Schéma de perte inconnu.")
    ordre = np.lexsort((rng.random(valeurs.size), valeurs.ravel()))
    rang = np.empty(valeurs.size, dtype=float)
    rang[ordre] = (np.arange(valeurs.size) + 0.5) / valeurs.size
    return rang.reshape(valeurs.shape)


def ecarts(valeurs, masque, reference):
    """Les triplets complets sont inchangés. Ne calculer que les médianes altérées."""
    compte = 3 - masque.sum(axis=1)
    delta = np.zeros(len(compte))
    partiel = (compte > 0) & (compte < 3)
    # Sur une ou deux observations, moyenne et médiane coïncident.
    reste = np.where(masque[partiel], 0., valeurs[partiel]).sum(axis=1)
    delta[partiel] = reste / compte[partiel] - reference[partiel]
    return compte, delta


def mesurer(compte, delta, origines, minimum):
    actif = compte >= minimum
    ids = origines[actif]
    n = np.bincount(ids)
    presents = n > 0
    resultat = {"couverture": float(actif.mean()), "origines": int(presents.sum())}
    if not len(ids):
        return dict(resultat, erreur=None, biais=None)
    def moyenne(v):
        return float(np.mean(np.bincount(ids, weights=v)[presents] / n[presents]))
    return dict(resultat, erreur=moyenne(np.abs(delta[actif])), biais=moyenne(delta[actif]))


def simuler(y, groupes, repetitions=10):
    nombres = np.isfinite(y).sum(axis=2)
    couverture = {k: {"couples": int((nombres >= k).sum()),
                       "origines_panel_complet": int((nombres >= k).all(axis=1).sum())}
                  for k in (3, 2, 1)}
    origines, sorties = np.nonzero(nombres == 3)
    if not len(origines):
        return missing("aucun triplet complet")
    valeurs = y[origines, sorties]
    base = np.median(valeurs, axis=1)
    blocs = origines[:, None] * (groupes.max() + 1) + groupes[sorties]
    rng = np.random.default_rng(2312)
    lignes = []
    for mode in ("uniforme", "plaque", "basses"):
        for essai in range(repetitions if mode != "basses" else 1):
            rangs = pertes(mode, valeurs, blocs, rng)
            for taux in (1, 5, 10):
                masque = rangs < taux / 100
                compte, delta = ecarts(valeurs, masque, base)
                for k in (3, 2, 1):
                    bilan = mesurer(compte, delta, origines, k)
                    lignes.append(dict(mode=mode, essai=essai, taux=taux, minimum=k,
                                       perte=float(masque.mean()), **bilan))
    return {"couverture_naturelle": couverture, "origines": len(y),
            "origines_avec_reference": len(np.unique(origines)),
            "sorties": y.shape[1], "simulations": lignes}


def audit(data):
    try:
        y, groupes, valides = triplets(*charger(data))
    except FileNotFoundError:
        return missing("source absente")
    return dict(simuler(y, groupes), plaques_origines_valides=valides)


if __name__ == "__main__":
    print(json.dumps(audit(Path("data")), ensure_ascii=False, allow_nan=False))
