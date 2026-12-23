"""Comparaison exploratoire locale, séparée du pilote de classement."""
import csv
import hashlib
import io
import json
import math
import statistics

from src.extension_fonction import AMINO, REVIEWED, ROOT, eligible, measured, read

DIGESTS = {
    "P22681": "a02ed81d257dca4ad6ee96789737a50cbe92b2b6703bfe5722dab89c2d5f8e49",
    "P51787": "9842805124a91f5d73be18898c6d5b04342990489a0fb2a8c9194be3b3cc66e2",
}
GROUPS = {"D": -1, "E": -1, "K": 1, "R": 1}


def predictions(raw, accession, sequence, offset):
    if hashlib.sha256(raw).hexdigest() != DIGESTS[accession]:
        raise ValueError("Empreinte AlphaMissense incorrecte")
    expected = {(ref, pos, alt) for pos, ref in enumerate(sequence, offset + 1)
                for alt in AMINO.values() if ref != alt}
    scores = {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf8"))):
        code = row["protein_variant"]
        pos = int(code[1:-1])
        if not offset < pos <= offset + len(sequence):
            continue
        key = code[0], pos, code[-1]
        value = float(row["am_pathogenicity"])
        if key not in expected or key in scores or not 0 <= value <= 1:
            raise ValueError("Substitution incompatible, dupliquée ou invalide")
        scores[key] = value
    if scores.keys() != expected:
        raise ValueError("Segment AlphaMissense incomplet")
    return scores


def observations(name, text, count, sequence):
    keys = measured(text, name, count, sequence)
    offset = REVIEWED[name][2]
    selected = {f"p.{ref}{pos-offset}{alt}": (AMINO[ref], pos, AMINO[alt])
                for ref, pos, alt in keys}
    result = {}
    for row in csv.DictReader(io.StringIO(text)):
        key = selected.get(row["hgvs_pro"])
        if key is not None:
            if key in result or row["score"] in ("NA", ""):
                raise ValueError("Mesure ambiguë")
            result[key] = float(row["score"])
    if len(result) != len(keys):
        raise ValueError("Mesure manquante")
    return result


def compare(values, scores):
    if not values.keys() <= scores.keys():
        raise ValueError("Appariement incomplet")
    keys = sorted(values)
    observed = [values[k] for k in keys]
    predicted = [scores[k] for k in keys]
    simple = [int(GROUPS.get(a, 0) != GROUPS.get(b, 0)) for a, _, b in keys]
    if (len(keys) < 2 or not all(math.isfinite(x) for x in observed + predicted)
            or any(len(set(series)) < 2 for series in (observed, predicted, simple))):
        return {"statut": "données insuffisantes", "effectif": len(keys)}
    return {"statut": "développement", "effectif": len(keys),
            "rho_am": statistics.correlation(predicted, observed, method="ranked"),
            "rho_reference": statistics.correlation(simple, observed, method="ranked")}


def audit():
    results = {}
    for name, (_, accession, offset, _) in REVIEWED.items():
        try:
            meta = read(name)
            eligible(meta, name)
            sequence = meta["targetGenes"][0]["targetSequence"]["sequence"]
            raw = (ROOT / "data/controle-am" / f"{accession}.csv").read_bytes()
            scores = predictions(raw, accession, sequence, offset)
            values = observations(name, read(name, scores=True), meta["numVariants"], sequence)
            results[name] = compare(values, scores)
        except FileNotFoundError:
            results[name] = {"statut": "données insuffisantes"}
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False))
