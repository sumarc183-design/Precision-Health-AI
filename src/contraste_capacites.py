"""Contraste quantitatif sur deux axes prédéfinis, en développement uniquement."""

import json
import math
from itertools import permutations, product

import numpy as np
from scipy.linalg import block_diag

from src.comparaison_aval import compare
from src.precontrole_moteur_1_3 import ACTIVITIES, scenarios
from src.reference_aval import reference_profile
from src.signal_capacite import TOL

ABSENT = "données insuffisantes"


def axes_valides(axes):
    return (isinstance(axes, (tuple, list)) and len(axes) == 2
            and all(isinstance(a, str) and a.strip() for a in axes)
            and axes[0] != axes[1])


def pertes(profil, champ):
    """Normaliser sur le même axe, contrôler les six scénarios et le témoin."""
    niveaux = {}
    if not isinstance(profil, list):
        return None
    for ligne in profil:
        if not isinstance(ligne, dict) or "erreur" in ligne:
            return None
        x, v = ligne.get("activite_pct"), ligne.get(champ)
        if (type(x) is not int or x in niveaux or type(v) not in (int, float)
                or not math.isfinite(v) or v < 0):
            return None
        niveaux[x] = v
    if set(niveaux) != {100, *ACTIVITIES} or niveaux[100] <= TOL:
        return None
    valeurs = [niveaux[x] for x in sorted(niveaux)]
    if any(a > b + TOL for a, b in zip(valeurs, valeurs[1:])):
        return None
    return [1 - niveaux[x] / niveaux[100] for x in ACTIVITIES]


def contraste(profils, axes, champ):
    if (not axes_valides(axes) or not isinstance(profils, dict) or set(profils) != set(axes)
            or champ not in ("capacite", "plafond_local")):
        return {"statut": ABSENT}
    a, b = (pertes(profils[axe], champ) for axe in axes)
    if a is None or b is None:
        return {"statut": ABSENT}
    ecarts = [x - y for x, y in zip(a, b, strict=True)]
    bas, haut = min(ecarts), max(ecarts)
    bilan = {"minimum": bas, "maximum": haut}
    if bas <= TOL and haut >= -TOL:
        return dict(bilan, statut=ABSENT)
    return dict(bilan, statut="contraste stable", axe=axes[0] if bas > TOL else axes[1])


def classer(ordre, hypotheses, axes, signal):
    """Aucune vérité ni mesure attendue en entrée."""
    if (not isinstance(ordre, (list, tuple)) or not ordre or not axes_valides(axes)
            or not all(isinstance(c, str) and c.strip() for c in ordre)
            or len(set(ordre)) != len(ordre) or not isinstance(signal, dict)
            or signal.get("statut") != "contraste stable"
            or signal.get("axe") not in axes or not isinstance(hypotheses, dict)
            or any(hypotheses.get(c) not in axes for c in ordre)):
        return {"statut": ABSENT}
    return {"statut": "développement", "ordre": sorted(
        ordre, key=lambda c: hypotheses[c] != signal["axe"])}


def simuler(matrice, bornes, regles, gene, axes, *, perte_etablie):
    """Deux maxima distincts sur les mêmes entrées et les mêmes contraintes."""
    if not axes_valides(axes) or perte_etablie is not True:
        return {"statut": ABSENT}
    profils = {}
    for axe in axes:
        rapport = compare(matrice, bornes, regles, gene, axe, established_loss=perte_etablie)
        if rapport.get("statut") != "mesurable":
            return {"statut": ABSENT}
        profils[axe] = rapport["profil"]
    return {"statut": "développement", "solveur": contraste(profils, axes, "capacite"),
            "local": contraste(profils, axes, "plafond_local")}


def classement_developpement(ordre_c, hypotheses, axes, matrice, bornes, regles,
                              gene, *, perte_etablie):
    """Entrée sans vérité. L'ordre C est déjà calculé pour les mêmes candidates."""
    resultats = simuler(matrice, bornes, regles, gene, axes, perte_etablie=perte_etablie)
    if "solveur" not in resultats:
        return {"statut": ABSENT}
    signal = resultats["solveur"]
    return {**classer(ordre_c, hypotheses, axes, signal), "contraste": signal,
            "reference_locale": classer(ordre_c, hypotheses, axes, resultats["local"])}


def propager(matrice, bornes):
    """Référence pour les seuls réseaux fictifs, sans accès aux réponses."""
    limites = np.array(list(bornes.values()), dtype=float)
    if np.any(limites[:, 0] > 0) or np.any(limites[:, 1] < 0):
        raise ValueError("Le débit nul doit être possible.")
    for _ in range(len(bornes) + 1):
        avant = limites.copy()
        for ligne in matrice:
            for j in np.flatnonzero(ligne):
                poids = -ligne / ligne[j]
                poids[j] = 0
                maximum = np.maximum(poids * limites[:, 0], poids * limites[:, 1]).sum()
                minimum = np.minimum(poids * limites[:, 0], poids * limites[:, 1]).sum()
                limites[j, 1] = min(limites[j, 1], maximum)
                limites[j, 0] = max(limites[j, 0], minimum)
        if np.array_equal(avant, limites):
            return dict(zip(bornes, limites[:, 1].tolist(), strict=True))
    raise ValueError("Propagation non stabilisée.")


def exemple(detours):
    """Deux branches disjointes d'un réseau fictif, contraintes ensemble."""
    blocs, bornes, regles = [], {}, {}
    axes = ("A", "B")
    for axe, debit in zip(axes, detours, strict=True):
        if type(debit) is not int or debit not in (0, 1, 2):
            raise ValueError("Exemple inconnu.")
        bloc = [[1, -1, -1, 0, 0, 0], [0, 1, 1, -1, 0, 0], [0, 0, 0, 1, 1, -1]]
        bornes.update({axe+"in": (0, 10), axe+"p": (0, 8), axe+"s": (0, 2),
                       axe: (-10, 10), axe+"e": (0, 10), axe+"out": (0, 10)})
        if debit < 2:
            bloc.append([0, 0, 1, 0, 0, 0])
        if debit == 1:
            for ligne in bloc:
                ligne.append(0)
            bloc[-1][-1] = -1
            bornes[axe+"limite"] = (0, 1)
        blocs.append(bloc)
        regles[axe+"p"] = "X"
    matrice = block_diag(*blocs)
    resultat = simuler(matrice, bornes, regles, "X", axes, perte_etablie=True)
    limites = bornes.copy()
    noms = list(bornes)
    for ligne in matrice:
        indices = ligne.nonzero()[0]
        if len(indices) == 1:
            limites[noms[indices[0]]] = (0, 0)
    simples = {axe: reference_profile(matrice, limites, regles, "X", axe,
                established_loss=True).get("profil") for axe in axes}
    resultat["local_corrige"] = contraste(simples, axes, "plafond_local")
    profils = {axe: [] for axe in axes}
    changements = scenarios("X", regles, bornes, established_loss=True)["scenarios"]
    for ligne in [{"activite_pct": 100, "bornes": {}}] + changements:
        hauts = propager(matrice, bornes | ligne["bornes"])
        for axe in axes:
            profils[axe].append(dict(activite_pct=ligne["activite_pct"], plafond_local=hauts[axe]))
    resultat["propagation"] = contraste(profils, axes, "plafond_local")
    return resultat


def audit(etats=(0, 1, 2)):
    hypotheses = {"H1": "A", "H2": "B"}
    axes = ("A", "B")
    bilan = {nom: dict(corrects=0, abstentions=0, symetriques_abstenus=0)
             for nom in ("signe", "local", "local_corrige", "propagation", "solveur")}
    for detours in product(etats, repeat=2):
        signaux = exemple(detours)
        for initial in permutations(hypotheses):
            for nom, ligne in bilan.items():
                ordre = initial if nom == "signe" else classer(
                    initial, hypotheses, axes, signaux[nom]).get("ordre")
                if detours[0] == detours[1]:
                    ligne["symetriques_abstenus"] += int(ordre is None)
                elif ordre is None:
                    ligne["abstentions"] += 1
                else:
                    attendu = "H1" if detours[0] < detours[1] else "H2"
                    ligne["corrects"] += int(ordre[0] == attendu)
    return dict(asymetriques=2*len(etats)*(len(etats)-1), symetriques=2*len(etats),
                resultats=bilan)


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
