"""Contrôle structurel CIViC sans sens de réponse ni classement."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path

PAGES = {
    "A00.json": "d47b5b0cc8c3f352b63a74adfa08f749db3fbe11cf67b86cd2d8f36714ac29ba",
    "A01.json": "a56d91a2b6af47c33043fd03b8cb20013b6a6b54c2d2c8147ce0bf203f7863ab",
    "B00.json": "7e43307024fef1fdb09d9fd3bf2703973d09b9d6e0c1676f9911e90a98596d9b",
    "B01.json": "bd13b516460d5803c1b28a44081c0b135bbbcd5aac599ed0f7208ced4e0dee03",
    "B02.json": "c64533e437fa9e43f80fc1999020754d55ffa5825a2bcd05b3c64421b46874e6",
    "B03.json": "f5b358e57d64101ac97dbc56f78bc970af1d1adcfe385b5ff4a2924e9f9b3c42",
    "B04.json": "aa4328de89859c2d90affe32877ae035ba214719499dadb3d822efcd50cf9e90",
    "B05.json": "4f41611f43cc673cade1bb5d2cf4ed1ef6698e25950a5530827828217c053fe1",
    "B06.json": "2a16c25110fbef31f714308e3cec6466dc97eaa4961473775b6a0c3467e10559",
    "B07.json": "9bbd7bd20c8a9b4adad162a97875281e4614eb0932576bf02a4470a8201eef28",
    "B08.json": "9b5d6d2ebf5669595ed92e1f27a8d829c0e392b8ab1c427d39ec63ca860f4ae5"
}


def lire(dossier):
    lignes = []
    for nom, sha in PAGES.items():
        raw = (dossier / nom).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(f"Empreinte CIViC incorrecte pour {nom}")
        lignes.extend(json.loads(raw)["data"]["evidenceItems"]["nodes"])
    if len(lignes) != 1013:
        raise ValueError("Instantané incomplet.")
    return lignes


def periode(source):
    an, mois = source["publicationYear"], source["publicationMonth"]
    if an is None or (an == 2025 and mois is None):
        return "inconnue"
    return "apres" if an > 2025 or (an == 2025 and mois > 3) else "avant"


def essais(source):
    return {t["nctId"] for t in source["clinicalTrials"] if t.get("nctId")}


def bilan(lignes):
    if len({r["id"] for r in lignes}) != len(lignes):
        raise ValueError("Fiche CIViC dupliquée.")
    groupes = defaultdict(list)
    for r in lignes:
        groupes[periode(r["source"])].append(r)
    anciens = {n for r in groupes["avant"] for n in essais(r["source"])}
    recentes = groupes["apres"]
    simples = [r for r in recentes if len(r["therapies"]) == 1]
    couples = defaultdict(set)
    for r in simples:
        cle = (r["molecularProfile"]["id"], r["disease"]["id"])
        couples[cle].add(r["therapies"][0]["id"])
    comparables = [r for r in simples if len(couples[
        (r["molecularProfile"]["id"], r["disease"]["id"])]) >= 2]
    return {
        "avant_ou_le_31_mars": len(groupes["avant"]),
        "date_indeterminee": len(groupes["inconnue"]),
        "apres": len(recentes),
        "sources_apres": len({r["source"]["id"] for r in recentes}),
        "une_therapie": len(simples),
        "sources_une_therapie": len({r["source"]["id"] for r in simples}),
        "fiches_simples_sans_nct": sum(not essais(r["source"]) for r in simples),
        "fiches_simples_nct_anterieur": sum(bool(essais(r["source"]) & anciens)
                                           for r in simples),
        "profils_maladies": len(couples),
        "groupes_comparables_au_plus": sum(len(ids) >= 2 for ids in couples.values()),
        "fiches_groupes_comparables": len(comparables),
        "sources_groupes_comparables": len({r["source"]["id"] for r in comparables}),
        "nct_groupes_comparables": len({n for r in comparables for n in essais(r["source"])}),
        "independance": "données insuffisantes",
    }


if __name__ == "__main__":
    try:
        resultat = bilan(lire(Path("data/controle-civic/metadata-2503")))
    except FileNotFoundError:
        resultat = {"statut": "données insuffisantes"}
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
