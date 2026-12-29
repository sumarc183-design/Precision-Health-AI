"""Confronte les quatre ordres candidats aux deux chiffres de la section 13.

Le programme ne rend que deux nombres agrégés par ordre : le nombre de gènes dont
la coupure fait perdre au moins un métabolite, et le maximum perdu par un gène.
Les pertes gène par gène sont agrégées sans être rendues, pour ne sélectionner
aucun gène sur sa perte. Voir docs/plans/IDENTIFICATION-TIRAGE-30.md.
"""

import csv
import json
import random
import re
from itertools import combinations
from pathlib import Path

from src.moteur3_reference_graphe import (
    parse_model, reachable_metabolites, reactions_of_gene,
)
from src.precontrole_metabolique import verified

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "audit-graphe"
POPULATION = 2859
TAILLE = 30
GRAINE = 42
# Chiffres rapportés par la section 13, fixés avant tout calcul.
ATTENDU_AVEC_PERTE = 12
ATTENDU_MAXIMUM = 97


def ordres(occurrences, lignes, *, population=POPULATION):
    """Les quatre ordres d'identifiants plausibles, repris de l'audit du tirage."""
    ids = dict.fromkeys(occurrences)
    if len(ids) != population:
        raise ValueError("Population inattendue.")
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
    return {
        "ensembl": sorted(ids),
        "regles": list(ids),
        "table": list(symboles),
        "symboles": sorted(ids, key=symboles.get),
    }


def tirages(ordres_candidats, *, taille=TAILLE, graine=GRAINE):
    """Un tirage de `taille` identifiants par ordre, graine fixe et neuve."""
    return {nom: random.Random(graine).sample(ordre, taille)
            for nom, ordre in ordres_candidats.items()}


def _pertes_agregees(reactions, regles, departs, genes, intact):
    """Compte des gènes avec perte et maximum, sans rendre les pertes une à une."""
    avec_perte = 0
    maximum = 0
    sans_reaction = 0
    for gene in genes:
        coupees = reactions_of_gene(regles, gene)
        if not coupees:
            sans_reaction += 1
            continue
        perdus = len(intact - reachable_metabolites(reactions, departs,
                                                    blocked=tuple(coupees)))
        if perdus:
            avec_perte += 1
        maximum = max(maximum, perdus)
    return {"avec_perte": avec_perte, "maximum": maximum,
            "sans_reaction": sans_reaction}


def comparer(reactions, regles, departs, groupes):
    """Bilan par ordre, puis lecture selon le critère fixé avant calcul."""
    intact = reachable_metabolites(reactions, departs)
    par_ordre = {nom: _pertes_agregees(reactions, regles, departs, genes, intact)
                 for nom, genes in groupes.items()}
    compatibles = sorted(
        nom for nom, bilan in par_ordre.items()
        if bilan["avec_perte"] == ATTENDU_AVEC_PERTE
        and bilan["maximum"] == ATTENDU_MAXIMUM
    )
    if len(compatibles) == 1:
        lecture = f"ordre compatible : {compatibles[0]} ; indice, pas preuve"
    elif compatibles:
        lecture = "indéterminé : les deux chiffres ne départagent pas ces ordres"
    else:
        lecture = "le tirage historique n'est pas parmi ces quatre ordres"
    return {
        "attendu": {"avec_perte": ATTENDU_AVEC_PERTE, "maximum": ATTENDU_MAXIMUM},
        "metabolites_atteignables_intact": len(intact),
        "par_ordre": par_ordre,
        "ordres_compatibles": compatibles,
        "lecture": lecture,
        "union_des_tirages": len(set().union(*(set(g) for g in groupes.values()))),
        "communs_par_paire": {f"{a}/{b}": len(set(groupes[a]) & set(groupes[b]))
                              for a, b in combinations(groupes, 2)},
        "identites_historiques": "données insuffisantes",
        "cas_reserves_ouverts": 0,
    }


def identification(dossier=DOSSIER):
    try:
        modele = verified(dossier / "Human-GEM.yml")
        table = verified(dossier / "genes.tsv")
    except FileNotFoundError:
        return {"statut": "données insuffisantes", "motif": "modèle absent"}
    reactions, regles, departs = parse_model(modele.decode().splitlines())
    candidats = ordres(
        re.findall(r"ENSG[0-9]+", " ".join(regles.values())),
        csv.DictReader(table.decode().splitlines(), delimiter="\t"),
    )
    return comparer(reactions, regles, departs, tirages(candidats))


if __name__ == "__main__":
    print(json.dumps(identification(), ensure_ascii=False, indent=2, sort_keys=True))
