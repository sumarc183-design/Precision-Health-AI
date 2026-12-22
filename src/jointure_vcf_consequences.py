"""Raccorder un VCF synthétique mono-allélique à une annotation descriptive."""
from src.check_annotation_demo import SYNTHETIC_VCF_HEADER, abstention
from src.consequences_variants import describe


def describe_synthetic_vcf(vcf, record, transcript):
    """Accepte uniquement le format fictif minimal du projet, en mémoire."""
    if not isinstance(vcf, str):
        return abstention("VCF synthétique absent")
    lines = vcf.splitlines()
    if (len(lines) < 4 or lines[0] != "##fileformat=VCFv4.2"
            or lines[-2] != SYNTHETIC_VCF_HEADER
            or not all(line.startswith("##") for line in lines[:-2])
            or [s for s in lines if s.startswith("##reference=")] != ["##reference=GRCh38"]):
        return abstention("en-tête ou nombre de lignes incompatible")
    fields = lines[-1].split("\t")
    if len(fields) != 10 or fields[5:] != [".", "PASS", ".", "GT", "0/1"]:
        return abstention("appel synthétique absent ou ambigu")
    chrom, pos, _, ref, alt = fields[:5]
    if (not pos.isascii() or not pos.isdecimal() or len(pos) > 10 or pos.startswith("0")
            or not ref or not alt or ref == alt or set(ref + alt) - set("ACGT")):
        return abstention("position ou allèles incompatibles")
    start = int(pos)
    if len(ref) != 1 or len(alt) != 1:
        if min(len(ref), len(alt)) != 1 or ref[0] != alt[0]:
            return abstention("seuls les indels simples ancrés à gauche sont pris en charge")
        start += 1
        ref, alt = ref[1:], alt[1:]
    return describe(record, chromosome=chrom, start=start, end=start + len(ref) - 1,
                    ref=ref or "-", alt=alt or "-", transcript=transcript)
