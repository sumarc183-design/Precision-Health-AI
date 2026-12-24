"""Présélection documentaire sans valeurs observées, patients, maladies ni rangs."""

from collections.abc import Mapping

from src.provenance_objectif_b import _references, comparable


def screen(expected, candidate, sources):
    """Ne rend jamais de verdict d'indépendance ni d'autorisation de calcul."""
    missing = {"statut": "données insuffisantes"}
    if not all(isinstance(item, Mapping) for item in (expected, candidate, sources)):
        return missing
    task = expected.get("objectif")
    if task == "capacite_aval":
        fields = {"gene", "reaction", "sens", "contexte", "contraste"}
        required = {"modele", "choix_des_reactions"}
        origin = "mesure_experimentale"
    elif task == "phenotype_variant":
        fields = {"gene", "variant"}
        required = {"uniprot", "clinvar", "opentargets"}
        origin = "observation_variant"
    else:
        return missing
    keys = fields | {"objectif"}
    if set(expected) != keys or set(candidate) != keys | {"origine", "references"}:
        return missing
    if any(not isinstance(expected[k], str) or not expected[k].strip() for k in keys):
        return missing
    if candidate["origine"] != origin or any(candidate[k] != expected[k] for k in keys):
        return missing
    if not required <= sources.keys():
        return missing
    refs, complete = _references(candidate["references"])
    if not complete:
        return missing
    overlaps, gaps = [], []
    for name, source in sources.items():
        known, valid = _references(source)
        if not valid or not comparable(refs, known):
            gaps.append(name)
        if known & refs:
            overlaps.append(name)
    if overlaps or gaps:
        return {**missing, "recouvrements": sorted(overlaps), "lacunes": sorted(gaps)}
    return {"statut": "revue manuelle requise"}
