"""Dossier de développement HBB/PAH. Aucun vote entre sources."""
import json
import subprocess
import sys
from pathlib import Path

from src.check_annotation_demo import (
    BENIGN_CLASSES, PATHOGENIC_CLASSES, HBS, PAH, abstention,
    normalize_classification, valid_score,
)
from src.classement_moteurs_1_2 import InsufficientData
from src.signal_capacite import capacity_signal

CASES = {"HBB": HBS, "PAH": PAH}


def development_reports():
    for gene in CASES:
        args = ["--pah"] if gene == "PAH" else []
        output = subprocess.check_output(
            [sys.executable, "-B", "-X", "utf8", "-m", "src.check_annotation_demo",
             *args, "--hypothesis", "complet"], cwd=Path(__file__).resolve().parents[1])
        yield gene, json.loads(output)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def annotation(report, case):
    cv = report.get("niveau_de_preuve")
    am = report.get("prediction_alphamissense")
    if (not isinstance(cv, dict) or cv.get("source") != "ClinVar"
            or cv.get("condition") != case.disease_id.replace("_", ":")
            or not text(cv.get("statut_de_revue"))
            or not text(cv.get("classification"))
            or normalize_classification(cv["classification"]) not in PATHOGENIC_CLASSES
            or not text(cv.get("version"))):
        return abstention("preuve ClinVar absente ou incompatible")
    accession, _, version = cv["version"].partition(".")
    if accession != "VCV" + case.clinvar_id.zfill(9) or not version.isdecimal():
        return abstention("accession ClinVar incompatible")
    if (not isinstance(am, dict) or am.get("source") != "Ensembl VEP + AlphaMissense"
            or am.get("version_ensembl") != "116" or not text(am.get("am_class"))
            or not valid_score(am.get("am_pathogenicity"))):
        return abstention("prédiction incomplète")
    label = normalize_classification(am["am_class"])
    if label not in BENIGN_CLASSES | PATHOGENIC_CLASSES:
        return abstention("prédiction indéterminée")
    comparison = "discordance" if label in BENIGN_CLASSES else "concordance de catégorie"
    if report.get("comparaison_des_sources") != comparison:
        return abstention("comparaison incohérente")
    return {"statut": comparison, "clinvar": cv, "prediction": am}


def association(report, case):
    ot = report.get("contexte_gene_maladie")
    if (not isinstance(ot, dict) or ot.get("source") != "Open Targets"
            or ot.get("version") != {"year": "26", "month": "09", "iteration": None}
            or not isinstance(ot.get("disease"), dict)
            or ot["disease"].get("id") != case.disease_id
            or not valid_score(ot.get("score"))):
        return abstention("contexte Open Targets incompatible")
    rows = ot.get("datasourceScores")
    if not isinstance(rows, list) or not rows:
        return abstention("sources Open Targets absentes")
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or not text(row.get("id"))
                or not valid_score(row.get("score")) or row["id"] in seen):
            return abstention("contribution absente ou dupliquée")
        seen.add(row["id"])
    return {"statut": "association documentée", "contexte": ot,
            "recouvrements_possibles": sorted(seen & {"eva", "uniprot_variants",
                                                      "uniprot_literature"})}


def mechanism(simulation, gene, case):
    if (not isinstance(simulation, dict) or simulation.get("allele") != case.spdi
            or not text(simulation.get("modele"))):
        return abstention("simulation sans modèle ou sans lien explicite à cet allèle")
    try:
        signal = capacity_signal(simulation, gene)
    except InsufficientData as error:
        return abstention(str(error))
    return {"statut": "signal expérimental", "signal": signal,
            "modele": simulation["modele"], "profil": simulation["profil"],
            "contraintes": simulation["contraintes"]}


def fuse(gene, report, simulation=None):
    if gene not in CASES or not isinstance(report, dict):
        return abstention("cas de développement absent")
    case = CASES[gene]
    if report.get("statut") != "piste de recherche" or report.get("allele") != case.spdi:
        return abstention("jointure indisponible ou allèle incompatible")
    parts = {"m1": annotation(report, case), "m2": association(report, case),
             "m3": mechanism(simulation, gene, case)}
    missing = [k for k, v in parts.items() if v["statut"] == "données insuffisantes"]
    status = abstention(", ".join(missing)) if missing else {"statut": "dossier documenté"}
    return {**status, "gene": gene, "allele": case.spdi,
            "independance": "non démontrée", **parts}


if __name__ == "__main__":
    print(json.dumps([fuse(g, r) for g, r in development_reports()], ensure_ascii=False))
