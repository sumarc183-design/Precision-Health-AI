"""Métadonnées PRISM 19Q4 v4 uniquement, sans lecture des réponses."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

SHA256 = {
    "primary-screen-cell-line-info.csv": "c17174f48264fea0adb3eb4b2b1f2daf61b83999b0db6e4965338e3bd6a9fde2",
    "primary-screen-pooling-info.csv": "e25f81ebd90d01f7f770fb5ea5ce3115c4e2a71e80a437449c92f7c5d53b8a85",
    "primary-screen-replicate-collapsed-treatment-info.csv": "d649f207a437c9e9910572c5023d02f68a77c946f6e972c998b057160a3505e6",
    "secondary-screen-cell-line-info.csv": "b93436b5f4bcf5fd14589697be4ca8f99ffd99d639223080380bc514c3718d27",
    "secondary-screen-pooling-info.csv": "73c4aa555eef63b277a3badbc7ea4dcba05c9c12e2190e373c5a1fda322377f1",
    "secondary-screen-replicate-collapsed-treatment-info.csv": "9d0d1fb4faa87a63cd84965ec5e2b55a9df5680520a41b029abb679cfd4384f7"
}


def lire(dossier, nom):
    brut = (dossier / nom).read_bytes()
    if hashlib.sha256(brut).hexdigest() != SHA256[nom]:
        raise ValueError(f"Empreinte invalide pour {nom}")
    return csv.DictReader(io.StringIO(brut.decode("utf-8-sig"), newline=""))


def par_serie(lignes, groupes, traitements):
    index = {}
    for ligne in lignes:
        cle = ligne["row_name"]
        if not cle or cle in index:
            raise ValueError("Identifiant de ligne absent ou ambigu.")
        index[cle] = ligne
    series = {t["screen_id"]: set() for t in traitements}
    for groupe in groupes:
        serie = groupe["screen_id"]
        if serie not in series or groupe["passed_str_profiling"] != "TRUE":
            continue
        ligne = index.get(groupe["row_name"])
        if ligne is None:
            raise ValueError("Ligne de groupe inconnue.")
        identifiant = ligne["depmap_id"]
        autre = groupe.get("depmap_id", identifiant)
        if not re.fullmatch(r"ACH-[0-9]{6}", identifiant):
            if re.fullmatch(r"ACH-[0-9]{6}", autre):
                raise ValueError("Identifiant DepMap non résolu.")
            continue
        if autre != identifiant:
            raise ValueError("Identifiants DepMap discordants.")
        if ligne["passed_str_profiling"] == "TRUE":
            series[serie].add(identifiant)
    if not series or not all(series.values()):
        raise ValueError("Série absente ou sans identifiant exploitable.")
    return series


def comparer(primaire, secondaire):
    a = set().union(*primaire.values())
    b = set().union(*secondaire.values())
    if not a or not b:
        return {"statut": "données insuffisantes"}
    return {
        "primaire": len(a), "secondaire": len(b), "communs": len(a & b),
        "primaire_seul": len(a - b), "secondaire_seul": len(b - a),
        "separation": "recouvrement détecté" if a & b else "origines à vérifier",
    }


def audit(dossier):
    def charger(ecran):
        return par_serie(*(lire(dossier, f"{ecran}-screen-{suffixe}.csv")
                           for suffixe in ("cell-line-info", "pooling-info",
                                           "replicate-collapsed-treatment-info")))

    try:
        a, b = charger("primary"), charger("secondary")
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}
    if a.keys() & b.keys():
        raise ValueError("Série présente dans les deux écrans.")
    return {"series": {k: len(v) for k, v in (a | b).items()}, **comparer(a, b)}


if __name__ == "__main__":
    print(json.dumps(audit(Path("data/controle-prism")), ensure_ascii=False))
