"""Génère trois VCF de développement à partir du panneau PharmCAT vérifié."""

from hashlib import sha256
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PANEL_SHA256 = "63f49b9004b6a5ca921deebe8ec59f8e45f6990543e07b7890c0d6201f5e69fc"
TARGET_GENE = "CYP3A5"
VARIANT_LOCUS = ("chr7", "99672916", "rs776746", "T", "C")


def main() -> None:
    panel = (DATA_DIR / "pharmcat_positions_3.4.0.vcf").read_bytes()
    if sha256(panel).hexdigest() != PANEL_SHA256:
        raise SystemExit("Empreinte du panneau PharmCAT incorrecte.")

    contigs = {}
    loci = []
    for line in panel.decode("utf-8").splitlines():
        if line.startswith("##contig=<ID=") and "assembly=GRCh38" in line:
            contigs[line.split("ID=", 1)[1].split(",", 1)[0]] = line
        if line.startswith("#"):
            continue
        chrom, pos, variant_id, ref, alt, _, _, info = line.split("\t")[:8]
        genes = next(
            (field[3:].split(",") for field in info.split(";") if field.startswith("PX=")),
            [],
        )
        if TARGET_GENE in genes:
            if chrom not in contigs:
                raise SystemExit(f"Contig hors GRCh38 pour {TARGET_GENE} : {chrom}.")
            loci.append((chrom, pos, variant_id, ref, alt))

    if VARIANT_LOCUS not in loci:
        raise SystemExit(f"Position non-référence attendue absente du panneau {TARGET_GENE}.")

    chromosomes = dict.fromkeys(locus[0] for locus in loci)
    for case, genotype in (("appele", "0/0"), ("manquant", "./."), ("variant", "0/0")):
        lines = [
            "##fileformat=VCFv4.2",
            *(contigs[chrom] for chrom in chromosomes),
            '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
            "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIQUE",
            *(
                "\t".join((
                    *locus, ".", "PASS", ".", "GT",
                    "0/1" if case == "variant" and locus == VARIANT_LOCUS else genotype,
                ))
                for locus in loci
            ),
        ]
        output = DATA_DIR / f"pharmcat_synthetique_{case}.vcf"
        output.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(output.name)


if __name__ == "__main__":
    main()
