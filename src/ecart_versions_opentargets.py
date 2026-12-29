"""Compare deux versions archivées d'Open Targets sans conclure à une nouveauté.

Le programme compte les couples cible–maladie par source dans chaque version, puis
ceux présents dans la version récente et absents de l'ancienne. Il ne produit aucun
rang, n'entraîne aucun modèle et ne lit aucune réponse réservée.

Un couple absent de l'ancienne version n'est une nouveauté que si le périmètre des
deux versions est comparable. Le programme mesure d'abord cette comparabilité et
refuse de qualifier l'écart tant qu'elle n'est pas établie.
Voir docs/FAISABILITE-CLINGEN-TEMPOREL.md.
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "controle-opentargets"
ANCIENNE = "26.09"
RECENTE = "26.12"
COLONNES = ("targetId", "diseaseId", "aggregationValue")
# Une source retirée ou effondrée d'une version à l'autre fausse toute comparaison.
BAISSE_TOLEREE = 0.10


def _parquet(dossier):
    """Chemins Parquet triés d'une version, pour un décompte reproductible."""
    return sorted(dossier.glob("*.parquet"))


def couples(dossier):
    """Couples cible–maladie par source. Lecture par colonnes, sans tout charger."""
    import pyarrow.parquet as pq

    par_source = {}
    for chemin in _parquet(dossier):
        fichier = pq.ParquetFile(chemin)
        for lot in fichier.iter_batches(columns=list(COLONNES), batch_size=131072):
            colonnes = lot.to_pydict()
            for cible, maladie, source in zip(colonnes["targetId"],
                                              colonnes["diseaseId"],
                                              colonnes["aggregationValue"]):
                par_source.setdefault(source, set()).add((cible, maladie))
    return par_source


def comparabilite(anciens, recents):
    """Sources disparues et sources dont le volume s'effondre entre deux versions."""
    disparues = sorted(set(anciens) - set(recents))
    apparues = sorted(set(recents) - set(anciens))
    effondrees = sorted(
        source for source in set(anciens) & set(recents)
        if len(recents[source]) < len(anciens[source]) * (1 - BAISSE_TOLEREE)
    )
    comparable = bool(anciens and recents and all(anciens.values())
                      and all(recents.values()) and not (disparues or effondrees))
    return {
        "sources_disparues": disparues,
        "sources_apparues": apparues,
        "sources_en_baisse": effondrees,
        "perimetre_comparable": comparable,
    }


def ecart(anciens, recents, hors_source=("clingen",)):
    """Couples de la version récente absents de l'ancienne, avec et sans une source."""
    tous_anciens = set().union(*anciens.values()) if anciens else set()
    tous_recents = set().union(*recents.values()) if recents else set()
    nouveaux = tous_recents - tous_anciens
    soutien_hors = set()
    mouvements = {}
    for source in sorted(anciens.keys() | recents.keys()):
        avant, apres = anciens.get(source, set()), recents.get(source, set())
        restants = len(avant & apres)
        absents = nouveaux & apres
        if source not in hors_source:
            soutien_hors.update(absents)
        mouvements[source] = {
            "entrees": len(apres) - restants,
            "sorties": len(avant) - restants,
            "solde": len(apres) - len(avant),
            "absents_de_toute_source_ancienne": len(absents),
        }
    return {
        "mouvements_par_source": mouvements,
        "couples_ancienne": len(tous_anciens),
        "couples_recente": len(tous_recents),
        "couples_absents_de_l_ancienne": len(nouveaux),
        "dont_soutenus_hors_" + "_".join(hors_source): len(soutien_hors),
        "couples": nouveaux,
    }


def genes_du_modele(chemin=None):
    """Identifiants Ensembl du modèle métabolique, si la copie locale est présente."""
    import csv

    chemin = chemin or ROOT / "data" / "audit-graphe" / "genes.tsv"
    if not chemin.is_file():
        return None
    with chemin.open(newline="", encoding="utf-8") as flux:
        lignes = csv.reader(flux, delimiter="\t")
        colonne = next(lignes).index("genes")
        return {ligne[colonne].strip() for ligne in lignes if ligne and ligne[colonne].strip()}


def bilan(dossier=DOSSIER, ancienne=ANCIENNE, recente=RECENTE):
    if ancienne == recente:
        return {"statut": "données insuffisantes", "motif": "versions identiques"}
    chemins = {nom: dossier / nom for nom in (ancienne, recente)}
    attendus = {nom: len(_parquet(chemin)) for nom, chemin in chemins.items()}
    if not all(attendus.values()):
        return {"statut": "données insuffisantes", "motif": "version absente",
                "fichiers": attendus}
    anciens, recents = couples(chemins[ancienne]), couples(chemins[recente])
    if not anciens or not recents:
        return {"statut": "données insuffisantes", "motif": "version vide"}
    resultat = {"fichiers": attendus,
                "versions": {"ancienne": ancienne, "recente": recente},
                "couples_par_source": {
                    source: {"ancienne": len(anciens.get(source, ())),
                             "recente": len(recents.get(source, ()))}
                    for source in sorted(set(anciens) | set(recents))},
                **comparabilite(anciens, recents)}
    mesure = ecart(anciens, recents)
    nouveaux = mesure.pop("couples")
    resultat.update(mesure)
    modele = genes_du_modele()
    resultat["couples_metaboliques"] = (
        len({c for c in nouveaux if c[0] in modele}) if modele is not None
        else "données insuffisantes")
    if not resultat["perimetre_comparable"]:
        # Sans périmètre comparable, l'écart ne mesure pas une nouveauté.
        resultat["nouveautes_etablies"] = "données insuffisantes"
    return resultat


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ancienne", default=ANCIENNE)
    parser.add_argument("--recente", default=RECENTE)
    args = parser.parse_args()
    print(json.dumps(bilan(ancienne=args.ancienne, recente=args.recente),
                     ensure_ascii=False, indent=2, sort_keys=True))
