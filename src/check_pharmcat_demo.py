"""Vérifie les deux résultats du matcher PharmCAT sur les VCF synthétiques."""

import json

from src.prepare_pharmcat_demo import DATA_DIR, TARGET_GENE


def check_contrast(called: dict, missing: dict) -> None:
    called_gene, missing_gene = (
        target_result(output) for output in (called, missing)
    )
    if called_gene["matchData"]["missingPositions"]:
        raise ValueError(f"{TARGET_GENE} : positions manquantes dans le cas appelé.")
    if len(called_gene["diplotypes"]) != 1:
        raise ValueError(f"{TARGET_GENE} : le cas appelé doit donner un diplotype unique.")
    if missing_gene["diplotypes"] or not missing_gene["matchData"]["missingPositions"]:
        raise ValueError(f"{TARGET_GENE} : abstention non démontrée dans le cas manquant.")


def target_result(output: dict) -> dict:
    results = [entry for entry in output["results"] if entry["gene"] == TARGET_GENE]
    if len(results) != 1:
        raise ValueError(f"{TARGET_GENE} : résultat absent ou dupliqué.")
    return results[0]


def main() -> None:
    try:
        called, missing = (
            json.loads(
                (DATA_DIR / f"pharmcat_synthetique_{case}.match.json").read_text(
                    encoding="utf-8"
                )
            )
            for case in ("appele", "manquant")
        )
        check_contrast(called, missing)
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Contraste PharmCAT non vérifié : {error}") from error
    print(f"{TARGET_GENE} : appel complet et abstention confirmés.")


if __name__ == "__main__":
    main()
