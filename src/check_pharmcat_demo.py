"""Vérifie les trois résultats du matcher PharmCAT sur les VCF synthétiques."""

import argparse
import json
from hashlib import sha256

from src.prepare_pharmcat_demo import DATA_DIR, TARGET_GENE, VARIANT_LOCUS


CLINPGX_FILENAME = "clinpgx-PA166157267.json"
CLINPGX_SHA256 = "ce22592b8f837c8413964901bf6cf4f6ba1ca74ae847975d5d0d5ad9621bb5a8"


def check_clinpgx_variant(response: dict) -> None:
    """Vérifie le même locus et les mêmes allèles sur l'assemblage du panneau."""
    variant = response["data"]
    chrom, position, rsid, reference, alternate = VARIANT_LOCUS
    if (
        variant.get("id") != "PA166157267"
        or variant.get("version") != 7
        or variant.get("symbol") != rsid
        or not any(gene.get("symbol") == TARGET_GENE for gene in variant.get("relatedGenes", []))
    ):
        raise ValueError("Identité, version ou gène ClinPGx inattendu.")
    if not any(
        location.get("assembly") == "GRCh38"
        and location.get("begin") == location.get("end") == int(position)
        and location.get("sequence", {}).get("name") == f"[GRCh38]{chrom}"
        and location.get("referenceAllele") == reference
        and alternate in location.get("variantAlleles", [])
        for location in variant.get("locations", [])
    ):
        raise ValueError("Allèle ClinPGx GRCh38 incompatible avec le panneau.")


def check_contrast(called: dict, missing: dict, variant: dict) -> None:
    for output, expected in ((called, "*1/*1"), (variant, "*1/*3")):
        gene = target_result(output)
        if gene["matchData"]["missingPositions"]:
            raise ValueError(f"{TARGET_GENE} : positions manquantes pour {expected}.")
        if [call["name"] for call in gene["diplotypes"]] != [expected]:
            raise ValueError(f"{TARGET_GENE} : diplotype attendu {expected}.")

    missing_gene = target_result(missing)
    if missing_gene["diplotypes"] or not missing_gene["matchData"]["missingPositions"]:
        raise ValueError(f"{TARGET_GENE} : abstention non démontrée dans le cas manquant.")


def target_result(output: dict) -> dict:
    results = [entry for entry in output["results"] if entry["gene"] == TARGET_GENE]
    if len(results) != 1:
        raise ValueError(f"{TARGET_GENE} : résultat absent ou dupliqué.")
    return results[0]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clinpgx", action="store_true")
    args = parser.parse_args(argv)
    try:
        called, missing, variant = (
            json.loads(
                (DATA_DIR / f"pharmcat_synthetique_{case}.match.json").read_text(
                    encoding="utf-8"
                )
            )
            for case in ("appele", "manquant", "variant")
        )
        check_contrast(called, missing, variant)
        if args.clinpgx:
            response = (DATA_DIR / CLINPGX_FILENAME).read_bytes()
            if sha256(response).hexdigest() != CLINPGX_SHA256:
                raise ValueError("Empreinte de la fiche ClinPGx incorrecte.")
            check_clinpgx_variant(json.loads(response))
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Contraste PharmCAT non vérifié : {error}") from error
    print(f"{TARGET_GENE} : référence *1/*1, variant *1/*3 et abstention confirmés.")
    if args.clinpgx:
        print("ClinPGx PA166157267 v7 : même locus rs776746 GRCh38 et mêmes allèles T>C.")


if __name__ == "__main__":
    main()
