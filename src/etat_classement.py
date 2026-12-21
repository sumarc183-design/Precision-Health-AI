"""Vérification locale du classement, sans ouverture du tirage ni réservation."""

import argparse
import json
from hashlib import sha256

from src import passage_objectif_b as pilot
from src.barriere_abstention import check_controls

FILES = {"panel": "panel-abstention.json", "sorties": "sorties-abstention.json",
         "provenance": "provenance-objectif-b.json"}


def inspect(*, panel=None, sorties=None, provenance=None):
    """Les empreintes attendues proviennent d'un registre distinct."""
    digests = dict(panel=panel, sorties=sorties, provenance=provenance)
    missing, unverified, controls = [], [], {}
    result = {"statut": "données insuffisantes", "passage_lance": False,
              "reservation_existante": (pilot.FOLDER / "passage-unique-objectif-b").exists(),
              "fichiers_absents": missing, "empreintes_absentes": unverified}
    for key, name in FILES.items():
        path = pilot.FOLDER / name
        if path.is_symlink():
            raise ValueError(f"Lien symbolique interdit pour {name}.")
        if not path.is_file():
            missing.append(name)
        elif not digests[key]:
            unverified.append(name)
        elif key == "provenance":
            result["provenance"] = pilot.inspect_evidence(provenance)
        else:
            raw = path.read_bytes()
            if sha256(raw).hexdigest() != digests[key]:
                raise ValueError(f"Empreinte invalide pour {name}.")
            controls[key] = json.loads(raw, object_pairs_hook=pilot._unique_fields)
    if len(controls) == 2:
        barrier = check_controls(controls["panel"], controls["sorties"])
        result["barriere"] = {
            "attendus": barrier["attendus"], "recus": barrier["recus"],
            **{key: len(barrier[key]) for key in ("manquants", "invalides", "fausses_pistes")},
        }
        if barrier["fausses_pistes"]:
            result["statut"] = "échec de la barrière d’abstention"
        elif (barrier["valide"] and not result["reservation_existante"]
              and result.get("provenance", {}).get("statut") == "revue manuelle requise"
              and result["provenance"]["couples_declares"] >= 30):
            result["statut"] = "revue manuelle requise"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in FILES:
        parser.add_argument("--" + key, metavar="SHA256")
    try:
        summary = inspect(**vars(parser.parse_args()))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
