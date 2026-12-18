"""Vérifie les contraintes des six cas du protocole, sans exécuter de solveur."""

import argparse
import json
import math
import re
from hashlib import sha256
from pathlib import Path

from src.classement_moteurs_1_2 import InsufficientData
from src.moteur3_reference_graphe import reactions_of_gene
from src.precontrole_metabolique import DIGESTS

ACTIVITIES = (0, 1, 5, 10, 25, 50)
# §3 du protocole du 17 décembre. Le troisième champ signale la réversibilité.
CASES = {
    "PAH": ("ENSG00000171759", ("MAR08539",), False),
    "FAH": ("ENSG00000103876", ("MAR06778",), False),
    "GALT": ("ENSG00000213930", ("MAR04131",), True),
    "ASS1": ("ENSG00000130707", ("MAR03811",), False),
    "OTC": ("ENSG00000036473", ("MAR03809",), True),
    "G6PD": ("ENSG00000160211", ("MAR04304", "MAR08971"), False),
}


def load_bounds(path):
    """Lecture limitée au format exact de Human-GEM 2.2.0 inscrit au registre."""
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != DIGESTS["Human-GEM.yml"]:
        raise ValueError("Empreinte Human-GEM différente du registre.")
    section = raw.decode("utf-8").split("\n- reactions:\n", 1)[1].split("\n- genes:\n", 1)[0]
    rules, bounds = {}, {}
    for block in section.split("    - id: ")[1:]:
        rid, _, body = block.partition("\n")
        if not re.fullmatch(r"MAR\d+", rid) or rid in bounds:
            raise ValueError("Identifiant de réaction invalide ou dupliqué.")
        fields = {}
        for key, value in re.findall(
            r"^    - (lower_bound|upper_bound|gene_reaction_rule): (.*)$", body, re.M
        ):
            if key in fields:
                raise ValueError(f"Champ {key} dupliqué pour {rid}.")
            fields[key] = value.strip()
        bounds[rid] = (float(fields["lower_bound"]), float(fields["upper_bound"]))
        rules[rid] = fields.get("gene_reaction_rule", "")
    if len(bounds) != 12677 or sum(bool(rule) for rule in rules.values()) != 7512:
        raise ValueError("Lecture incomplète du modèle.")
    return rules, bounds


def scenarios(gene, rules, bounds, *, established_loss):
    """Produit des changements de bornes sans modifier le modèle de référence."""
    if established_loss is not True:
        raise InsufficientData("Perte de fonction non établie.")
    selected = reactions_of_gene(rules, gene)
    if not selected:
        raise InsufficientData("Aucune réaction pour ce gène.")
    original = {}
    for rid in sorted(selected):
        if rules[rid].strip() != gene:
            raise InsufficientData(f"Attribution ambiguë pour {rid}.")
        pair = bounds.get(rid)
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or not all(type(v) in (int, float) and math.isfinite(v) for v in pair)
                or not pair[0] <= 0 < pair[1]):
            raise InsufficientData(f"Bornes absentes ou hors périmètre pour {rid}.")
        original[rid] = tuple(pair)
    return {
        "gene": gene,
        "bornes_initiales": original,
        "scenarios": [
            {"activite_pct": pct,
             "bornes": {rid: tuple(v * pct / 100 for v in pair) for rid, pair in original.items()}}
            for pct in ACTIVITIES
        ],
    }


def preflight(path):
    rules, bounds = load_bounds(path)
    cases = {}
    for symbol, (gene, reactions, reversible) in CASES.items():
        try:
            # Hypothèse de test imposée par le protocole, jamais déduite d'un score.
            report = scenarios(gene, rules, bounds, established_loss=True)
        except InsufficientData as error:
            cases[symbol] = {"statut": "données insuffisantes", "motif": str(error)}
            continue
        expected = {rid: (-1000 if reversible else 0, 1000) for rid in reactions}
        if report["bornes_initiales"] != expected:
            raise ValueError(f"{symbol} : réactions ou bornes différentes du protocole.")
        cases[symbol] = {"statut": "bornes vérifiées", **report}
    return {
        "modele": "Human-GEM 2.2.0",
        "sha256": DIGESTS["Human-GEM.yml"],
        "hypothese": "perte de fonction simulée",
        "flux_calcules": False,
        "cas": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modele", type=Path, required=True)
    print(json.dumps(preflight(parser.parse_args().modele), ensure_ascii=False, allow_nan=False))
