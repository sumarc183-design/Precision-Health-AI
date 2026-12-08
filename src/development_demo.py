"""Exercice local du passage d'un variant à une piste de recherche fictive."""

import argparse
import json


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant")
    args = parser.parse_args()
    print(json.dumps(evaluate_variant(args.variant), ensure_ascii=False))


if __name__ == "__main__":
    main()
