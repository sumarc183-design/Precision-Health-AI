"""Vérification des provenances déclarées, sans lecture des maladies attendues."""

import re
from collections.abc import Mapping


def _references(source):
    """Les publications et les organismes doivent partager un référentiel commun."""
    refs = set()
    if not isinstance(source, Mapping):
        return refs, False
    complete = True
    for field in ("pmids", "organismes"):
        values = source.get(field)
        if not isinstance(values, list) or not values:
            complete = False
            continue
        for value in values:
            text = value.strip().casefold() if isinstance(value, str) else ""
            if field == "pmids":
                text = text.removeprefix("pmid:").strip()
                if not re.fullmatch(r"[1-9][0-9]*", text):
                    complete = False
                    continue
            elif not re.fullmatch(r"[a-z0-9][a-z0-9_.-]*:[a-z0-9_.-]+", text):
                complete = False
                continue
            refs.add((field, text))
    return refs, complete and len(_namespaces(refs)) == 1


def _namespaces(refs):
    return {value.split(":", 1)[0] for field, value in refs if field == "organismes"}


def comparable(left, right):
    """Un identifiant distinct ne tranche rien si les référentiels diffèrent."""
    a, b = _namespaces(left), _namespaces(right)
    # Une liste absente est déjà attribuée à sa propre source par _references.
    return not a or not b or a == b


def check_provenance(pairs, evidence=()):
    """Une ligne par couple mesuré. Aucune exclusion en fonction du résultat."""
    expected = {(case["gene"], case["variant"]) for case, _ in pairs}
    by_key = {}
    for row in evidence:
        key = (row.get("gene"), row.get("variant"))
        if key not in expected or key in by_key:
            raise ValueError("Provenance étrangère aux cas mesurés ou dupliquée.")
        by_key[key] = row

    overlaps, gaps = [], []
    for case, _ in pairs:
        key = (case["gene"], case["variant"])
        row = by_key.get(key, {})
        truth, complete = _references(row.get("uniprot"))
        missing = [] if complete else ["uniprot"]
        for engine in ("clinvar", "opentargets"):
            refs, complete = _references(row.get(engine))
            if not complete or not comparable(truth, refs):
                missing.append(engine)
            common = sorted(truth & refs)
            if common:
                overlaps.append({
                    "gene": key[0], "variant": key[1], "source": engine,
                    "references": [f"{field}/{item}" for field, item in common],
                })
        if missing:
            gaps.append({"gene": key[0], "variant": key[1], "sources": missing})
    return {"effectif": len(pairs), "recouvrements": overlaps, "lacunes": gaps}
