"""Inventaire hors ligne du 23 décembre 2026, sans lecture des classeurs."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

EMPREINTES = {
    "DTP_HTS384_NCI60_RAW": "7418306bb117154fcd554fd72ee70dc514fadce8faa5c101cdc12ebb69a38a45",
    "DTP_NCI60_RAW": "2a3618c1ee6d535ae603dea3fa57c1b6e22e267306274ba350c872e84fb9a5ab"
}


def verifier(chemin, attendu):
    with chemin.open("rb") as fichier:
        empreinte = hashlib.sha256()
        for bloc in iter(lambda: fichier.read(1024 * 1024), b""):
            empreinte.update(bloc)
        if empreinte.hexdigest() != attendu:
            raise ValueError(f"Empreinte incorrecte pour {chemin.name}")
        fichier.seek(0)
        with ZipFile(fichier) as archive:
            membres = archive.infolist()
            noms = {
                f"output/{chemin.stem}.xlsx",
                "output/documentation/Drug_data_explained.xls",
                "output/documentation/NCI60_CELL_LINE_METADATA.xls",
            }
            if (len(membres) != len(noms)
                    or {m.filename for m in membres} != noms
                    or any(m.file_size == 0 or m.flag_bits & 1 for m in membres)):
                raise ValueError(f"Contenu inattendu pour {chemin.name}")
        return {"sha256": attendu, "octets": fichier.seek(0, 2)}


def inventaire(dossier):
    try:
        return {nom: verifier(dossier / f"{nom}.zip", sha)
                for nom, sha in EMPREINTES.items()}
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}


if __name__ == "__main__":
    print(json.dumps(inventaire(Path("data/cellminer")), ensure_ascii=False))
