"""Qualité du panel HTS et comparaison en mémoire. Aucun lecteur de matrice."""

import hashlib
import json
import math
from collections import Counter, defaultdict
from statistics import median

from src.controles_hts import MESURE, POSITIF, VEHICULE, centrer_hts, plan_hts
from src.pretraitement_prism import separation
from src.reponse_lignees import evaluate, missing, predict


def panel(lignes):
    """Figer les positions sans choisir de répétition selon les mesures."""
    lignes = [r for r in lignes if r["screen_id"] == "HTS"]
    plaques, conditions = plan_hts(lignes)
    supports = defaultdict(set)
    annotations = defaultdict(set)
    for r in lignes:
        support = r["compound_plate"]
        supports[support].add(r["detection_plate"])
        if r["perturbation_type"] == MESURE:
            annotations[support, r["well"]].add(r.get("dose"))
    if any(len(g) != 3 for g in supports.values()):
        raise ValueError("Trois plaques distinctes requises par support.")
    occurrences = Counter(reps[0][2] for reps in conditions.values())
    sorties = {}
    for cle, reps in conditions.items():
        if (len(reps) != 3 or len(annotations[cle]) != 1
                or annotations[cle] & {None, "", "NA"}):
            raise ValueError("Répétitions manquantes ou condition ambiguë.")
        identifiant = reps[0][2]
        if occurrences[identifiant] == 1:
            sorties[identifiant] = tuple(sorted(c for _, c, _ in reps))
    if not sorties:
        raise ValueError("Aucune position unique.")
    champs = ("detection_plate", "compound_plate", "column_name", "well",
              "perturbation_type", "broad_id", "dose")
    signature = sorted(tuple(r.get(c) for c in champs) for r in lignes)
    empreinte = hashlib.sha256(json.dumps(signature).encode()).hexdigest()
    return (plaques, conditions), dict(supports), dict(sorted(sorties.items())), empreinte


def separation_temoins(vehicules, positifs):
    """Différence des médianes log2 divisée par la dispersion robuste combinée."""
    def resume(valeurs):
        logs = [math.log2(x) for x in valeurs]
        centre = median(logs)
        return centre, 1.4826 * median(abs(x - centre) for x in logs)

    v, dv = resume(vehicules)
    p, dp = resume(positifs)
    largeur = math.hypot(dv, dp)
    return (v - p) / largeur if largeur else None


def agreger(plan, ligne):
    schema, supports, sorties, _ = plan
    resultat = centrer_hts(schema, ligne)
    if "valeurs" not in resultat:
        return resultat
    plaques, _ = schema
    for groupe in supports.values():
        temoins = []
        for role in (VEHICULE, POSITIF):
            if any(len(plaques[p][role]) != 32 for p in groupe):
                return missing("nombre de témoins inattendu")
            temoins.append([ligne[c] for p in groupe for c in plaques[p][role]])
        score = separation_temoins(*temoins)
        if score is None or not math.isfinite(score) or score < 2:
            return missing("séparation des témoins insuffisante")
    valeurs = resultat["valeurs"]
    return {"statut": "panel complet",
            "sorties": [median(valeurs[c] for c in cols) for cols in sorties.values()]}


def preparer(plan, train, reserve, profils, mesures):
    """Métadonnées par origine = (pool, lot de détection). Aucune cible réservée."""
    def blocs(meta):
        if not isinstance(meta, dict) or any(not isinstance(v, tuple) or len(v) != 2
                                             for v in meta.values()):
            return {}
        # Les témoins véhicule sont locaux à chaque origine, sans code partagé.
        return {k: (*v, k) for k, v in meta.items()}

    if not separation(blocs(train), blocs(reserve)):
        return missing("origine ou lot partagé ou absent")
    if (not isinstance(profils, dict) or profils.keys() != train.keys() | reserve.keys()
            or not isinstance(mesures, dict) or mesures.keys() != train.keys()):
        return missing("périmètre des données incohérent")
    sorties = {}
    for origine, ligne in mesures.items():
        r = agreger(plan, ligne)
        if "sorties" not in r:
            return r
        sorties[origine] = r["sorties"]
    resultat = predict({k: profils[k] for k in train}, sorties, {k: profils[k] for k in reserve})
    if resultat["statut"] == "prédictions":
        resultat["panel"] = list(plan[2])
        resultat["plan_sha256"] = plan[3]
    return resultat


def comparer(plan, predictions, mesures):
    if (not isinstance(predictions, dict) or predictions.get("panel") != list(plan[2])
            or predictions.get("plan_sha256") != plan[3]
            or not isinstance(mesures, dict) or set(predictions.get("origines", [])) != mesures.keys()):
        return missing("panel ou origines non concordants")
    verite = {}
    for origine, ligne in mesures.items():
        r = agreger(plan, ligne)
        if "sorties" not in r:
            return r
        verite[origine] = r["sorties"]
    return evaluate(predictions, verite)


def exemple():
    lignes = []
    for plaque in "123":
        for i, role in enumerate([VEHICULE] * 32 + [POSITIF] * 32 + [MESURE] * 2):
            lignes.append(dict(screen_id="HTS", detection_plate=plaque, compound_plate="S",
                               column_name=f"{plaque}-{i}", well=str(i),
                               perturbation_type=role, broad_id=f"ID{i}", dose="fictif"))
    return lignes


def fictive(x):
    ligne = {}
    for r in exemple():
        i = int(r["well"])
        base = int(r["detection_plate"])
        effet = ((i % 2 - 0.5) - 4 * (i >= 32)) if i < 64 else (x if i == 64 else -x)
        ligne[r["column_name"]] = 2 ** (base + effet)
    return ligne


def demo():
    plan = panel(exemple())
    train = {k: ("P", "D") for k in "ABCD"}
    reserve = {k: ("Q", "E") for k in "XY"}
    x = dict(zip("ABCDXY", [-2, -1, 1, 2, -0.5, 0.5]))
    predictions = preparer(plan, train, reserve, {k: [v] for k, v in x.items()},
                           {k: fictive(x[k]) for k in train})
    return {nom: comparer(plan, predictions, {k: fictive(signe * x[k]) for k in reserve})
            for nom, signe in (("fictif_stable", 1), ("fictif_inverse", -1))}


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, allow_nan=False, indent=2))
