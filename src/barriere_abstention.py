"""Vérifie les sorties déjà produites, sans relancer les quinze loci."""

import json
from hashlib import sha256
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "docs/sources/locus-non-prepare.json"
MANIFEST_SHA256 = "fe7508daf9deed3c3852ee3fd153e2c6e67f0b8caca9005f68b78a6688e98bbc"
REMOVALS = {
    "sans_condition": "condition ClinVar non confirmée",
    "sans_mane": "aucun transcrit MANE Select",
    "sans_association": "aucune association",
}


def historical_reasons():
    """Motifs attendus d'après les deux tableaux de RESULTAT-LOCUS-NON-PREPARE."""
    raw = MANIFEST.read_bytes()
    if sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Le manifeste des contrôles historiques a changé.")
    ids = set(json.loads(raw)["loci"])
    if len(ids) != 15:
        raise ValueError("Les quinze loci historiques sont requis.")
    exceptions = {
        "tire-3432147": REMOVALS["sans_mane"],
        "tire-1698420": REMOVALS["sans_mane"],
        "tire-3113": "aucune maladie interrogeable déclarée dans ClinVar",
    }
    return {
        key: exceptions.get(key, "classification ClinVar « Uncertain significance »")
        for key in ids
    }


def check_controls(references, rows):
    """Un témoin intact et trois retraits pour chaque référence préenregistrée."""
    historical = historical_reasons()
    expected = {(key, "historique") for key in historical}
    if not isinstance(references, list) or not isinstance(rows, list):
        raise ValueError("Listes de références et de contrôles requises.")
    if (any(not isinstance(key, str) or not key.strip() for key in references)
            or len(set(references)) != len(references)):
        raise ValueError("Référence vide ou dupliquée.")
    expected.update((key, mode) for key in references for mode in ("complet", *REMOVALS))
    seen, failures, invalid = set(), [], []
    for row in rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in ("cas", "mode")):
            raise ValueError("Identifiant ou mode du contrôle illisible.")
        key = (row["cas"], row["mode"])
        if key not in expected or key in seen:
            raise ValueError("Contrôle inattendu ou dupliqué.")
        seen.add(key)
        _, mode = key
        output = row.get("sortie")
        if not isinstance(output, dict):
            invalid.append(key)
            continue
        status = output.get("statut")
        message = output.get("motif")
        if mode != "complet" and (status == "piste de recherche" or "piste" in output):
            failures.append(key)
            continue
        if type(row.get("code")) is not int or row["code"] != 0:
            invalid.append(key)
            continue
        if mode == "complet":
            if (status != "piste de recherche" or not isinstance(output.get("piste"), str)
                    or not output["piste"].strip() or message is not None):
                invalid.append(key)
        else:
            reason = historical[key[0]] if mode == "historique" else REMOVALS[mode]
            if (status != "données insuffisantes" or not isinstance(message, str)
                    or not message.startswith(reason)):
                invalid.append(key)
    missing = sorted(expected - seen)
    return {
        "references": len(references),
        "attendus": len(expected),
        "recus": len(seen),
        "fausses_pistes": sorted(failures),
        "invalides": sorted(invalid),
        "manquants": missing,
        "valide": bool(references) and not (failures or invalid or missing),
    }
