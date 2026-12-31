"""Contrôle d'échelle en mémoire, sans lecteur de matrice ni connexion réseau."""

import math
from statistics import median

from src.reponse_lignees import missing


def _logs(valeurs, unite):
    if not isinstance(valeurs, (list, tuple)):
        return None
    try:
        if not all(type(v) in (float, int) and math.isfinite(v) for v in valeurs):
            return None
        if unite == "MFI" and all(v > 0 for v in valeurs):
            return [math.log2(v) for v in valeurs]
        if unite == "LMFI":
            return list(map(float, valeurs))
    except OverflowError:
        return None
    return None


def controle_echelle(plaques, *, unite):
    """Un triplet fictif, un support, une origine. LMFI désigne ici log2(MFI)."""
    if not isinstance(plaques, dict) or set(plaques) != {"X1", "X2", "X3"}:
        return missing("triplet incomplet")
    groupes = {"vehicules": [], "positifs": []}
    centres = []
    for plaque in plaques.values():
        if not isinstance(plaque, dict) or set(plaque) != {"vehicules", "positifs", "mesure"}:
            return missing("plaque incomplète")
        for role in groupes:
            logs = _logs(plaque[role], unite)
            if logs is None or len(logs) != 32:
                return missing("témoins invalides")
            groupes[role].extend(logs)
        mesure = _logs([plaque["mesure"]], unite)
        if mesure is None:
            return missing("mesure invalide")
        centres.append(mesure[0] - median(groupes["vehicules"][-32:]))

    def resume(valeurs):
        centre = median(valeurs)
        return centre, 1.4826 * median(abs(x - centre) for x in valeurs)

    v, dv = resume(groupes["vehicules"])
    p, dp = resume(groupes["positifs"])
    largeur = math.hypot(dv, dp)
    if not largeur or not all(map(math.isfinite, [largeur, v, p, *centres])):
        return missing("dispersion ou centrage invalide")
    score = (v - p) / largeur
    if not math.isfinite(score) or score < 2:
        return missing("séparation des témoins insuffisante")
    return {"statut": "contrôle synthétique", "centrage": median(centres), "separation": score}
