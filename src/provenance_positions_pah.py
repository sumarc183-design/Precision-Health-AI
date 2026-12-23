"""Contrôle bibliographique hors du résidu 408, développement PAH uniquement."""

import json
import re

from src.recouvrement_pah import DATA, FILES, publications, verified


def comparer(features, uniprot, clinvar):
    """Compter chaque publication une fois, même citée par plusieurs variants."""
    autres = set()
    vus = set()
    exclus = sans_reference = 0
    manque = {"statut": "données insuffisantes", "independance_etablie": False}
    for feature in features:
        if feature.get("type") != "Natural variant":
            continue
        identifiant = feature.get("featureId")
        if not identifiant or identifiant in vus:
            return manque
        vus.add(identifiant)
        lieu = feature.get("location") or {}
        debut, fin = (lieu.get(k, {}).get("value") for k in ("start", "end"))
        if type(debut) is not int or type(fin) is not int or not 0 < debut <= fin:
            return manque
        if debut <= 408 <= fin:
            exclus += 1
            continue
        refs = {e.get("id") for e in feature.get("evidences", [])
                if e.get("source") == "PubMed"}
        sans_reference += not refs
        autres.update(refs)
    if (not exclus or not autres or not uniprot or not clinvar
            or any(not isinstance(p, str) or not re.fullmatch(r"[1-9][0-9]*", p)
                   for p in autres | uniprot | clinvar)):
        return manque
    communs = autres & (uniprot | clinvar)
    return {
        "statut": "recouvrement détecté" if communs else "données insuffisantes",
        "independance_etablie": False,
        "exclus": exclus, "autres_variants": len(vus) - exclus,
        "sans_pubmed": sans_reference, "publications_distinctes": len(autres),
        "communs_uniprot": sorted(autres & uniprot),
        "communs_clinvar": sorted(autres & clinvar),
        "communs_aux_trois": sorted(autres & uniprot & clinvar),
    }


def audit():
    def lire(nom):
        return verified(DATA / nom, FILES[nom])

    try:
        fiche = lire("controle-pah/P00439.json")
        u, c = publications(fiche, lire("clinvar-577.json"), lire("controle-pah/elink-577.json"))
    except FileNotFoundError:
        return {"statut": "données insuffisantes", "independance_etablie": False}
    return comparer(fiche["features"], u, c)


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
