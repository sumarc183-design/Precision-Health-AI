"""Sensibilité du rang à la mention ClinVar sur deux témoins de développement."""
import json

from src.check_annotation_demo import (
    HBS, HBS_CLINVAR_SOURCE, PAH, PAH_CLINVAR_SOURCE, abstention, load_verified_response,
)
from src.classement_moteurs_1_2 import (
    InsufficientData, clinvar_conditions, normalise_identifier, rank_combined, rank_engine_2,
)
from src.sources_candidats_ot import audit


def compare(candidates, conditions, target):
    """Retirer la mention exacte, sans changer l’ensemble ni l’ordre initial."""
    target = normalise_identifier(target)
    candidates = [normalise_identifier(c) for c in candidates]
    conditions = [normalise_identifier(c) for c in conditions]
    if len(candidates) != len(set(candidates)):
        return abstention("candidates dupliquées")
    if target not in candidates:
        return abstention("cible hors des candidates")
    if target not in conditions:
        return abstention("mention déjà absente du témoin")
    masked = [c for c in conditions if c != target]
    baseline = rank_engine_2(candidates)
    full = rank_combined(candidates, conditions)
    removed = rank_combined(candidates, masked)
    return {
        "statut": "contrôle de développement",
        "candidates": len(candidates),
        "rang_B": baseline.index(target) + 1,
        "rang_C": full.index(target) + 1,
        "rang_C_masque": removed.index(target) + 1,
        "autres_conditions_appariees": len(set(candidates) & set(masked)),
    }


def replay():
    reports = audit()
    result = {}
    for symbol, case, source in (("HBB", HBS, HBS_CLINVAR_SOURCE),
                                 ("PAH", PAH, PAH_CLINVAR_SOURCE)):
        response = load_verified_response(*source)
        record = response["result"][case.clinvar_id]
        rows = reports[symbol]["candidates"]
        try:
            result[symbol] = compare([row["id"] for row in rows],
                                     clinvar_conditions(record), case.disease_id)
        except InsufficientData as error:
            result[symbol] = abstention(str(error))
    return result


if __name__ == "__main__":
    try:
        output = replay()
    except (FileNotFoundError, InsufficientData) as error:
        output = abstention(str(error))
    print(json.dumps(output, ensure_ascii=False, indent=2))
