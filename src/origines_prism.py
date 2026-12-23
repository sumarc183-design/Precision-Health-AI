"""Audit des identifiants HTS, sans profil numérique ni réponse expérimentale."""

import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

from src.recouvrement_prism import lire, par_serie

EMPREINTES = {
    "primary-screen-replicate-treatment-info.csv": "00a6021d06c28c18035fbea9539499c8032b89c80fc2a9aef544e83114600fdf",
    "OmicsDefaultModelProfiles.csv": "1be4a67ee7ad7fb88ac2dbc467eb53cdd94806f7458433ced3331641756be321",
    "OmicsProfiles.csv": "e0125eebaca48c4f084218e372ca2da70a2de3ab3f6756462f3daecc258ea4aa",
    "liens.tsv": "18975a985bb02533e76dd4c82da089423309e46fc35b502d924e3e12dbdd85d3",
}


def table(dossier, nom):
    brut = (dossier / nom).read_bytes()
    if hashlib.sha256(brut).hexdigest() != EMPREINTES[nom]:
        raise ValueError(f"Empreinte invalide pour {nom}")
    texte = brut.decode("utf-8-sig")
    if nom.endswith(".tsv"):
        lignes = (s for s in texte.splitlines() if s and not s.startswith("##"))
        return csv.DictReader(lignes, delimiter="\t", quoting=csv.QUOTE_NONE)
    return csv.DictReader(io.StringIO(texte, newline=""))


def profils_rna(defauts, profils):
    index = {}
    for ligne in profils:
        cle = ligne["ProfileID"]
        if not cle or cle in index:
            raise ValueError("Profil ambigu.")
        index[cle] = ligne
    retenus = set()
    for ligne in defauts:
        if ligne["ProfileType"] != "rna":
            continue
        modele = ligne["ModelID"]
        fiche = index.get(ligne["ProfileID"])
        if (not modele or modele in retenus or not fiche
                or fiche["Datatype"] != "rna" or fiche["ModelID"] != modele):
            raise ValueError("Correspondance ARN ambiguë ou absente.")
        retenus.add(modele)
    return retenus


def relations(lignes):
    liens = []
    index = defaultdict(set)
    for ligne in lignes:
        ac = ligne["ac"]
        for cle in ("oi", "hi"):
            for champ in ligne[cle].split("|"):
                if champ:
                    voisin = champ.split(" ! ")[0]
                    if not re.fullmatch(r"CVCL_[A-Z0-9]+", voisin):
                        raise ValueError("Relation Cellosaurus ambiguë.")
                    liens.append((ac, voisin))
        for ref in ligne["dr"].split("|"):
            if ref.startswith("DepMap; ACH-"):
                identifiant = ref.removeprefix("DepMap; ")
                index[identifiant].add(ac)
                liens.append((ac, identifiant))
    return liens, index


def tailles(modeles, liens):
    """Les nœuds intermédiaires relient les modèles même s'ils sont exclus."""
    voisins = defaultdict(set)
    for a, b in liens:
        voisins[a].add(b)
        voisins[b].add(a)
    restants = set(modeles)
    resultat = []
    while restants:
        pile = [next(iter(restants))]
        vus = set()
        while pile:
            cle = pile.pop()
            if cle not in vus:
                vus.add(cle)
                pile.extend(voisins[cle] - vus)
        resultat.append(len(restants & vus))
        restants -= vus
    return sorted(resultat, reverse=True)


def bilan(modeles, rna, lignes, groupes, liens_cellules):
    liens, index = relations(liens_cellules)
    uniques = {m for m in modeles if len(index[m]) == 1}
    retenus = uniques & rna
    if not retenus:
        return {"statut": "données insuffisantes"}
    par_nom = {r["row_name"]: r["depmap_id"] for r in lignes}
    lots = defaultdict(set)
    for g in groupes:
        if g["screen_id"] != "HTS" or g["passed_str_profiling"] != "TRUE":
            continue
        m = par_nom.get(g["row_name"])
        if m in modeles:
            lot = (g["pool_id"], g["detection_pool"])
            if any(valeur in ("", "NA", None) for valeur in lot):
                raise ValueError("Lot manquant.")
            lots[m].add(lot)
    if lots.keys() != modeles or any(len(v) != 1 for v in lots.values()):
        raise ValueError("Affectation de lot ambiguë.")
    origines = tailles(retenus, liens)
    for m, affectations in lots.items():
        pool, _ = next(iter(affectations))
        liens.append((m, ("pool", pool)))
    blocs = tailles(retenus, liens)
    for m, affectations in lots.items():
        _, detection = next(iter(affectations))
        liens.append((m, ("detection", detection)))
    return {
        "hts": len(modeles), "rna": len(modeles & rna),
        "sans_accession": sum(not index[m] for m in modeles),
        "accessions_multiples": sum(len(index[m]) > 1 for m in modeles),
        "rna_et_accession_unique": len(retenus),
        "groupes_origine": len(origines), "groupes_multiples": sum(n > 1 for n in origines),
        "blocs_avec_pools": blocs, "blocs_avec_detection": tailles(retenus, liens),
        "independance": "données insuffisantes",
    }


def plaques(lignes):
    types = defaultdict(set)
    for ligne in lignes:
        if ligne["screen_id"] == "HTS":
            cle = ligne["detection_plate"]
            if cle in (None, "", "NA"):
                raise ValueError("Plaque HTS absente.")
            types[cle].add(ligne["perturbation_type"])
    requis = {"positive_control", "vehicle_control", "experimental_treatment"}
    return {"plaques": len(types), "plaques_avec_controles": sum(
        requis <= valeurs for valeurs in types.values()
    )}


def audit(data):
    dossier = data / "controle-depmap"
    try:
        lignes, groupes, traitements = [
            list(lire(data / "controle-prism", f"primary-screen-{s}.csv"))
            for s in ("cell-line-info", "pooling-info", "replicate-collapsed-treatment-info")
        ]
        hts = par_serie(lignes, groupes, traitements)["HTS"]
        rna = profils_rna(table(dossier, "OmicsDefaultModelProfiles.csv"),
                          table(dossier, "OmicsProfiles.csv"))
        rapport = bilan(hts, rna, lignes, groupes, table(dossier, "liens.tsv"))
        rapport.update(plaques(table(data / "controle-prism",
                                     "primary-screen-replicate-treatment-info.csv")))
        return rapport
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}


if __name__ == "__main__":
    print(json.dumps(audit(Path("data")), ensure_ascii=False))
