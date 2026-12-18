"""Intervalles de flux réalisables sur les six témoins d'intégration du §18."""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csc_matrix

from src.precontrole_moteur_1_3 import CASES, DIGESTS, load_bounds, scenarios

ROOT = Path(__file__).resolve().parents[1]
PLAN = "docs/plans/PROTOCOLE-MOTEUR-1-VERS-3.md"
TOL = 1e-7


def matrix(section, ids):
    """Lit tous les coefficients, y compris les échanges à un métabolite."""
    rows, cols, values = [], [], []
    molecules = {}
    blocks = section.split("    - id: ")[1:]
    for j, (rid, block) in enumerate(zip(ids, blocks, strict=True)):
        if block.splitlines()[0] != rid:
            raise ValueError("Ordre des réactions incohérent.")
        lines = block.split("    - metabolites: !!omap\n", 1)[1].splitlines()
        seen = set()
        for line in lines:
            if not line.startswith("      - "):
                break
            name, coefficient = line[8:].split(": ")
            value = float(coefficient)
            if not name.startswith("MAM") or name in seen or not np.isfinite(value) or not value:
                raise ValueError(f"Stœchiométrie invalide pour {rid}.")
            seen.add(name)
            rows.append(molecules.setdefault(name, len(molecules)))
            cols.append(j)
            values.append(value)
        if not seen:
            raise ValueError(f"Réaction vide pour {rid}.")
    return csc_matrix((values, (rows, cols)), shape=(len(molecules), len(ids)))


def interval(stoich, limits, column):
    """Les deux extrema ont chacun leur solution et leur contrôle numérique."""
    extrema = []
    for sign in (1, -1):
        objective = np.zeros(len(limits))
        objective[column] = sign
        result = linprog(objective, A_eq=stoich, b_eq=np.zeros(stoich.shape[0]),
                         bounds=limits, method="highs")
        if not result.success:
            return {"erreur": result.message, "code": int(result.status)}
        x = result.x
        if not np.isfinite(x).all():
            return {"erreur": "solution non finie"}
        error = max(np.abs(stoich @ x).max(), (limits[:, 0] - x).max(), (x - limits[:, 1]).max())
        if error > TOL:
            return {"erreur": "résidu excessif", "residu": float(error)}
        extrema.append(float(x[column]))
    return {"minimum": extrema[0], "maximum": extrema[1]}


def evaluate(stoich, bounds, changes, reverse):
    position = {rid: i for i, rid in enumerate(bounds)}
    original = np.array(list(bounds.values()), dtype=float)
    if not np.isfinite(original).all() or (original[:, 0] > original[:, 1]).any():
        raise ValueError("Bornes du modèle incohérentes.")
    curve = []
    for step in [{"activite_pct": 100, "bornes": {}}] + changes["scenarios"]:
        limits = original.copy()
        for rid, pair in step["bornes"].items():
            limits[position[rid]] = pair
        ranges = {rid: interval(stoich, limits, position[rid]) for rid in changes["bornes_initiales"]}
        curve.append({"activite_pct": step["activite_pct"], "intervalles": ranges})
    report = {"gene": changes["gene"], "sens": "inverse" if reverse else "direct",
              "bornes_initiales": changes["bornes_initiales"], "courbe": curve}
    if any("erreur" in v for row in curve for v in row["intervalles"].values()):
        return dict(report, statut="non mesurable")
    blocked = {}
    for rid in changes["bornes_initiales"]:
        blocked[rid] = []
        for row in curve:
            span = row["intervalles"][rid]
            capacity = -span["minimum"] if reverse else span["maximum"]
            if capacity <= TOL:
                blocked[rid].append(row["activite_pct"])
    report["sens_impossible_pct"] = blocked
    if any(100 in levels for levels in blocked.values()):
        return dict(report, statut="non informatif")
    if any(0 not in levels for levels in blocked.values()):
        return dict(report, statut="échec")
    return dict(report, statut="blocage vérifié",
                uniquement_a_zero=all(levels == [0] for levels in blocked.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modele", type=Path, required=True)
    path = parser.parse_args().modele
    rules, bounds = load_bounds(path)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGESTS["Human-GEM.yml"]:
        raise ValueError("Modèle modifié pendant la lecture.")
    section = raw.decode().split("\n- reactions:\n", 1)[1].split("\n- genes:\n", 1)[0]
    stoich = matrix(section, bounds)
    plan = (ROOT / PLAN).read_bytes()
    committed = subprocess.check_output(["git", "show", "HEAD:" + PLAN], cwd=ROOT)
    if plan != committed or b"## 18. Plan du premier calcul" not in plan:
        raise ValueError("Plan absent du commit ou modifié.")
    tasks = {}
    for symbol, (gene, expected, reverse) in CASES.items():
        change = scenarios(gene, rules, bounds, established_loss=True)
        if change["bornes_initiales"] != {rid: (-1000 if reverse else 0, 1000) for rid in expected}:
            raise ValueError(f"{symbol} ne correspond pas au protocole.")
        tasks[symbol] = change, reverse
    out = ROOT / "data" / "flux-local" / "integration-18-decembre"
    out.mkdir(parents=True, exist_ok=False)
    meta = {"modele": DIGESTS["Human-GEM.yml"], "plan": sha256(plan).hexdigest(),
            "code": {p.name: sha256(p.read_bytes()).hexdigest() for p in (ROOT / "src").glob("*.py")},
            "scipy": scipy.__version__, "numpy": np.__version__, "dimensions": stoich.shape,
            "hypothese": "perte de fonction simulée", "tolerance": TOL}
    (out / "debut.json").write_bytes(json.dumps(meta, sort_keys=True).encode())
    hashes = {}
    for symbol, (change, reverse) in tasks.items():
        result = evaluate(stoich, bounds, change, reverse)
        encoded = json.dumps(result, sort_keys=True, allow_nan=False, ensure_ascii=False).encode()
        (out / f"{symbol}.json").write_bytes(encoded)
        hashes[symbol] = sha256(encoded).hexdigest()
        print(symbol, result["statut"], result.get("sens_impossible_pct"), flush=True)
    (out / "fin.json").write_bytes(json.dumps(hashes, sort_keys=True).encode())


if __name__ == "__main__":
    main()
