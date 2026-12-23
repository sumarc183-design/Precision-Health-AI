"""Contrôle descriptif DP7. Par défaut, vérifier uniquement les métadonnées."""

import argparse
import csv
import hashlib
import json
import math
import subprocess
from collections import Counter
from pathlib import Path

from src import axes_matrices_prism as axes
from src import listes_prism as listes
from src.origines_prism import table
from src.qualite_hts import agreger, panel
from src.reponse_lignees import missing

RACINE = Path(__file__).resolve().parents[1]
PLAN = "28430734b6a3b661f5921298376715cbf90f7b9a52e29b30e1a9568726cf56ba"
PROTOCOLES = ("docs/plans/QUALITE-HTS.md", "docs/plans/LISTES-PRISM.md")


def revision():
    def git(*args):
        return subprocess.run(["git", *args], cwd=RACINE, check=True,
                              capture_output=True, text=True).stdout.strip()

    commit = git("rev-parse", "HEAD")
    for chemin in PROTOCOLES:
        if git("ls-tree", "--name-only", commit, "--", chemin) != chemin:
            return None
        if git("rev-parse", f"{commit}:{chemin}") != git("hash-object", "--", chemin):
            return None
    return commit


def selection(data):
    listes.verifier(data)
    brut = (data / "controle-depmap" / "liste-DP7.json").read_bytes()
    if hashlib.sha256(brut).hexdigest() != listes.LISTES["DP7"]:
        raise ValueError("Liste DP7 modifiée.")
    ids = axes.uniques(r["modele"] for r in json.loads(brut)["lignes"])
    plan = panel(table(data / "controle-prism", "primary-screen-replicate-treatment-info.csv"))
    if len(ids) != 284 or plan[3] != PLAN or len(plan[1]) != 13 or len(plan[2]) != 4139:
        raise ValueError("Périmètre DP7 différent du plan.")
    return ids, plan


def lignes(flux, empreinte, ids, colonnes=None):
    """Les octets hors sélection ne sont jamais convertis en valeurs."""
    modeles, entete = axes.axes(flux, empreinte)
    if not ids or not ids <= modeles or (colonnes is not None and not colonnes <= entete):
        raise ValueError("Identifiants ou colonnes absents.")
    flux.seek(0)
    noms = next(csv.reader([flux.readline().decode("utf-8-sig")]))[1:]
    indices = [(i, nom) for i, nom in enumerate(noms) if colonnes is None or nom in colonnes]
    for brut in flux:
        identifiant = brut[:brut.index(b",")].decode()
        if identifiant not in ids:
            continue
        champs = brut.rstrip(b"\r\n").split(b",")[1:]
        try:
            valeurs = {nom: float(champs[i]) for i, nom in indices}
        except ValueError:
            valeurs = None
        yield identifiant, valeurs


def bilan(plan, ids, arn, hts):
    complets, vus_arn = set(), set()
    for m, valeurs in arn:
        if m not in ids or m in vus_arn:
            raise ValueError("Origine ARN étrangère ou répétée.")
        vus_arn.add(m)
        if valeurs and all(math.isfinite(x) for x in valeurs.values()):
            complets.add(m)
    if vus_arn != ids:
        return missing("origines ARN manquantes")
    valides = set()
    motifs = Counter()
    vus = set()
    for m, ligne in hts:
        if m not in ids or m in vus:
            raise ValueError("Origine étrangère ou répétée.")
        vus.add(m)
        if not ligne or not all(math.isfinite(x) and x > 0 for x in ligne.values()):
            motifs["mesure absente, non finie ou non positive"] += 1
            continue
        r = agreger(plan, ligne)
        if "sorties" not in r:
            motifs[r["motif"]] += 1
        else:
            valides.add(m)
    if vus != ids:
        return missing("origines HTS manquantes")
    couples = len(complets & valides)
    return {"statut": "panel complet" if couples == len(ids) else "données insuffisantes",
            "origines": len(ids), "arn_complets": len(complets),
            "hts_complets": len(ids) - motifs["mesure absente, non finie ou non positive"],
            "hts_valides": len(valides), "origines_valides": couples,
            "refus_hts": dict(motifs)}


def controle(data, mesurer=False):
    commit = revision()
    if mesurer and not commit:
        return missing("protocoles absents de HEAD ou modifiés")
    ids, plan = selection(data)
    if not mesurer:
        return {"origines_dp7": len(ids), "supports": len(plan[1]), "sorties": len(plan[2]),
                "protocoles_commites": bool(commit), "mesures_lues": False}
    if axes.audit(data).get("statut") == "données insuffisantes":
        return missing("matrices ou métadonnées absentes")
    colonnes = {c for roles in plan[0][0].values() for cols in roles.values() for c in cols}
    dossier = data / "matrices-prism"
    with (dossier / axes.ARN).open("rb") as arn, (dossier / axes.MFI).open("rb") as mfi:
        resultat = bilan(plan, ids, lignes(arn, axes.EMPREINTES[axes.ARN], ids),
                         lignes(mfi, axes.EMPREINTES[axes.MFI], ids, colonnes))
    return dict(resultat, revision=commit, lot="DP7", plan=PLAN)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mesurer-dp7", action="store_true")
    try:
        rapport = controle(RACINE / "data", parser.parse_args().mesurer_dp7)
    except FileNotFoundError:
        rapport = missing("fichier requis absent")
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
