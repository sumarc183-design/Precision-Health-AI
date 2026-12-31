"""Recherche hors liste sur catalogue et réseaux fictifs uniquement."""

import json
import math
from itertools import product

from src.classement_moteurs_1_2 import InsufficientData, normalise_identifier
from src.contraste_capacites import exemple
from src.reponse_lignees import missing
from src.signal_capacite import TOL


def direction(signal):
    """Exiger un contraste de signe constant, cohérent avec les bornes."""
    if not isinstance(signal, dict) or signal.get("statut") != "contraste stable":
        return None
    bas, haut = signal.get("minimum"), signal.get("maximum")
    if (not all(type(v) in (int, float) and -1 <= v <= 1 and math.isfinite(v)
                for v in (bas, haut)) or bas > haut):
        return None
    if bas > TOL and signal.get("axe") == "A":
        return "A"
    if haut < -TOL and signal.get("axe") == "B":
        return "B"
    return None


def proposer(liste, catalogue, signaux):
    """Comparer toutes les signatures avant de distinguer les hypothèses déjà citées."""
    if (not isinstance(liste, (list, tuple)) or not liste or not isinstance(catalogue, dict)
            or not isinstance(signaux, dict) or len(signaux) < 2):
        return missing("entrées incomplètes")
    try:
        connues = {normalise_identifier(k) for k in liste}
        profils = {normalise_identifier(k): v for k, v in catalogue.items()}
    except InsufficientData:
        return missing("identifiant invalide")
    if (len(connues) != len(liste) or len(profils) != len(catalogue)
            or not connues < profils.keys()
            or any(not k.startswith("DEMO:") for k in profils)):
        return missing("catalogue fictif incomplet ou ambigu")
    if (not all(isinstance(k, str) and k.strip() == k and k for k in signaux)
            or len({k.casefold() for k in signaux}) != len(signaux)):
        return missing("contrastes ambigus")
    signature = {k: direction(v) for k, v in signaux.items()}
    if None in signature.values():
        return missing("contraste manquant ou instable")
    distances = {}
    for nom, profil in profils.items():
        if (not isinstance(profil, dict) or profil.keys() != signature.keys()
                or any(v not in ("A", "B") for v in profil.values())):
            return missing("profil incomplet")
        distances[nom] = sum(profil[k] != v for k, v in signature.items())
    exacts = [k for k, d in distances.items() if d == 0]
    if len(exacts) != 1:
        return missing("aucune correspondance unique")
    choix = exacts[0]
    if choix in connues:
        return missing("hypothèse déjà présente")
    # Une autre signature à distance 1 deviendrait ex æquo après un retrait.
    if 1 in distances.values():
        return missing("dépendance à un seul contraste")
    return {"statut": "hypothèse synthétique hors liste", "hypothese": choix,
            "contrastes": len(signature), "catalogue": len(profils)}


def demonstration():
    axes = ("x", "y", "z")
    catalogue = {f"DEMO:{i}": dict(zip(axes, signature, strict=True))
                 for i, signature in enumerate(("AAA", "ABB", "BAB", "BBA"), 1)}
    initial = ["DEMO:1", "DEMO:2"]
    reseaux = [exemple(d) for d in ((0, 2), (2, 0), (1, 1))]
    bilan = {}
    for methode in ("solveur", "propagation", "local"):
        comptes = {"hors_liste": 0, "deja_presente": 0, "sans_correspondance": 0,
                   "instables": 0}
        for indices in product(range(3), repeat=3):
            signaux = {k: reseaux[i][methode] for k, i in zip(axes, indices, strict=True)}
            r = proposer(initial, catalogue, signaux)
            if "hypothese" in r:
                comptes["hors_liste"] += 1
            else:
                cle = {"hypothèse déjà présente": "deja_presente",
                       "aucune correspondance unique": "sans_correspondance",
                       "contraste manquant ou instable": "instables"}[r["motif"]]
                comptes[cle] += 1
        bilan[methode] = comptes
    # Les deux fiches hors liste sont interverties sans changer leurs signatures.
    inverse = dict(catalogue)
    inverse["DEMO:3"], inverse["DEMO:4"] = catalogue["DEMO:4"], catalogue["DEMO:3"]
    comparaison = []
    for indices in product(range(3), repeat=3):
        signaux = {k: reseaux[i]["solveur"] for k, i in zip(axes, indices, strict=True)}
        original = proposer(initial, catalogue, signaux)
        modifie = proposer(initial, inverse, signaux)
        comparaison.append((original.get("hypothese"), modifie.get("hypothese")))
    bilan["permutation"] = {
        "changements_abstention": sum((a is None) != (b is None) for a, b in comparaison),
        "propositions_modifiees": sum(bool(a and b and a != b) for a, b in comparaison),
    }
    return bilan


if __name__ == "__main__":
    print(json.dumps(demonstration(), ensure_ascii=False))
