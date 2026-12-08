"""Exercice local du passage d'un variant à une piste de recherche fictive."""

import argparse
import json


SYNTHETIC_VCF = """##fileformat=VCFv4.2
##contig=<ID=FICTIF,length=100>
##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">
#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIQUE
FICTIF\t1\tVARIANT_FICTIF_001\tA\tG\t.\tPASS\t.\tGT\t{genotype}
"""


def evaluate_variant(variant_id: str | None) -> dict[str, str]:
    """Applique une règle de démonstration à un identifiant synthétique."""
    if variant_id != "VARIANT_FICTIF_001":
        return {"statut": "données insuffisantes"}

    return {
        "statut": "piste de recherche",
        "variant": variant_id,
        "piste": "Examiner le mécanisme fictif associé à ce variant.",
        "source": "Règle synthétique intégrée à la démonstration",
        "version": "1",
        "niveau_de_preuve": "exemple synthétique sans preuve biologique",
    }


def evaluate_synthetic_vcf(*, missing_genotype: bool = False) -> dict[str, str]:
    """Génère et traite le cas VCF intégré, avec un génotype appelé ou manquant."""
    genotype = "./." if missing_genotype else "0/1"
    vcf = SYNTHETIC_VCF.format(genotype=genotype)
    record = next(line for line in vcf.splitlines() if not line.startswith("#"))
    _, _, variant_id, _, _, _, _, _, format_fields, sample_fields = record.split("\t")
    fields = dict(zip(format_fields.split(":"), sample_fields.split(":"), strict=True))
    called_genotype = fields.get("GT", "")
    alleles = called_genotype.replace("|", "/").split("/")
    if "." in alleles or "1" not in alleles:
        return evaluate_variant(None)
    return evaluate_variant(variant_id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--variant")
    inputs.add_argument("--synthetic-vcf", choices=("appelé", "manquant"))
    args = parser.parse_args()
    if args.synthetic_vcf:
        result = evaluate_synthetic_vcf(missing_genotype=args.synthetic_vcf == "manquant")
    else:
        result = evaluate_variant(args.variant)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
