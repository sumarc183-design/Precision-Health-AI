"""Pilote synthétique de prédiction multiréponse, sans données externes."""
import json

import numpy as np


def missing(reason):
    return {"statut": "données insuffisantes", "motif": reason}


def matrix(rows, keys):
    if not isinstance(rows, dict) or set(rows) != set(keys):
        return None
    try:
        table = np.asarray([rows[key] for key in keys], dtype=object)
    except ValueError:
        return None
    if (table.ndim != 2 or not table.shape[1]
            or any(type(value) not in (int, float) for value in table.flat)):
        return None
    try:
        values = table.astype(float)
    except OverflowError:
        return None
    return values if np.isfinite(values).all() else None


def predict(train_profiles, train_responses, new_profiles):
    """Les clés sont les origines. Les réponses des nouvelles origines sont absentes."""
    if not isinstance(train_profiles, dict) or not isinstance(new_profiles, dict):
        return missing("profils absents")
    keys = [*train_profiles, *new_profiles]
    if (len(train_profiles) < 2 or not new_profiles
            or any(not isinstance(k, str) or not k or k.strip() != k for k in keys)
            or len({k.casefold() for k in keys}) != len(keys)):
        return missing("origines absentes, ambiguës ou partagées")
    train, new = sorted(train_profiles), sorted(new_profiles)
    x = matrix(train_profiles, train)
    y = matrix(train_responses, train)
    z = matrix(new_profiles, new)
    if x is None or y is None or z is None or x.shape[1] != z.shape[1]:
        return missing("matrices incomplètes ou incompatibles")
    center, scale = x.mean(axis=0), x.std(axis=0)
    keep = scale > 0
    if not keep.any():
        return missing("aucune variation dans les profils d’apprentissage")
    x = (x[:, keep] - center[keep]) / scale[keep]
    z = (z[:, keep] - center[keep]) / scale[keep]
    avg = y.mean(axis=0)
    # Forme duale. La taille du système dépend du nombre d’origines.
    weights = np.linalg.solve(x @ x.T + np.eye(len(x)), y - avg)
    predicted = avg + (z @ x.T) @ weights
    neighbors = []
    for row in z:
        distance = np.sum((x - row) ** 2, axis=1)
        neighbors.append(y[distance == distance.min()].mean(axis=0))
    arms = {"moyenne": np.broadcast_to(avg, predicted.shape),
            "voisin": np.asarray(neighbors), "regression": predicted}
    if not all(np.isfinite(v).all() for v in arms.values()):
        return missing("prédiction non finie")
    return {"statut": "prédictions", "origines": new,
            "bras": {k: v.tolist() for k, v in arms.items()}}


def evaluate(predictions, observed):
    """Comparer sur le panel complet, après le calcul des trois prédictions."""
    if not isinstance(predictions, dict) or predictions.get("statut") != "prédictions":
        return missing("prédictions absentes")
    keys = predictions.get("origines")
    if (not isinstance(keys, list) or not keys or any(not isinstance(k, str) or not k.strip()
                                                     for k in keys)
            or len({k.strip().casefold() for k in keys}) != len(keys)):
        return missing("origines non vérifiables")
    truth = matrix(observed, keys)
    arms = predictions.get("bras")
    if truth is None or not isinstance(arms, dict) or set(arms) != {"moyenne", "voisin", "regression"}:
        return missing("panel ou référence incomplet")
    errors = {}
    for name, rows in arms.items():
        if not isinstance(rows, list) or len(rows) != len(keys):
            return missing("nombre de prédictions incompatible")
        values = matrix(dict(zip(keys, rows)), keys)
        if values is None or values.shape != truth.shape:
            return missing("prédictions et mesures incompatibles")
        errors[name] = np.abs(values - truth).mean(axis=1)
    return {"statut": "comparaison descriptive", "origines": len(keys),
            "composes": truth.shape[1],
            "erreur_absolue_moyenne": {k: float(v.mean()) for k, v in errors.items()},
            "ecarts_apparies": {k: float((errors["regression"] - errors[k]).mean())
                               for k in ("moyenne", "voisin")}}


def demo():
    # Relations fictives fixées sans collecte ni apprentissage externe.
    x = {"A": [-2], "B": [-1], "C": [1], "D": [2]}
    y = {"A": [-2, 2], "B": [-1, 1], "C": [1, -1], "D": [2, -2]}
    prediction = predict(x, y, {"E": [-0.5], "F": [0.5]})
    linear = {"E": [-0.5, 0.5], "F": [0.5, -0.5]}
    reversed_sign = {"E": [0.5, -0.5], "F": [-0.5, 0.5]}
    return {"portee": "contrôle synthétique", "relation_stable": evaluate(prediction, linear),
            "relation_inversee": evaluate(prediction, reversed_sign)}


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2, allow_nan=False))
