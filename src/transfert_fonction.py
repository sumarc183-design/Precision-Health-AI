"""Transfert exploratoire entre deux gènes de développement. Sortie agrégée."""
import json
from collections import defaultdict
from itertools import combinations, groupby
from statistics import median

from src.ordre_position import REVIEWED, agreement, by_site, load_assay

SOURCE = {"00000716-a-1": "00001320-a-1",
          "00001319-a-1": "00000716-a-1",
          "00001320-a-1": "00000716-a-1"}


def baseline(source, keys):
    buckets = defaultdict(list)
    for (ref, _, alt), value in source.items():
        buckets[ref, alt].append(value)
    typical = {key: median(rows) for key, rows in buckets.items()}
    fallback = median(source.values())
    result = {}
    missing = 0
    for key in keys:
        pair = key[0], key[2]
        missing += pair not in typical
        result[key] = typical.get(pair, fallback)
    return result, missing


def ranks(group, scores):
    """Double du rang moyen pour conserver exactement les ex æquo."""
    positions = {}
    start = 1
    for _, tied in groupby(sorted(group, key=scores.get), key=scores.get):
        members = list(tied)
        for key in members:
            positions[key] = 2 * start + len(members) - 1
        start += len(members)
    return positions


def combine(am, other):
    fused = {}
    comparable = conflicts = 0
    for group in by_site(am):
        left, right = ranks(group, am), ranks(group, other)
        for key in group:
            fused[key] = left[key] + right[key]
        for a, b in combinations(group, 2):
            product = (left[a] - left[b]) * (right[a] - right[b])
            comparable += product != 0
            conflicts += product < 0
    return fused, {"paires_sans_egalite": comparable, "sens_opposes": conflicts}


def compare(source_name, target_name, source, values, am):
    if REVIEWED[source_name][0] == REVIEWED[target_name][0]:
        raise ValueError("Le gène de référence doit être distinct")
    if not source or not values or values.keys() != am.keys():
        return {"statut": "données insuffisantes"}
    simple, missing = baseline(source, am.keys())
    fused, conflicts = combine(am, simple)
    summary = agreement(values, {"am": am, "mediane": simple, "fusion": fused})
    return {**summary, "replis": missing, "substitutions": len(am), **conflicts}


def audit():
    assays = {}
    for name in REVIEWED:
        try:
            assays[name] = load_assay(name)
        except FileNotFoundError:
            continue
    results = {}
    for target, source in SOURCE.items():
        if target not in assays or source not in assays:
            results[target] = {"statut": "données insuffisantes"}
            continue
        results[target] = compare(source, target, assays[source][0], *assays[target])
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False))
