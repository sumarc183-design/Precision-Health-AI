"""Génère les VCF de développement à partir du panneau PharmCAT vérifié."""

import argparse
from hashlib import sha256
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PANEL_SHA256 = "63f49b9004b6a5ca921deebe8ec59f8e45f6990543e07b7890c0d6201f5e69fc"
TARGET_GENE = "CYP3A5"
VARIANT_LOCUS = ("chr7", "99672916", "rs776746", "T", "C")


def main(load_rows: int = 0) -> None:
    panel = (DATA_DIR / "pharmcat_positions_3.4.0.vcf").read_bytes()
    if sha256(panel).hexdigest() != PANEL_SHA256:
        raise SystemExit("Empreinte du panneau PharmCAT incorrecte.")

    contigs = {}
    loci = []
    first_panel_position_chr7 = None
    for line in panel.decode("utf-8").splitlines():
        if line.startswith("##contig=<ID=") and "assembly=GRCh38" in line:
            contigs[line.split("ID=", 1)[1].split(",", 1)[0]] = line
        if line.startswith("#"):
            continue
        chrom, pos, variant_id, ref, alt, _, _, info = line.split("\t")[:8]
        if chrom == "chr7":
            position = int(pos)
            if first_panel_position_chr7 is None or position < first_panel_position_chr7:
                first_panel_position_chr7 = position
        genes = next(
            (field[3:].split(",") for field in info.split(";") if field.startswith("PX=")),
            [],
        )
        if TARGET_GENE in genes:
            if chrom not in contigs:
                raise SystemExit(f"Contig hors GRCh38 pour {TARGET_GENE} : {chrom}.")
            loci.append((chrom, pos, variant_id, ref, alt))

    if first_panel_position_chr7 is None or VARIANT_LOCUS not in loci:
        raise SystemExit(f"Position non-référence attendue absente du panneau {TARGET_GENE}.")
    if load_rows < 0 or load_rows >= first_panel_position_chr7:
        raise SystemExit("Le nombre de lignes de charge doit rester hors du panneau chr7.")

    chromosomes = dict.fromkeys(locus[0] for locus in loci)
    header = [
        "##fileformat=VCFv4.2",
        *(contigs[chrom] for chrom in chromosomes),
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIQUE",
    ]
    for case, genotype in (("appele", "0/0"), ("manquant", "./."), ("variant", "0/0")):
        rows = [
            "\t".join((
                *locus, ".", "PASS", ".", "GT",
                "0/1" if case == "variant" and locus == VARIANT_LOCUS else genotype,
            ))
            for locus in loci
        ]
        output = DATA_DIR / f"pharmcat_synthetique_{case}.vcf"
        output.write_text("\n".join(header + rows) + "\n", encoding="utf-8", newline="\n")
        print(output.name)
        if case == "variant" and load_rows:
            load_output = DATA_DIR / f"pharmcat_synthetique_charge_{load_rows}.vcf"
            with load_output.open("w", encoding="utf-8", newline="\n") as vcf:
                vcf.write("\n".join(header) + "\n")
                for position in range(1, load_rows + 1):
                    vcf.write(f"chr7\t{position}\t.\tA\tC\t.\tPASS\t.\tGT\t0/1\n")
                vcf.write("\n".join(rows) + "\n")
            print(load_output.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--load-rows", type=int, default=0)
    main(parser.parse_args().load_rows)
