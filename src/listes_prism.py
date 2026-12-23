"""Listes techniques HTS, sans accès aux mesures ni réservation du test."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from src.origines_prism import profils_rna, relations, table
from src.recouvrement_prism import lire, par_serie
from src.separation_prism import composantes, ponts

SOURCES = {
    "ModelCondition.csv": "8f391dd630679bebc996ad985dc788457ef90797dc7d32703dacce01170796f6",
    "OmicsDefaultModelConditionProfiles.csv": "8bc5495f4ee864e8224b141d706ff7b411a0e6aa3323ed38fe9e3f881747c187",
}
LISTES = {
    "DP7": "e4fe32f70b9a199a8a482d0fa30cc8560bc33254d36b4c934c815f6533fd67e6",
    "DP8": "e2314ed36462a5a3201239596d431515d5ac174fb7435bf3f418d6434c356ac1",
}
EFFECTIFS = {"DP7": 284, "DP8": 265}


def charger(dp, nom):
    brut = (dp / nom).read_bytes()
    if hashlib.sha256(brut).hexdigest() != SOURCES[nom]:
        raise ValueError(f"Empreinte invalide pour {nom}")
    return csv.DictReader(io.StringIO(brut.decode("utf-8-sig"), newline=""))


def uniques(lignes, cle):
    index = {}
    for ligne in lignes:
        valeur = ligne[cle]
        if not valeur or valeur in index:
            raise ValueError(f"Clé absente ou répétée pour {cle}")
        index[valeur] = ligne
    return index


def correspondances(modeles, defauts, profils, conditions, references):
    selection = modeles & profils_rna(defauts, profils)
    par_profil = uniques(profils, "ProfileID")
    par_condition = uniques(conditions, "ModelConditionID")
    par_defaut = uniques((r for r in references if r["ProfileType"] == "rna"),
                         "ModelConditionID")
    resultat = {}
    for ligne in defauts:
        m = ligne["ModelID"]
        if m not in selection or ligne["ProfileType"] != "rna":
            continue
        pid = ligne["ProfileID"]
        profil = par_profil[pid]
        cid = profil["ModelCondition"]
        condition = par_condition.get(cid)
        if (not condition or condition["ModelID"] != m or profil["Source"] != "BROAD"
                or par_defaut.get(cid, {}).get("ProfileID") != pid):
            raise ValueError("Origine ou condition du profil ARN discordante.")
        if any(condition[k] != "" for k in ("Drug", "DrugConcentration", "DaysWithDrug",
                                             "ParentModelConditionID")):
            raise ValueError("Condition à examiner avant toute inclusion.")
        resultat[m] = (pid, cid)
    return resultat


def partition(lots, profils, liens):
    controle = ponts(lots, set(profils), liens)
    if "origines_restantes_par_lot" not in controle:
        raise ValueError("Lots incomplets ou partagés.")
    groupes = {lot: [] for lot in controle["origines_restantes_par_lot"]}
    for famille in composantes(lots, liens):
        eligibles = famille & profils.keys()
        if not eligibles or len({lots[m][1] for m in famille}) > 1:
            continue
        m = min(eligibles)
        pool, lot = lots[m]
        pid, cid = profils[m]
        groupes[lot].append(dict(modele=m, origine=sorted(famille), pool=pool,
                                 profil=pid, condition=cid))
    return {lot: sorted(lignes, key=lambda ligne: ligne["modele"])
            for lot, lignes in groupes.items()}


def construire(data):
    pr, dp = data / "controle-prism", data / "controle-depmap"
    lignes, groupes, traitements = [
        list(lire(pr, f"primary-screen-{s}.csv"))
        for s in ("cell-line-info", "pooling-info", "replicate-collapsed-treatment-info")
    ]
    hts = par_serie(lignes, groupes, traitements)["HTS"]
    noms = uniques(lignes, "row_name")
    lots = {}
    for g in groupes:
        if g["screen_id"] != "HTS" or g["passed_str_profiling"] != "TRUE":
            continue
        m = noms[g["row_name"]]["depmap_id"]
        if m in hts:
            if m != g["row_name"] or m in lots:
                raise ValueError("Jointure PRISM ambiguë.")
            lots[m] = (g["pool_id"], g["detection_pool"])
    if lots.keys() != hts or len(hts) != 568:
        raise ValueError("Population HTS inattendue.")
    profils = correspondances(hts, list(table(dp, "OmicsDefaultModelProfiles.csv")),
                              list(table(dp, "OmicsProfiles.csv")),
                              charger(dp, "ModelCondition.csv"),
                              charger(dp, "OmicsDefaultModelConditionProfiles.csv"))
    liens, index = relations(table(dp, "liens.tsv"))
    if len(profils) != 558 or any(len(index[m]) != 1 for m in profils):
        raise ValueError("Profils ou accessions inattendus.")
    listes = partition(lots, profils, liens)
    if {k: len(v) for k, v in listes.items()} != EFFECTIFS:
        raise ValueError("Effectifs différents du précontrôle.")
    return listes


def encoder(lot, lignes):
    return json.dumps({"lot": lot, "lignes": lignes}, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def verifier(data, *, creer=False):
    resultat = {}
    for lot, lignes in construire(data).items():
        brut = encoder(lot, lignes)
        chemin = data / "controle-depmap" / f"liste-{lot}.json"
        if hashlib.sha256(brut).hexdigest() != LISTES[lot]:
            raise ValueError("Reconstruction différente du manifeste figé.")
        if creer and not chemin.exists():
            with chemin.open("xb") as sortie:
                sortie.write(brut)
        if chemin.read_bytes() != brut:
            raise ValueError("Liste locale modifiée.")
        resultat[lot] = {"origines": len(lignes), "sha256": hashlib.sha256(brut).hexdigest()}
    return resultat


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--creer", action="store_true", help="Reconstituer les listes absentes.")
    args = parser.parse_args()
    try:
        rapport = verifier(Path("data"), creer=args.creer)
    except FileNotFoundError:
        rapport = {"statut": "données insuffisantes"}
    print(json.dumps(rapport, ensure_ascii=False))
