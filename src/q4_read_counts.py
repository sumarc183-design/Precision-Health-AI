"""Lit la matrice brute de GSE345058 et agrège l'expression par lot et perturbation.

La matrice Matrix Market a une ligne par cellule, dans l'ordre du fichier
d'annotations, et une colonne par gène. Seules les cellules des lots demandés
sont retenues ; les autres sont ignorées dès la lecture. Les lots de test ne
sont lus qu'avec l'option `--passage-unique`, prévue par le protocole Q4.

Deux passages : le premier calcule le total des comptes de chaque cellule
retenue dans la matrice publiée et le compare à la colonne `total_counts` des
annotations, pour vérifier l'alignement des lignes ; le second somme, pour
chaque groupe (lot, perturbation), log1p des comptes normalisés à 10 000 sur
ce total. La moyenne s'en déduit avec le nombre de cellules, sans garder la
matrice en mémoire.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections.abc import Iterator, Sequence
from pathlib import Path

import numpy as np

from src.q4_cellgemma import DEV_BATCHES, NORMALIZATION_TARGET, TEST_BATCHES


class AlignmentError(ValueError):
    """Les lignes de la matrice ne correspondent pas aux annotations."""


def read_annotations(path: Path) -> tuple[list[str], list[str], np.ndarray]:
    """Lot, perturbation et total de comptes de chaque cellule, dans l'ordre."""
    batches, perturbations, totals = [], [], []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            batches.append(row["Batch"])
            perturbations.append(row["Perturbation"])
            totals.append(float(row["total_counts"]))
    return batches, perturbations, np.asarray(totals)


def group_index(
    batches: Sequence[str], perturbations: Sequence[str], kept_batches: Sequence[str]
) -> tuple[np.ndarray, list[tuple[str, str]]]:
    """Numéro de groupe de chaque cellule, ou -1 si son lot n'est pas retenu."""
    labels: dict[tuple[str, str], int] = {}
    index = np.full(len(batches), -1, dtype=np.int64)
    kept = set(kept_batches)
    for cell, (batch, perturbation) in enumerate(zip(batches, perturbations)):
        if batch in kept:
            key = (batch, perturbation)
            index[cell] = labels.setdefault(key, len(labels))
    return index, list(labels)


def iter_entries(path: Path, block_size: int = 1 << 26) -> Iterator[tuple[np.ndarray, ...]]:
    """Blocs (ligne, colonne, valeur), indices à partir de 1, sans l'en-tête."""
    try:
        from pyarrow import csv as arrow_csv
    except ImportError:  # petits fichiers de test
        data = np.loadtxt(path, comments="%", dtype=np.int64, ndmin=2)[1:]
        yield data[:, 0], data[:, 1], data[:, 2]
        return
    with gzip.open(path, "rb") as raw:
        header_lines = 0
        while True:
            line = raw.readline()
            header_lines += 1
            if not line.startswith(b"%"):
                break
    reader = arrow_csv.open_csv(
        path,
        read_options=arrow_csv.ReadOptions(
            skip_rows=header_lines, column_names=["r", "c", "v"], block_size=block_size
        ),
        parse_options=arrow_csv.ParseOptions(delimiter=" "),
        convert_options=arrow_csv.ConvertOptions(
            column_types={"r": "int64", "c": "int64", "v": "float64"}
        ),
    )
    for batch in reader:
        yield (
            batch.column(0).to_numpy(),
            batch.column(1).to_numpy(),
            batch.column(2).to_numpy(),
        )


def matrix_shape(path: Path) -> tuple[int, int, int]:
    """Nombre de cellules, de gènes et d'entrées déclaré par l'en-tête."""
    with gzip.open(path, "rt", encoding="ascii") as handle:
        for line in handle:
            if not line.startswith("%"):
                cells, genes, entries = (int(x) for x in line.split())
                return cells, genes, entries
    raise AlignmentError("En-tête Matrix Market absent.")


def matrix_totals(entries: Iterator[tuple[np.ndarray, ...]], cell_group: np.ndarray) -> np.ndarray:
    """Premier passage : total des comptes de la matrice pour chaque cellule retenue."""
    totals = np.zeros(cell_group.size, dtype=np.float64)
    for rows, _, values in entries:
        cells = rows - 1
        keep = cell_group[cells] >= 0
        np.add.at(totals, cells[keep], values[keep])
    return totals


def aggregate(
    entries: Iterator[tuple[np.ndarray, ...]],
    cell_group: np.ndarray,
    cell_totals: np.ndarray,
    n_groups: int,
    n_genes: int,
) -> np.ndarray:
    """Second passage : somme de log1p normalisé à 10 000 par groupe et par gène."""
    sums = np.zeros(n_groups * n_genes, dtype=np.float64)
    for rows, cols, values in entries:
        cells = rows - 1
        keep = cell_group[cells] >= 0
        if not keep.any():
            continue
        cells, cols, values = cells[keep], cols[keep] - 1, values[keep]
        scaled = np.log1p(values / cell_totals[cells] * NORMALIZATION_TARGET)
        np.add.at(sums, cell_group[cells] * n_genes + cols, scaled)
    return sums.reshape(n_groups, n_genes)


def check_alignment(
    cell_group: np.ndarray,
    annotated_totals: np.ndarray,
    matrix_totals_: np.ndarray,
    min_ratio: float = 0.85,
) -> int:
    """Vérifie l'alignement des lignes ; renvoie le nombre de cellules retenues.

    Les totaux annotés ont été calculés avant le filtrage des gènes de la
    matrice publiée. Le total de la matrice doit donc être au plus égal au
    total annoté, et au moins `min_ratio` fois celui-ci. Une ligne décalée
    tombe hors de cette plage.
    """
    kept = cell_group >= 0
    annotated, observed = annotated_totals[kept], matrix_totals_[kept]
    outside = (observed > annotated + 0.5) | (observed < min_ratio * annotated) | (observed <= 0)
    if outside.any():
        raise AlignmentError(f"{int(outside.sum())} cellules ont un total incompatible avec les annotations.")
    return int(kept.sum())


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--passage-unique", action="store_true",
                        help="Lit les lots de test. Réservé au passage unique du protocole Q4.")
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    kept = TEST_BATCHES if arguments.passage_unique else DEV_BATCHES
    batches, perturbations, totals = read_annotations(arguments.annotations)
    n_cells, n_genes, _ = matrix_shape(arguments.matrix)
    if n_cells != len(batches):
        raise AlignmentError(f"{n_cells} lignes pour {len(batches)} cellules annotées.")
    cell_group, labels = group_index(batches, perturbations, kept)
    totals_in_matrix = matrix_totals(iter_entries(arguments.matrix), cell_group)
    checked = check_alignment(cell_group, totals, totals_in_matrix)
    sums = aggregate(
        iter_entries(arguments.matrix), cell_group, totals_in_matrix, len(labels), n_genes
    )
    counts = np.bincount(cell_group[cell_group >= 0], minlength=len(labels))
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        arguments.output,
        sums=sums,
        cells=counts,
        batches=np.array([b for b, _ in labels]),
        perturbations=np.array([p for _, p in labels]),
    )
    print(json.dumps({"lots": list(kept), "groupes": len(labels), "cellules_verifiees": checked,
                      "genes": n_genes}, ensure_ascii=False))


if __name__ == "__main__":
    main()
