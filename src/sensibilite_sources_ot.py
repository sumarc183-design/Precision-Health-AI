"""Sensibilité documentaire sur deux témoins connus, sans tirage ni API."""

import json
from hashlib import sha256

from src.check_annotation_demo import HBS, PAH, abstention, valid_score
from src.classement_moteurs_1_2 import InsufficientData, normalise_identifier
from src.sources_candidats_ot import FOLDER, TARGETS, describe


def soutiens(lignes):
    """Le calcul ne reçoit ni la cible attendue ni les scores globaux."""
    resultat = {}
    for ident, scores in lignes:
        cle = normalise_identifier(ident)
        if cle in resultat:
            raise ValueError("Candidate dupliquée.")
        if not isinstance(scores, list) or not scores:
            raise InsufficientData("Sources absentes.")
        vus, retenus = set(), set()
        for item in scores:
            nom = item.get("id") if isinstance(item, dict) else None
            if not isinstance(nom, str) or not nom.strip() or not valid_score(item.get("score")):
                raise InsufficientData("Source incomplète.")
            nom = nom.strip().casefold()
            if nom in vus:
                raise ValueError("Source dupliquée.")
            vus.add(nom)
            if (item["score"] > 0 and nom not in {"eva", "uniprot"}
                    and not nom.startswith(("uniprot_", "eva_"))):
                retenus.add(nom)
        resultat[cle] = retenus
    return resultat


def intervalle(profils, cible, retrait=None):
    """Bornes des ex æquo sans réinjecter l'ordre du fournisseur."""
    scores = {k: len(v - {retrait}) for k, v in profils.items()}
    n = scores.get(cible, 0)
    if not n:
        return None
    return [1 + sum(x > n for x in scores.values()), sum(x >= n for x in scores.values())]


def comparer(lignes, attendu):
    try:
        profils = soutiens(lignes)
        cible = normalise_identifier(attendu)
    except InsufficientData as exc:
        return abstention(str(exc))
    if cible not in profils:
        return abstention("cible hors des candidates")
    rang = intervalle(profils, cible)
    sources = set().union(*profils.values())
    par_source = {s: intervalle(profils, cible, s) for s in sorted(sources)}
    essais = list(par_source.values())
    disponibles = [v for v in essais if v is not None]
    return {
        "statut": "développement" if rang else "données insuffisantes",
        "candidates": len(profils), "rang_open_targets": list(profils).index(cible) + 1,
        "sans_soutien": sum(not v for v in profils.values()),
        "soutiens_cible": len(profils[cible]), "rang_par_nombre_de_sources": rang,
        "rangs_par_retrait": par_source, "retraits": len(essais), "abstentions_apres_retrait": essais.count(None),
        "bornes_apres_retrait": ([min(v[0] for v in disponibles), max(v[1] for v in disponibles)]
                                 if disponibles else None),
    }


def audit():
    archives = {}
    for symbole, (_, empreinte) in TARGETS.items():
        brut = (FOLDER / f"{symbole.lower()}.json").read_bytes()
        if sha256(brut).hexdigest() != empreinte:
            raise ValueError("Empreinte Open Targets incorrecte.")
        archives[symbole] = brut
    bilan = {}
    for symbole, cas in (("HBB", HBS), ("PAH", PAH)):
        corps = json.loads(archives[symbole])
        candidats = describe(corps, symbole)["candidates"]
        lignes = corps["data"]["target"]["associatedDiseases"]["rows"]
        entrees = [(c["id"], r["datasourceScores"])
                   for c, r in zip(candidats, lignes, strict=True)]
        bilan[symbole] = comparer(entrees, cas.disease_id)
    return bilan


if __name__ == "__main__":
    try:
        sortie = audit()
    except (FileNotFoundError, InsufficientData):
        sortie = abstention("archives de développement absentes ou incomplètes")
    print(json.dumps(sortie, ensure_ascii=False))
