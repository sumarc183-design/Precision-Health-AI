"""Contrôle d'attribution avant une recherche hors liste sur fiches fictives."""

import json
import re
from datetime import date
from hashlib import sha256
from itertools import permutations

from src.hypotheses_hors_liste import proposer
from src.provenance_objectif_b import _references, comparable
from src.reponse_lignees import missing


def _sans_doublon(paires):
    objet = dict(paires)
    if len(objet) != len(paires):
        raise ValueError("Clé JSON dupliquée.")
    return objet


def _fiche(brut):
    if not isinstance(brut, bytes):
        raise ValueError("Archive absente.")
    obj = json.loads(brut.decode("utf8"), object_pairs_hook=_sans_doublon)
    if not isinstance(obj, dict):
        raise ValueError("Objet attendu.")
    return obj


def _date(valeur):
    if not isinstance(valeur, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valeur):
        raise ValueError("Date invalide.")
    return date.fromisoformat(valeur)


def verifier(registre, empreinte, archives, profils):
    """Le registre de référence doit être figé séparément du catalogue soumis."""
    if not isinstance(registre, bytes) or sha256(registre).hexdigest() != empreinte:
        raise ValueError("Empreinte du registre incorrecte.")
    plan = _fiche(registre)
    if set(plan) != {"limite", "sources", "fiches", "liste"}:
        raise ValueError("Registre incomplet.")
    limite = _date(plan["limite"])
    attendues = plan["fiches"]
    if (not all(isinstance(d, dict) and d for d in (attendues, archives, profils))
            or not attendues.keys() == archives.keys() == profils.keys()):
        raise ValueError("Inventaire différent du registre.")
    sources = plan["sources"]
    if not isinstance(sources, dict) or set(sources) != {"uniprot", "clinvar", "opentargets"}:
        raise ValueError("Références de comparaison incomplètes.")
    comparateurs = [_references(src) for src in sources.values()]
    verifies = {}
    for cle, digest in attendues.items():
        brut = archives[cle]
        if (not re.fullmatch(r"DEMO:[A-Z0-9]+", cle) or not isinstance(brut, bytes)
                or sha256(brut).hexdigest() != digest):
            raise ValueError("Identifiant ou empreinte de fiche invalide.")
        fiche = _fiche(brut)
        if (set(fiche) != {"id", "profil", "date", "references", "version", "licence"}
                or fiche["id"] != cle or _date(fiche["date"]) > limite
                or not all(isinstance(fiche[k], str) and fiche[k].strip()
                           for k in ("version", "licence"))):
            raise ValueError("Attribution ou version invalide.")
        if (not isinstance(fiche["profil"], dict) or not fiche["profil"]
                or any(v not in ("A", "B") for v in fiche["profil"].values())
                or fiche["profil"] != profils[cle]):
            raise ValueError("Le profil diffère de sa fiche.")
        refs, ok = _references(fiche["references"])
        if not ok or any(not valide or not comparable(refs, autres) or refs & autres
                         for autres, valide in comparateurs):
            raise ValueError("Références incomplètes, incompatibles ou partagées.")
        verifies[cle] = fiche["profil"]
    return plan["liste"], verifies


def rechercher(registre, empreinte, archives, profils, signaux):
    try:
        liste, controles = verifier(registre, empreinte, archives, profils)
    except ValueError as exc:
        return missing(str(exc))
    return proposer(liste, controles, signaux)


def _encoder(objet):
    return json.dumps(objet, sort_keys=True, separators=(",", ":")).encode()


def exemple():
    """Les identifiants de publication et d'organisme sont des marqueurs de test."""
    def references(i):
        return {"pmids": [str(i)], "organismes": [f"demo:{i}"]}

    profils = {f"DEMO:{i}": dict(zip("xyz", s, strict=True))
               for i, s in enumerate(("AAA", "ABB", "BAB", "BBA"), 1)}
    archives = {k: _encoder(dict(id=k, profil=p, date="2026-01-01",
                                 version="fictive-1", licence="exemple synthétique",
                                 references=references(i)))
                for i, (k, p) in enumerate(profils.items(), 1)}
    sources = {k: references(i) for i, k in enumerate(("uniprot", "clinvar", "opentargets"), 5)}
    plan = dict(limite="2026-01-02", liste=["DEMO:1", "DEMO:2"], sources=sources,
                fiches={k: sha256(v).hexdigest() for k, v in archives.items()})
    return _encoder(plan), archives, profils


def audit():
    registre, archives, profils = exemple()
    signaux = {k: dict(statut="contraste stable", axe=a, minimum=v, maximum=v)
               for k, a, v in (("x", "B", -0.2), ("y", "A", 0.2), ("z", "B", -0.2))}
    refus = acceptes = 0
    for ordre in permutations(profils.values()):
        soumis = dict(zip(profils, ordre, strict=True))
        r = rechercher(registre, EMPREINTE, archives, soumis, signaux)
        if soumis != profils:
            refus += r.get("motif") == "Le profil diffère de sa fiche."
        else:
            acceptes += r.get("hypothese") == "DEMO:3"
    return dict(permutations_refusees=refus, temoin_intact=acceptes, passage_autorise=False)


EMPREINTE = "41a2d59784f6b7b9b9d92161813372656769baee928e1071bf871b5d334cc178"

if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False))
