"""Comparer le profil propre à tous ses pairs techniques, sans lire de fichiers."""

from collections import defaultdict
from fractions import Fraction

from src.bornes_transfert import _bornes, _inventaire, _places, encadrer
from src.recouvrement_rep1m import normal
from src.reponse_lignees import missing


def _groupes(metadata):
    familles = set()
    groupes = defaultdict(list)
    for origine, ligne in metadata.items():
        if not isinstance(ligne, dict):
            raise ValueError("fiche absente")
        pool, famille = ligne.get("pool_id"), ligne.get("famille")
        if any(not isinstance(v, str) or v != v.strip() or not normal(v)
               or normal(v) == "inconnu" for v in (pool, famille)):
            raise ValueError("groupe ou famille ambigu")
        if normal(famille) in familles:
            raise ValueError("famille répétée")
        familles.add(normal(famille))
        sens = ligne.get("Stranded")
        if sens not in ("True", "False"):
            raise ValueError("orientation ARN inconnue")
        groupes[pool, sens].append(origine)
    return list(groupes.values())


def _comparaison(groupes, poids, reponses, k):
    bas = haut = Fraction()
    effectif = absents = 0
    for groupe in groupes:
        if len(groupe) < 2:
            continue
        totaux = {i: sum(poids[o][i] for o in groupe) for i in poids[groupe[0]]}
        for o in groupe:
            # La moyenne porte sur les places attribuées, après partage des égalités.
            delta = {i: v - (totaux[i] - v) / (len(groupe) - 1) for i, v in poids[o].items()}
            a, b, n = _bornes(delta, reponses[o], k)
            bas += a
            haut += b
            effectif += 1
            absents += n
    return dict(statut="exploratoire", origines=effectif, absents=absents,
                borne_basse=float(bas / effectif), borne_haute=float(haut / effectif))


def comparer(predictions, reponses, metadata, *, k=10):
    """Les trois différences ont pour signe modèle propre moins comparateur."""
    principal = encadrer(predictions, reponses, k=k)
    if principal["statut"] != "exploratoire":
        return principal
    classements = predictions["par_origine"]
    if not isinstance(metadata, dict) or metadata.keys() != classements.keys():
        return missing("inventaire technique incompatible")
    try:
        _inventaire(metadata)
        groupes = _groupes(metadata)
    except ValueError as exc:
        return missing(str(exc))
    eligibles = [o for groupe in groupes if len(groupe) > 1 for o in groupe]
    bilan = dict(statut="exploratoire", principal=principal, avec_pair=len(eligibles),
                 sans_pair=len(metadata) - len(eligibles))
    if not eligibles:
        bilan["controle"] = missing("aucun pair technique")
        return bilan
    selection = {o: classements[o] for o in eligibles}
    cible = {o: reponses[o] for o in eligibles}
    reference = encadrer(dict(predictions, par_origine=selection), cible, k=k)
    if reference["statut"] != "exploratoire":
        bilan["controle"] = reference
        return bilan
    poids = {o: _places(ligne, k) for o, ligne in selection.items()}
    bilan["reference_sur_pairs"] = reference
    bilan["controle"] = _comparaison(groupes, poids, cible, k)
    return bilan
