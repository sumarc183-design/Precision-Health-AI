import gzip
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src import q4_read_counts as reader

ROOT = Path(__file__).resolve().parents[1]

# Quatre cellules synthétiques, une par lot, et trois gènes.
ANNOTATIONS = (
    "cell_id,Batch,Perturbation,total_counts\n"
    "c1,batch1,Nontargeting,10\n"
    "c2,batch3,GENEA,4\n"
    "c3,batch2,GENEA,5\n"
    "c4,batch4,Nontargeting,2\n"
)
MATRIX = (
    "%%MatrixMarket matrix coordinate integer general\n"
    "%\n"
    "4 3 6\n"
    "1 1 9\n"
    "1 3 1\n"
    "2 2 4\n"
    "3 1 5\n"
    "4 1 1\n"
    "4 2 1\n"
)


def write_gz(path: Path, text: str) -> Path:
    with gzip.open(path, "wt", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return path


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.annotations = write_gz(self.dir / "cells.csv.gz", ANNOTATIONS)
        self.matrix = write_gz(self.dir / "counts.mtx.gz", MATRIX)

    def tearDown(self):
        self.tmp.cleanup()

    def test_test_batches_are_excluded_by_default(self):
        batches, perturbations, _ = reader.read_annotations(self.annotations)
        index, labels = reader.group_index(batches, perturbations, reader.DEV_BATCHES)
        self.assertEqual(index.tolist(), [0, -1, 1, -1])
        self.assertEqual(labels, [("batch1", "Nontargeting"), ("batch2", "GENEA")])

    def test_aggregate_uses_matrix_totals_for_kept_cells_only(self):
        batches, perturbations, annotated = reader.read_annotations(self.annotations)
        index, labels = reader.group_index(batches, perturbations, reader.DEV_BATCHES)
        totals = reader.matrix_totals(reader.iter_entries(self.matrix), index)
        self.assertEqual(totals.tolist(), [10.0, 0.0, 5.0, 0.0])
        self.assertEqual(reader.check_alignment(index, annotated, totals), 2)
        sums = reader.aggregate(reader.iter_entries(self.matrix), index, totals, len(labels), 3)
        np.testing.assert_allclose(sums[0], np.log1p([9000.0, 0.0, 1000.0]))
        np.testing.assert_allclose(sums[1], np.log1p([10000.0, 0.0, 0.0]))

    def test_alignment_accepts_totals_reduced_by_gene_filtering(self):
        index = np.array([0, 1])
        reader.check_alignment(index, np.array([100.0, 200.0]), np.array([99.0, 185.0]))

    def test_misaligned_rows_are_refused(self):
        index = np.array([0, -1, 1, -1])
        annotated = np.array([10.0, 4.0, 60.0, 2.0])
        with self.assertRaises(reader.AlignmentError):
            reader.check_alignment(index, annotated, np.array([10.0, 0.0, 5.0, 0.0]))
        with self.assertRaises(reader.AlignmentError):
            reader.check_alignment(index, annotated, np.array([12.0, 0.0, 60.0, 0.0]))

    def test_header_gives_the_declared_shape(self):
        self.assertEqual(reader.matrix_shape(self.matrix), (4, 3, 6))

    def test_command_line_writes_dev_groups_only(self):
        output = self.dir / "dev.npz"
        result = subprocess.run(
            [sys.executable, "-m", "src.q4_read_counts", "--matrix", str(self.matrix),
             "--annotations", str(self.annotations), "--output", str(output)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = np.load(output)
        self.assertEqual(sorted(saved["batches"].tolist()), ["batch1", "batch2"])
        self.assertEqual(saved["cells"].tolist(), [1, 1])


if __name__ == "__main__":
    unittest.main()
