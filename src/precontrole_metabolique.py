"""Contrôle agrégé de l'éligibilité, sans tirage de variants ni calcul de score."""

import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from src.jeu_evaluation_objectif_b import (
    build_cases, diseases_by_gene, excluded_genes, parse_humsavar, parse_mondo_mappings,
)
from src.moteur3_reference_graphe import parse_model

ROOT = Path(__file__).resolve().parents[1]
DIGESTS = {
    "humsavar.txt": "ab4c690830d07798b862649da5e145a71450ba491309f10b016ed7eae27f1222",
    "mondo.sssom.tsv": "3e44d8d186d83ab44e3b2a5a62d57e46495e2bdf1dbec03302f9c82b70f3b30f",
    "genes.tsv": "fef873bc00b86b254ee3ecd72270c52be7f2e5ba4dc8b8e2ce44f40462be74ab",
    "Human-GEM.yml": "f93cab9335f919fb6a9125392191f558706eca4cbe44403508db94f8dde0a495",
    "locus-non-prepare.json": "fe7508daf9deed3c3852ee3fd153e2c6e67f0b8caca9005f68b78a6688e98bbc",
    "tirage-120-graine-42.json": "5a0ec78e4542db0ccea8a2a2d2df4d1ab4b49b3405849783555de18b6c3e1c52",
}
INTEGRATION = {"PAH", "FAH", "GALT", "ASS1", "OTC", "G6PD"}
COMPARATORS = set(
    "ALG1 ALG13 C1GALT1C1 COLGALT1 COQ2 DCT GCLC GLE1 GLRX5 GUCY2C "
    "HPDL NUP62 PGM3 POLG POLH PRPS1 SEPHS1 SLC39A14 SLC41A1 UROS".split()
)


def verified(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[path.name]:
        raise ValueError(f"Empreinte différente pour {path.name}")
    return raw


def inventory(cases, reserved, covered, screened, size=120):
    """Un gène par unité. Aucun accès aux maladies, ni aux valeurs de perte."""
    all_genes = {row["gene"] for row in cases}
    if not reserved <= all_genes or len(reserved) != size:
        raise ValueError("Réservation initiale incohérente.")
    development = all_genes - reserved
    metabolic = development & covered
    eligible = metabolic - COMPARATORS - INTEGRATION
    for field in ("variant", "accession", "dbsnp"):
        owners = {}
        for row in cases:
            value = row.get(field)
            if value and value != "-" and owners.setdefault(value, row["gene"]) != row["gene"]:
                raise ValueError(f"Identifiant partagé entre gènes pour {field}.")
    counts = Counter(row["gene"] for row in cases)
    rs = Counter(row["gene"] for row in cases if re.fullmatch(r"rs[0-9]+", row.get("dbsnp") or ""))
    expected = None
    if len(eligible) >= size:
        expected = round(size * sum(rs[g] / counts[g] for g in sorted(eligible)) / len(eligible), 2)
    return {
        "genes_hors_test": len(development),
        "variants_hors_test": sum(counts[g] for g in development),
        "avec_rs_hors_test": sum(rs[g] for g in development),
        "genes_couverts": len(metabolic),
        "comparateurs_communs": sorted(metabolic & COMPARATORS),
        "integration_commune": sorted(metabolic & INTEGRATION),
        "genes_apres_exclusions": len(eligible),
        "variants_apres_exclusions": sum(counts[g] for g in eligible),
        "genes_avec_rs": sum(rs[g] > 0 for g in eligible),
        "esperance_rs_avant_collecte": expected,
        "deja_cribles": len(eligible & screened),
        "hors_criblage": len(eligible - screened),
        "effectif_hors_criblage_suffisant": len(eligible - screened) >= size,
    }


def preflight(uniprot, gem):
    # Vérification du sceau seulement. Ne désérialiser aucune ligne du test.
    verified(ROOT / "data/objectif-b/tirage-120-graine-42.json")
    manifest = json.loads(verified(ROOT / "docs/sources/locus-non-prepare.json"))
    records = parse_humsavar(verified(uniprot / "humsavar.txt").decode().splitlines())
    mappings = parse_mondo_mappings(verified(uniprot / "mondo.sssom.tsv").decode().splitlines())
    cases = build_cases(records, mappings, excluded_genes(manifest))
    genes = sorted({row["gene"] for row in cases})
    if (len(genes), len(cases)) != (818, 16560):
        raise ValueError("Population initiale différente.")
    # Reconstituer uniquement les exclusions de gènes selon l'ordre exécuté.
    reserved = set(random.Random(42).sample(genes, 120))
    rules = parse_model(verified(gem / "Human-GEM.yml").decode().splitlines())[1]
    ids = set(re.findall(r"ENSG[0-9]+", " ".join(rules.values())))
    symbols = defaultdict(set)
    for row in csv.DictReader(verified(gem / "genes.tsv").decode().splitlines(), delimiter="\t"):
        if row["genes"] in ids:
            symbols[row["geneSymbols"].upper()].add(row["genes"])
    if any(len(symbols[g]) != 1 for g in set(symbols) & set(genes)):
        raise ValueError("Correspondance Ensembl ambiguë.")
    covered = set(symbols)
    # Reconstitution des critères du §14, pas des résultats du criblage.
    screened = set(diseases_by_gene(records, mappings)) & covered
    if len(screened) != 980:
        raise ValueError("Périmètre du criblage historique non retrouvé.")
    return inventory(cases, reserved, covered, screened)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uniprot", type=Path, required=True)
    parser.add_argument("--gem", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(preflight(args.uniprot, args.gem), indent=2))
