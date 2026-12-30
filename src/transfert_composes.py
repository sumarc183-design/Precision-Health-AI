"""Transfert exploratoire vers des origines et des composés absents à l'entraînement."""

import numpy as np

from src.reponse_lignees import matrix, missing


def _poids(connus, nouveaux):
    """Cosinus positif au carré pour des vecteurs dans un même espace déclaré."""
    if not all(isinstance(d, dict) and d for d in (connus, nouveaux)):
        return None
    ids = [*connus, *nouveaux]
    if (len(connus) < 2 or any(not isinstance(i, str) or not i or i != i.strip() for i in ids)
            or len(set(i.casefold() for i in ids)) != len(ids)):
        return None
    x = matrix({**connus, **nouveaux}, ids)
    if x is None:
        return None
    echelle = np.max(np.abs(x), axis=1, keepdims=True)
    if (echelle == 0).any():
        return None
    x /= echelle
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    n = len(connus)
    return np.maximum(x[n:] @ x[:n].T, 0) ** 2


def classer(profils, descripteurs, indicateurs, origines, candidats):
    """Indicateurs binaires d'apprentissage par origine et composé, None si absent.

    Les clés doivent déjà représenter des familles résolues. Les deux espaces
    de caractéristiques sont fixés en amont et indépendants des réponses.
    Aucun indicateur des nouvelles origines ou des candidats n'est accepté.
    """
    p = _poids(profils, origines)
    c = _poids(descripteurs, candidats)
    if p is None or c is None:
        return missing("identifiants ou vecteurs incompatibles")
    if not isinstance(indicateurs, dict) or indicateurs.keys() != profils.keys():
        return missing("origines d'apprentissage incompatibles")
    y = np.zeros((len(profils), len(descripteurs)))
    vu = np.zeros_like(y)
    for i, origine in enumerate(profils):
        ligne = indicateurs[origine]
        if not isinstance(ligne, dict) or ligne.keys() != descripteurs.keys():
            return missing("composés d'apprentissage incompatibles")
        for j, cle in enumerate(descripteurs):
            v = ligne[cle]
            if v is not None:
                if type(v) is not int or v not in (0, 1):
                    return missing("indicateur invalide")
                y[i, j], vu[i, j] = v, 1
    if (vu.sum(axis=0) == 0).any() or (vu.sum(axis=1) == 0).any():
        return missing("apprentissage sans observation sur un axe")

    def scores(poids):
        numerateur = (poids @ y) @ c.T
        support = (poids @ vu) @ c.T
        if (support <= 1e-12).any():
            return None
        return numerateur / support

    reference = scores(np.ones((1, len(profils))))
    transfert = scores(p)
    if reference is None or transfert is None:
        return missing("aucun appui pour au moins une paire")

    def ordre(valeurs):
        return sorted(zip(candidats, valeurs.tolist()), key=lambda pair: (-pair[1], pair[0]))

    return {"statut": "exploratoire", "reference": ordre(reference[0]),
            "par_origine": {k: ordre(v) for k, v in zip(origines, transfert)}}
