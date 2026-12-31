"""Sensibilité de la différence de précision à k aux réponses inconnues."""

from fractions import Fraction
from itertools import groupby
from math import isfinite

from src.reponse_lignees import missing


def _nombre(v):
    return type(v) is int or (type(v) is float and isfinite(v))


def _inventaire(ids):
    if (not ids or any(not isinstance(i, str) or not i or i != i.strip() for i in ids)
            or len({i.casefold() for i in ids}) != len(ids)):
        raise ValueError("inventaire ambigu")


def _places(classement, k):
    if not isinstance(classement, list) or len(classement) < k:
        raise ValueError("classement absent ou trop court")
    scores = {}
    for paire in classement:
        if not isinstance(paire, (list, tuple)) or len(paire) != 2:
            raise ValueError("paire invalide")
        cle, score = paire
        if not isinstance(cle, str) or cle in scores or not _nombre(score):
            raise ValueError("score ou identifiant invalide")
        scores[cle] = score
    _inventaire(scores)
    seuil = sorted(scores.values(), reverse=True)[k - 1]
    reste = k - sum(v > seuil for v in scores.values())
    partage = Fraction(reste, sum(v == seuil for v in scores.values()))
    return {i: partage if v == seuil else Fraction(int(v > seuil)) for i, v in scores.items()}


def _bornes(ecarts, mesures, k):
    if not isinstance(mesures, dict) or mesures.keys() != ecarts.keys():
        raise ValueError("inventaire des mesures différent")
    if any(v is not None and not _nombre(v) for v in mesures.values()):
        raise ValueError("réponse invalide")
    inconnus = sorted(ecarts[i] for i, v in mesures.items() if v is None)
    connus = sorted((i for i, v in mesures.items() if v is not None), key=mesures.get)
    # Contribution des j premières mesures connues, avec partage des égalités.
    prefixe = [Fraction()]
    for _, groupe in groupby(connus, key=mesures.get):
        membres = list(groupe)
        moyenne = sum(ecarts[i] for i in membres) / len(membres)
        for _ in membres:
            prefixe.append(prefixe[-1] + moyenne)
        if len(prefixe) > k:
            break

    bas, haut = Fraction(k), Fraction(-k)
    petits = grands = Fraction()
    for t in range(min(k, len(inconnus)) + 1):
        if t:
            petits += inconnus[t - 1]
            grands += inconnus[-t]
        if k - t < len(prefixe):
            fixe = prefixe[k - t]
            bas = min(bas, fixe + petits)
            haut = max(haut, fixe + grands)
    return bas / k, haut / k, len(inconnus)


def encadrer(predictions, reponses, *, k=10):
    """Scores prédits décroissants, mesures croissantes. Seul None marque une absence."""
    if type(k) is not int or k < 1:
        return missing("nombre de places invalide")
    if not isinstance(predictions, dict) or predictions.get("statut") != "exploratoire":
        return missing("prédictions indisponibles")
    par_origine = predictions.get("par_origine")
    if (not isinstance(par_origine, dict) or not isinstance(reponses, dict)
            or par_origine.keys() != reponses.keys()):
        return missing("origines incompatibles")
    bas = haut = Fraction()
    absents = vides = 0
    try:
        _inventaire(par_origine)
        reference = _places(predictions.get("reference"), k)
        for origine, classement in par_origine.items():
            modele = _places(classement, k)
            if modele.keys() != reference.keys():
                return missing("candidats incompatibles")
            delta = {i: modele[i] - reference[i] for i in reference}
            a, b, n = _bornes(delta, reponses[origine], k)
            absents += n
            vides += n == len(reference)
            bas += a
            haut += b
    except ValueError as exc:
        return missing(str(exc))
    total = len(par_origine) * len(reference)
    if absents == total:
        return missing("aucune réponse observée")
    return dict(statut="exploratoire", k=k, origines=len(par_origine),
                sans_mesure=vides, couples=total, absents=absents,
                borne_basse=float(bas / len(par_origine)),
                borne_haute=float(haut / len(par_origine)))
