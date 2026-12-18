"""Passage local des deux contrôles en aval du cycle de l’urée."""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy
import scipy

from src.flux_aval import downstream
from src.flux_integration import ROOT, matrix
from src.precontrole_moteur_1_3 import CASES, DIGESTS, load_bounds

PLAN = "docs/plans/FLUX-AVAL-UREE.md"
FILES = (PLAN, "docs/SOURCES.md", "src/aval_uree.py", "src/flux_aval.py",
         "src/flux_integration.py", "src/precontrole_moteur_1_3.py",
         "src/moteur3_reference_graphe.py", "src/precontrole_metabolique.py")
SOURCES = {
    "P04424": "f9d3f7e82c3930cb6a970a94f64563eba00e7bf5a8658fc2869315b9055f5742",
    "P00966": "32876dfd623d27bd55c86e7a97a286b1c71b08ed9590514c5cc857d0b2a161f8",
    "P00480": "732d9901f51ae337083ef7af93e24c471f8eca0675b32691182de48fdef45903",
}
TARGETS = {"OTC": ("MAR03811", False), "ASS1": ("MAR03813", True)}
LOCAL = ROOT / "data/flux-local"


def provenance():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    files = {}
    for path in FILES:
        raw = (ROOT / path).read_bytes()
        if raw != subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT):
            raise ValueError(f"Fichier différent du commit pour {path}.")
        files[path] = sha256(raw).hexdigest()
    for name, digest in SOURCES.items():
        raw = (LOCAL / "sources-aval" / f"{name}.json").read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Empreinte invalide pour {name}.")
    return {"commit": commit, "fichiers": files, "uniprot": SOURCES,
            "modele": DIGESTS["Human-GEM.yml"], "numpy": numpy.__version__,
            "scipy": scipy.__version__, "hypothese": "perte simulée"}


def save(path, data):
    raw = json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True).encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return sha256(raw).hexdigest()


def execute(directory, meta, stoich, bounds, rules):
    directory.mkdir(exist_ok=False)
    hashes = {"debut": save(directory / "debut.json", meta)}
    for name, (target, reverse) in TARGETS.items():
        result = downstream(stoich, bounds, rules, CASES[name][0], target,
                            established_loss=True, reverse=reverse)
        hashes[name] = save(directory / f"{name}.json", result)
        print(name, result["statut"], flush=True)
    save(directory / "fin.json", hashes)


def run(path):
    meta = provenance()
    rules, bounds = load_bounds(path)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != meta["modele"]:
        raise ValueError("Le modèle a changé pendant la lecture.")
    section = raw.decode().split("\n- reactions:\n", 1)[1].split("\n- genes:\n", 1)[0]
    stoich = matrix(section, bounds)
    execute(LOCAL / "aval-uree-18-decembre", meta, stoich, bounds, rules)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modele", type=Path, required=True)
    try:
        run(parser.parse_args().modele)
    except FileNotFoundError as error:
        if error.filename == "git":
            raise
        print(json.dumps({"statut": "données insuffisantes"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
