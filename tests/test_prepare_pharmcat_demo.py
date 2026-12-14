import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import prepare_pharmcat_demo


class PreparePharmcatDemoTests(unittest.TestCase):
    def test_rejects_altered_panel_before_writing_vcfs(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            panel = data_dir / "pharmcat_positions_3.4.0.vcf"
            panel.write_bytes(b"##fileformat=VCFv4.2\n# altered panel\n")

            with patch.object(prepare_pharmcat_demo, "DATA_DIR", data_dir):
                with self.assertRaisesRegex(SystemExit, "Empreinte.*incorrecte"):
                    prepare_pharmcat_demo.main()

            self.assertEqual(list(data_dir.iterdir()), [panel])

    def test_writes_all_target_positions_and_the_expected_genotypes(self):
        panel_contents = (
            b"##contig=<ID=chr7,assembly=GRCh38.p14>\n"
            b"##contig=<ID=chr10,assembly=GRCh38.p14>\n"
            b"chr7\t101\t.\tT\tTA\t.\tPASS\tPX=CYP3A5\tGT\t0/0\n"
            b"chr7\t102\t.\tG\tA\t.\tPASS\tPX=CYP3A4\tGT\t0/0\n"
            b"chr7\t103\t.\tC\tT\t.\tPASS\tPX=CYP3A4,CYP3A5\tGT\t0/0\n"
            b"chr7\t99672916\trs776746\tT\tC\t.\tPASS\tPX=CYP3A5\tGT\t0/0\n"
            b"chr10\t94775367\trs12769205\tA\tG\t.\tPASS\tPX=CYP2C19\tGT\t0/0\n"
            b"chr10\t94781859\trs4244285\tG\tA\t.\tPASS\tPX=CYP2C19\tGT\t0/0\n"
            b"chr10\t94842866\trs3758581\tA\tG\t.\tPASS\tPX=CYP2C19\tGT\t0/0\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            (data_dir / "pharmcat_positions_3.4.0.vcf").write_bytes(panel_contents)
            with (
                patch.object(prepare_pharmcat_demo, "DATA_DIR", data_dir),
                patch.object(
                    prepare_pharmcat_demo, "PANEL_SHA256", sha256(panel_contents).hexdigest()
                ),
                patch("builtins.print"),
            ):
                prepare_pharmcat_demo.main(load_rows=2, multigene=True)

            expected_genotypes = {
                "appele": ["0/0", "0/0", "0/0"],
                "manquant": ["./.", "./.", "./."],
                "variant": ["0/0", "0/0", "0/1"],
            }
            for case, genotypes in expected_genotypes.items():
                with self.subTest(case=case):
                    output = data_dir / f"pharmcat_synthetique_{case}.vcf"
                    rows = [
                        line.split("\t")
                        for line in output.read_text(encoding="utf-8").splitlines()
                        if not line.startswith("#")
                    ]
                    self.assertEqual([(row[1], row[4]) for row in rows], [
                        ("101", "TA"), ("103", "T"), ("99672916", "C")
                    ])
                    self.assertEqual([row[-1] for row in rows], genotypes)

            load = (data_dir / "pharmcat_synthetique_charge_2.vcf").read_text(
                encoding="utf-8"
            ).splitlines()
            variant = (data_dir / "pharmcat_synthetique_variant.vcf").read_text(
                encoding="utf-8"
            ).splitlines()
            header_length = next(i for i, line in enumerate(variant) if not line.startswith("#"))
            self.assertEqual(load[:header_length], variant[:header_length])
            self.assertEqual(
                [line.split("\t")[1] for line in load[header_length:header_length + 2]],
                ["1", "2"],
            )
            self.assertEqual(load[header_length + 2:], variant[header_length:])

            expected_states = {
                "multigene_partiel": ["0/0", "0|1", "0/0"],
                "multigene_intermediaire": ["0|1", "0|1", "0/0"],
                "multigene": ["0|1", "0|1", "0|1"],
            }
            for case, genotypes in expected_states.items():
                with self.subTest(case=case):
                    output = data_dir / f"pharmcat_synthetique_{case}.vcf"
                    rows = [
                        line.split("\t")
                        for line in output.read_text(encoding="utf-8").splitlines()
                        if line.startswith("chr10\t")
                    ]
                    self.assertEqual([row[2] for row in rows], [
                        "rs12769205", "rs4244285", "rs3758581",
                    ])
                    self.assertEqual([row[-1] for row in rows], genotypes)
