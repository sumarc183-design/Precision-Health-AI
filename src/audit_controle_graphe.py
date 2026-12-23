"""Sensibilité du tirage historique à l’ordre des identifiants, sans pertes ni flux."""

import csv
import json
import random
import re
from itertools import combinations
from pathlib import Path

from src.moteur3_reference_graphe import parse_model
from src.precontrole_metabolique import verified


def sensibilite(occurrences, lignes, *, population=2859, taille=30):
    ids = dict.fromkeys(occurrences)
    if len(ids) != population or not 0 < taille < population:
        raise ValueError("Population ou taille inattendue.")
    symboles = {}
    for ligne in lignes:
        gene = ligne["genes"]
        if gene not in ids:
            continue
        symbole = ligne["geneSymbols"].strip()
        if gene in symboles or not symbole:
            raise ValueError("Correspondance ambiguë.")
        symboles[gene] = symbole
    if symboles.keys() != ids.keys() or len(set(symboles.values())) != population:
        raise ValueError("Correspondance incomplète ou non unique.")

    ordres = {
        "ensembl": sorted(ids),
        "regles": list(ids),
        "table": list(symboles),
        "symboles": sorted(ids, key=symboles.get),
    }
    groupes = {nom: set(random.Random(42).sample(ordre, taille))
               for nom, ordre in ordres.items()}
    return {
        "statut": "identités historiques non établies",
        "population": population,
        "taille": taille,
        "union": len(set.union(*groupes.values())),
        "intersection": len(set.intersection(*groupes.values())),
        "communs_par_paire": {
            f"{a}/{b}": len(groupes[a] & groupes[b]) for a, b in combinations(groupes, 2)
        },
    }


def audit(dossier):
    try:
        modele = verified(dossier / "Human-GEM.yml")
        table = verified(dossier / "genes.tsv")
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}
    regles = parse_model(modele.decode().splitlines())[1]
    return sensibilite(re.findall(r"ENSG[0-9]+", " ".join(regles.values())),
                       csv.DictReader(table.decode().splitlines(), delimiter="\t"))


if __name__ == "__main__":
    print(json.dumps(audit(Path("data/audit-graphe")), ensure_ascii=False, indent=2))
