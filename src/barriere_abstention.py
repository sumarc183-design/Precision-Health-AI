"""Vérifie les sorties déjà produites, sans relancer les quinze loci."""

import json
import re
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


SOURCES_RETRAITS = {
    "sans_condition": "clinvar",
    "sans_mane": "vep",
    "sans_association": "opentargets",
}


def _traces_invalides(traces, references):
    """Si des empreintes sont fournies, chaque retrait doit changer sa seule source."""
    def conforme(valeurs):
        return (isinstance(valeurs, dict) and set(valeurs) == set(SOURCES_RETRAITS.values())
                and all(isinstance(v, str) and re.fullmatch(r"[a-f0-9]{64}", v)
                        for v in valeurs.values()))

    for cas in references:
        intact = traces.get((cas, "complet"))
        if not conforme(intact):
            yield (cas, "complet")
            continue
        for mode, source in SOURCES_RETRAITS.items():
            essai = traces.get((cas, mode))
            if not conforme(essai) or {k for k in intact if intact[k] != essai[k]} != {source}:
                yield (cas, mode)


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
    traces = {}
    for row in rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in ("cas", "mode")):
            raise ValueError("Identifiant ou mode du contrôle illisible.")
        key = (row["cas"], row["mode"])
        if key not in expected or key in seen:
            raise ValueError("Contrôle inattendu ou dupliqué.")
        seen.add(key)
        _, mode = key
        if mode != "historique" and "empreintes" in row:
            traces[key] = row["empreintes"]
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
    if traces:
        invalid.extend((set(_traces_invalides(traces, references)) & seen) - set(invalid))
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
