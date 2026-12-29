"""Compte les curations ClinGen par classification, par coupure et par gène métabolique.

Contrôle descriptif seulement. Aucun rang produit, aucun passage réservé ouvert,
aucune lecture de réponse. Voir docs/FAISABILITE-CLINGEN-TEMPOREL.md.
"""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "controle-clingen"
FICHIER = "gene-validity-2026-12-29.csv"
SHA256 = "e2fc7b34841675fcac548beb8573954116b58fa9c86288cede71dd27c1b363eb"
GEM = ROOT / "data" / "audit-graphe" / "genes.tsv"
GEM_SHA256 = "fef873bc00b86b254ee3ecd72270c52be7f2e5ba4dc8b8e2ce44f40462be74ab"
SOLIDES = ("Definitive", "Strong", "Moderate")
COUPURES = ("2026-07-01", "2026-09-01", "2026-10-01", "2026-11-01")


def verifie(chemin, digest):
    """Octets du fichier après vérification de l'empreinte, avant tout décodage."""
    brut = chemin.read_bytes()
    if hashlib.sha256(brut).hexdigest() != digest:
        raise ValueError(f"Empreinte invalide pour {chemin.name}.")
    return brut


def curations(brut):
    """Lignes de curation, en ignorant l'en-tête de présentation du fichier."""
    lignes = list(csv.reader(io.StringIO(brut.decode("utf-8-sig"))))
    titres = next(ligne for ligne in lignes if ligne and ligne[0] == "GENE SYMBOL")
    champs = {nom: titres.index(nom) for nom in
              ("GENE SYMBOL", "DISEASE ID (MONDO)", "CLASSIFICATION", "CLASSIFICATION DATE")}
    debut = lignes.index(titres) + 1
    return [{nom: ligne[i].strip() for nom, i in champs.items()}
            for ligne in lignes[debut:]
            if ligne and ligne[0] and not ligne[0].startswith("+")]


def symboles_metaboliques(brut):
    """Symboles de gènes du modèle métabolique, en majuscules."""
    lignes = csv.reader(io.StringIO(brut.decode("utf-8")), delimiter="\t")
    titres = next(lignes)
    colonne = titres.index("geneSymbols")
    return {ligne[colonne].strip().upper() for ligne in lignes
            if ligne and ligne[colonne].strip()}


def bilan(fiches, metaboliques):
    """Effectifs par classification et par coupure. Aucun jugement de gain."""
    resultat = {
        "curations": len(fiches),
        "par_classification": dict(Counter(f["CLASSIFICATION"] for f in fiches).most_common()),
        "genes_metaboliques_du_modele": len(metaboliques),
        "par_coupure": {},
    }
    for coupure in COUPURES:
        apres = [f for f in fiches if f["CLASSIFICATION DATE"][:10] > coupure]
        solides = [f for f in apres if f["CLASSIFICATION"] in SOLIDES]
        retenues = [f for f in solides if f["GENE SYMBOL"].upper() in metaboliques]
        resultat["par_coupure"][coupure] = {
            "posterieures": len(apres),
            "solides": len(solides),
            "metaboliques": len(retenues),
            "couples": sorted(f"{f['GENE SYMBOL']} {f['DISEASE ID (MONDO)']}" for f in retenues),
        }
    # Une date de classification ne vaut pas date de découverte : voir la note.
    resultat["population_independante"] = "données insuffisantes"
    return resultat


def inventaire(dossier=DOSSIER, modele=GEM):
    try:
        fiches = curations(verifie(dossier / FICHIER, SHA256))
        metaboliques = symboles_metaboliques(verifie(modele, GEM_SHA256))
    except FileNotFoundError:
        return {"statut": "données insuffisantes", "motif": "source absente"}
    return bilan(fiches, metaboliques)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--couples", action="store_true",
                        help="Afficher aussi les couples gène–maladie retenus.")
    args = parser.parse_args()
    sortie = inventaire()
    if not args.couples:
        for detail in sortie.get("par_coupure", {}).values():
            detail.pop("couples", None)
    print(json.dumps(sortie, ensure_ascii=False, indent=2, sort_keys=True))
