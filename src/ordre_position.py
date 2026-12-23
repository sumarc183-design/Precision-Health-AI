"""Accord ordinal agrégé sur les essais de développement déjà examinés."""
import json
import math
from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean

from src.comparaison_fonction_am import GROUPS, observations, predictions
from src.extension_fonction import REVIEWED, ROOT, eligible, read


def load_assay(name):
    _, accession, offset, _ = REVIEWED[name]
    meta = read(name)
    eligible(meta, name)
    sequence = meta["targetGenes"][0]["targetSequence"]["sequence"]
    raw = (ROOT / "data/controle-am" / f"{accession}.csv").read_bytes()
    scores = predictions(raw, accession, sequence, offset)
    values = observations(name, read(name, scores=True), meta["numVariants"], sequence)
    return values, {k: -scores[k] for k in values}


def by_site(keys):
    sites = defaultdict(list)
    for key in sorted(keys):
        sites[key[1]].append(key)
    return sites.values()


def agreement(values, predictions_by_arm):
    """Chaque bras reçoit exactement les mêmes paires, y compris les ex æquo."""
    missing = {"statut": "données insuffisantes"}
    if not values or not predictions_by_arm:
        return missing
    if any(p.keys() != values.keys() for p in predictions_by_arm.values()):
        return missing
    for series in (values, *predictions_by_arm.values()):
        if any(type(x) not in (int, float) or not math.isfinite(x) for x in series.values()):
            return missing
    sites = by_site(values)
    totals = {arm: Counter() for arm in predictions_by_arm}
    rates = {arm: [] for arm in predictions_by_arm}
    pairs = usable = 0
    for group in sites:
        ordered = [(a, b) if values[a] < values[b] else (b, a)
                   for a, b in combinations(group, 2) if values[a] != values[b]]
        if not ordered:
            continue
        usable += 1
        pairs += len(ordered)
        for arm, scores in predictions_by_arm.items():
            reverse = sum(scores[a] > scores[b] for a, b in ordered)
            ties = sum(scores[a] == scores[b] for a, b in ordered)
            totals[arm].update(inversions=reverse, egalites=ties)
            rates[arm].append(1 - (reverse + ties / 2) / len(ordered))
    coverage = dict(positions=len(sites), comparables=usable, paires=pairs)
    if not usable:
        return {**missing, **coverage}
    return {"statut": "développement", **coverage,
            "bras": {arm: {"accord": mean(rates[arm]), **totals[arm]} for arm in rates}}


def audit():
    results = {}
    for name in REVIEWED:
        try:
            values, am = load_assay(name)
        except FileNotFoundError:
            results[name] = {"statut": "données insuffisantes"}
            continue
        baseline = {k: -int(GROUPS.get(k[0], 0) != GROUPS.get(k[2], 0)) for k in values}
        results[name] = agreement(values, {"am": am, "groupes": baseline})
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False))
