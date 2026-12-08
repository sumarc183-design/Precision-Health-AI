"""Vérifie les trois résultats du matcher PharmCAT sur les VCF synthétiques."""

import json

from src.prepare_pharmcat_demo import DATA_DIR, TARGET_GENE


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


def main() -> None:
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
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Contraste PharmCAT non vérifié : {error}") from error
    print(f"{TARGET_GENE} : référence *1/*1, variant *1/*3 et abstention confirmés.")


if __name__ == "__main__":
    main()
