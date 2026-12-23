"""Prétraitement local de matrices fictives. Aucun lecteur de mesures PRISM."""

import math
import sys
from statistics import median

from src.reponse_lignees import missing, predict


def identifiants(cles):
    return (bool(cles) and all(isinstance(k, str) and k and k == k.strip() for k in cles)
            and len({k.casefold() for k in cles}) == len(cles))


def separation(apprentissage, reserve):
    """Chaque origine possède un pool, un lot et un groupe de contrôles."""
    for bloc in (apprentissage, reserve):
        if not isinstance(bloc, dict) or not identifiants(bloc):
            return False
        for valeurs in bloc.values():
            if (not isinstance(valeurs, tuple) or len(valeurs) != 3
                    or any(not identifiants([v]) or v.casefold() in {"na", "inconnu"}
                           for v in valeurs)):
                return False

    def cles(bloc):
        return {(i, v.casefold()) for origine, meta in bloc.items()
                for i, v in enumerate((origine, *meta))}

    return cles(apprentissage).isdisjoint(cles(reserve))


def normaliser(mesures, controles, plan, attendus):
    """Une origine à la fois, sans statistiques estimées sur les autres lignes.

    Le plan fixe les colonnes témoins et les répétitions de chaque sortie.
    Chaque colonne possède son propre vecteur de contrôles techniques.
    """
    if not isinstance(plan, dict) or not identifiants(plan) or "temoins" not in plan or len(plan) < 2:
        return None
    if not all(isinstance(cols, tuple) and cols for cols in plan.values()):
        return None
    colonnes = [col for cols in plan.values() for col in cols]
    if not identifiants(colonnes):
        return None
    if any(not isinstance(d, dict) or set(d) != set(colonnes) for d in (mesures, controles)):
        return None
    if not isinstance(attendus, tuple) or not identifiants(attendus):
        return None
    ratios = {}
    for col in colonnes:
        refs = controles[col]
        if not isinstance(refs, dict) or not identifiants(refs):
            return None
        if refs.keys() != set(attendus):
            return None
        valeurs = [mesures[col], *refs.values()]
        if any(type(x) not in (int, float) or not 0 < x <= sys.float_info.max
               for x in valeurs):
            return None
        centre = median(float(x) for x in refs.values())
        if not math.isfinite(centre):
            return None
        ratios[col] = math.log2(mesures[col]) - math.log2(centre)
    fond = median(ratios[col] for col in plan["temoins"])
    return [median(ratios[col] for col in plan[cle]) - fond
            for cle in sorted(plan) if cle != "temoins"]


def preparer(train, reserve, profils, mesures, controles, plan, attendus):
    """La signature n'accepte aucune réponse du bloc réservé."""
    if not separation(train, reserve):
        return missing("origine, pool, lot ou contrôles absents ou partagés")
    if (not isinstance(profils, dict) or profils.keys() != train.keys() | reserve.keys()
            or not isinstance(mesures, dict) or mesures.keys() != train.keys()
            or not isinstance(controles, dict) or controles.keys() != {v[2] for v in train.values()}):
        return missing("périmètre des entrées incohérent")
    sorties = {}
    for origine, (_, _, groupe) in train.items():
        sortie = normaliser(mesures[origine], controles[groupe], plan, attendus)
        if sortie is None:
            return missing("panel ou contrôles incomplets")
        sorties[origine] = sortie
    resultat = predict({k: profils[k] for k in train}, sorties, {k: profils[k] for k in reserve})
    if resultat["statut"] == "prédictions":
        resultat["colonnes"] = sorted(set(plan) - {"temoins"})
    return resultat
