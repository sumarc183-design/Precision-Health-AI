"""Audit descriptif des refus sur DP7. Aucun score ni sélection de candidats."""

import csv
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

from src.controle_dp7 import axes, revision, selection
from src.reponse_lignees import missing


def motif(champ):
    if champ in (b"", b"NA", b"N/A"):
        return "absent"
    try:
        valeur = float(champ)
    except ValueError:
        return "non numérique"
    if not math.isfinite(valeur):
        return "non fini"
    if valeur <= 0:
        return "non positif"
    return None


def decrire(flux, empreinte, ids, plan):
    modeles, entete = axes.axes(flux, empreinte)
    roles = {c: role for plaque in plan[0][0].values()
             for role, cols in plaque.items() for c in cols}
    if not ids or not ids <= modeles or not roles.keys() <= entete:
        return missing("axes incomplets")
    flux.seek(0)
    noms = next(csv.reader([flux.readline().decode("utf-8-sig")]))[1:]
    indices = [(i, c) for i, c in enumerate(noms) if c in roles]
    cellules, origines, types, colonnes = Counter(), Counter(), Counter(), Counter()
    totaux = []
    triplets, pires, temoins = Counter(), Counter(), {}
    par_sortie = {c: sortie for sortie, cols in plan[2].items() for c in cols}
    minima = {}
    supports = {c: (plaque, role) for plaque, groupes in plan[0][0].items()
                for role, cols in groupes.items() for c in cols if c not in par_sortie}
    for plaque, groupes in plan[0][0].items():
        for role, cols in groupes.items():
            if role in ("vehicle_control", "positive_control"):
                temoins[plaque, role] = len(cols)
    for brut in flux:
        if brut[:brut.index(b",")].decode() not in ids:
            continue
        champs = brut.rstrip(b"\r\n").split(b",")[1:]
        problemes = Counter()
        pertes, controles = Counter(), Counter()
        for i, nom in indices:
            raison = motif(champs[i])
            if raison:
                problemes[raison] += 1
                types[roles[nom]] += 1
                colonnes[nom] += 1
                if nom in par_sortie:
                    pertes[par_sortie[nom]] += 1
                elif nom in supports:
                    controles[supports[nom]] += 1
        for cle, total in temoins.items():
            role = cle[1]
            minima[role] = min(minima.get(role, total), total - controles[cle])
        triplets[0] += len(plan[2]) - len(pertes)
        triplets.update(pertes.values())
        pires[max(pertes.values(), default=0)] += 1
        cellules.update(problemes)
        origines.update(problemes.keys())
        totaux.append(sum(problemes.values()))
    communes = {c for c, n in colonnes.items() if n == len(ids)}
    sorties = Counter(sum(c in colonnes for c in cols) for cols in plan[2].values())
    return {
        "triplets_par_nombre_de_defauts": dict(sorted(triplets.items())),
        "origines_par_pire_triplet": dict(sorted(pires.items())),
        "minimum_temoins_valides_par_plaque_et_origine": minima,
        "origines": len(totaux), "colonnes_hts": len(indices),
        "cellules_examinees": len(totaux) * len(indices),
        "cellules_par_motif": dict(cellules), "origines_par_motif": dict(origines),
        "cellules_par_role": dict(types),
        "defauts_par_origine_min_mediane_max": [min(totaux), median(totaux), max(totaux)],
        "colonnes_avec_defaut": len(colonnes), "colonnes_invalides_partout": len(communes),
        "roles_invalides_partout": dict(Counter(roles[c] for c in communes)),
        "sorties_par_nombre_de_repetitions_touchees": dict(sorted(sorties.items())),
    }


def audit(data):
    if not revision():
        return missing("plans non commités")
    try:
        ids, plan = selection(data)
        with (data / "matrices-prism" / axes.MFI).open("rb") as flux:
            return decrire(flux, axes.EMPREINTES[axes.MFI], ids, plan)
    except FileNotFoundError:
        return missing("source absente")


if __name__ == "__main__":
    print(json.dumps(audit(Path("data")), ensure_ascii=False, indent=2))
