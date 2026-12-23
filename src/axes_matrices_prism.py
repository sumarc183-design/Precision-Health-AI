"""Contrôle structurel des matrices, sans décoder les mesures."""

import csv
import hashlib
import json
from pathlib import Path

from src.origines_prism import profils_rna, table
from src.recouvrement_prism import lire, par_serie

ARN = "OmicsExpressionProteinCodingGenesTPMLogp1.csv"
MFI = "primary-screen-primary-mfi.csv"
EMPREINTES = {
    ARN: "39eff342bbbbe0a40208545e93a69cc85a945899592f9d683f87e3b2bb121670",
    MFI: "a97166f56122b417e2d658c324e2782bde29172144c9bc71b0bf1b25fb389a77",
}


def uniques(valeurs):
    cles = set()
    for cle in valeurs:
        if not cle or cle.strip() != cle or cle in cles:
            raise ValueError("Identifiant vide, ambigu ou dupliqué.")
        cles.add(cle)
    if not cles:
        raise ValueError("Axe vide.")
    return cles


def axes(flux, empreinte):
    """Format des deux instantanés, données sans guillemets ni virgules internes."""
    sha = hashlib.sha256()
    for bloc in iter(lambda: flux.read(1024 * 1024), b""):
        sha.update(bloc)
    if sha.hexdigest() != empreinte:
        raise ValueError("Empreinte de matrice invalide.")
    flux.seek(0)
    entete = next(csv.reader([flux.readline().decode("utf-8-sig")], strict=True))
    if not entete or entete[0]:
        raise ValueError("En-tête inattendu.")
    colonnes = uniques(entete[1:])

    def identifiants():
        for ligne in flux:
            if ligne.count(b",") != len(colonnes) or b'"' in ligne:
                raise ValueError("Structure de ligne inattendue.")
            yield ligne[:ligne.index(b",")].decode("utf-8")

    return uniques(identifiants()), colonnes


def verifier(arn, mfi, rna, lignes, repetitions, hts):
    modeles, genes = arn
    noms, colonnes = mfi
    if (modeles != rna or noms != uniques(r["row_name"] for r in lignes)
            or colonnes != uniques(r["column_name"] for r in repetitions)):
        raise ValueError("Matrice et métadonnées discordantes.")
    return {
        "profils_arn": len(modeles), "genes": len(genes),
        "lignes_mfi": len(noms), "colonnes_mfi": len(colonnes),
        "colonnes_hts": sum(r["screen_id"] == "HTS" for r in repetitions),
        "modeles_hts_avec_arn": len(hts & modeles),
        "modeles_hts_sans_arn": len(hts - modeles),
        "valeurs_verifiees": False,
    }


def audit(data):
    def matrice(nom):
        with (data / "matrices-prism" / nom).open("rb") as flux:
            return axes(flux, EMPREINTES[nom])

    dp, pr = data / "controle-depmap", data / "controle-prism"
    try:
        rna = profils_rna(table(dp, "OmicsDefaultModelProfiles.csv"), table(dp, "OmicsProfiles.csv"))
        lignes = list(lire(pr, "primary-screen-cell-line-info.csv"))
        repetitions = list(table(pr, "primary-screen-replicate-treatment-info.csv"))
        hts = par_serie(lignes, lire(pr, "primary-screen-pooling-info.csv"),
                        lire(pr, "primary-screen-replicate-collapsed-treatment-info.csv"))["HTS"]
        return verifier(matrice(ARN), matrice(MFI), rna, lignes, repetitions, hts)
    except FileNotFoundError:
        return {"statut": "données insuffisantes"}


if __name__ == "__main__":
    print(json.dumps(audit(Path("data")), ensure_ascii=False))
