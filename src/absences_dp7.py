"""Audit agrégé de développement. Seules les valeurs HTS de DP7 sont converties."""

import csv
import json
from pathlib import Path

import numpy as np

from src.controle_dp7 import axes, revision, selection
from src.controles_hts import MESURE, POSITIF, VEHICULE
from src.reponse_lignees import missing


def lire(flux, empreinte, ids, colonnes):
    modeles, entete = axes.axes(flux, empreinte)
    if not ids or not ids <= modeles or not set(colonnes) <= entete:
        raise ValueError("Axes incompatibles.")
    flux.seek(0)
    index = {nom: i for i, nom in enumerate(next(csv.reader([flux.readline().decode("utf-8-sig")])))}
    positions = [index[nom] for nom in colonnes]
    ordre = {m: i for i, m in enumerate(sorted(ids))}
    matrice = np.full((len(ids), len(positions)), np.nan)
    for brut in flux:
        nom = brut[:brut.index(b",")].decode()
        if nom not in ordre:
            continue
        champs = brut.rstrip(b"\r\n").split(b",")
        ligne = matrice[ordre[nom]]
        for j, k in enumerate(positions):
            try:
                ligne[j] = float(champs[k])
            except ValueError:
                continue
    matrice[~np.isfinite(matrice) | (matrice <= 0)] = np.nan
    return matrice


def charger(data):
    if not revision():
        raise ValueError("Plans DP7 non vérifiés.")
    ids, plan = selection(data)
    plaques = plan[0][0]
    colonnes = sorted(c for roles in plaques.values() for cols in roles.values() for c in cols)
    with (data / "matrices-prism" / axes.MFI).open("rb") as f:
        x = lire(f, axes.EMPREINTES[axes.MFI], ids, colonnes)
    return x, {c: i for i, c in enumerate(colonnes)}, plan


def repartition(x, index, plan):
    plaques, supports = plan[0][0], plan[1]
    invalides = ~np.isfinite(x)
    par_support = []
    sommaire = {}
    for nom, role in (("véhicule", VEHICULE), ("positif", POSITIF), ("mesure", MESURE)):
        pertes = np.stack([invalides[:, [index[c] for c in p[role]]].sum(axis=1)
                           for p in plaques.values()], axis=1)
        totaux = pertes.sum(axis=0)
        sommaire[nom] = {"defauts": int(pertes.sum()),
                         "plaques_touchees": int(np.count_nonzero(totaux)),
                         "maximum_sur_une_plaque": int(totaux.max())}
        if role != MESURE:
            sommaire[nom]["paires_sans_temoin"] = int((pertes == 32).sum())
            sommaire[nom]["paires_avec_moins_de_24"] = int((pertes > 8).sum())
    for groupe in supports.values():
        idx = [index[c] for p in groupe for cols in plaques[p].values() for c in cols]
        par_support.append(int(invalides[:, idx].sum()))
    return {"par_role": sommaire, "defauts_par_support": sorted(par_support, reverse=True),
            "defauts": int(invalides.sum()), "total": x.size}


if __name__ == "__main__":
    try:
        resultat = repartition(*charger(Path("data")))
    except FileNotFoundError:
        resultat = missing("source absente")
    print(json.dumps(resultat, ensure_ascii=False))
