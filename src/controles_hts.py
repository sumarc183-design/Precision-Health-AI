"""Contrôles du criblage primaire HTS, sans lecteur de matrice expérimentale."""

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from src.origines_prism import table
from src.recouvrement_prism import lire
from src.reponse_lignees import missing

VEHICULE = "vehicle_control"
POSITIF = "positive_control"
MESURE = "experimental_treatment"


def plan_hts(lignes):
    """Regrouper les colonnes d'une seule série avant de recevoir les valeurs."""
    plaques = defaultdict(lambda: defaultdict(list))
    colonnes, puits = set(), set()
    supports = {}
    conditions = defaultdict(list)
    for r in lignes:
        if r["screen_id"] != "HTS":
            continue
        plaque, support, position, colonne, role = (
            r[k] for k in ("detection_plate", "compound_plate", "well",
                           "column_name", "perturbation_type"))
        if any(not v or v == "NA" for v in (plaque, support, position, colonne)):
            raise ValueError("Identifiant HTS manquant.")
        if colonne in colonnes or (plaque, position) in puits:
            raise ValueError("Colonne ou position HTS dupliquée.")
        if supports.setdefault(plaque, support) != support or role not in (VEHICULE, POSITIF, MESURE):
            raise ValueError("Plaque ou rôle HTS incohérent.")
        colonnes.add(colonne)
        puits.add((plaque, position))
        plaques[plaque][role].append(colonne)
        if role == MESURE:
            conditions[support, position].append((plaque, colonne, r["broad_id"]))
    if not plaques or any(set(p) != {VEHICULE, POSITIF, MESURE} for p in plaques.values()):
        raise ValueError("Témoins ou mesures HTS absents.")
    for repetitions in conditions.values():
        ids = {identifiant for _, _, identifiant in repetitions}
        if len(ids) != 1 or ids & {"", "NA", None}:
            raise ValueError("Identifiant de condition incohérent.")
    return dict(plaques), dict(conditions)


def centrer_hts(plan, ligne):
    """Une seule lignée fictive. Centrage local avant toute correction ou agrégation."""
    plaques, conditions = plan
    attendues = {c for p in plaques.values() for cols in p.values() for c in cols}
    if not attendues or not isinstance(ligne, dict) or ligne.keys() != attendues:
        return missing("colonnes HTS incomplètes ou étrangères")
    if any(type(x) not in (int, float) or not 0 < x <= sys.float_info.max for x in ligne.values()):
        return missing("mesure HTS invalide")
    fonds = {p: median(math.log2(ligne[c]) for c in roles[VEHICULE])
             for p, roles in plaques.items()}
    valeurs = {c: math.log2(ligne[c]) - fonds[p]
               for reps in conditions.values() for p, c, _ in reps}
    return {"statut": "centrage descriptif", "valeurs": valeurs}


def audit(dossier):
    try:
        plaques, conditions = plan_hts(table(dossier, "primary-screen-replicate-treatment-info.csv"))
        catalogue = {r["broad_id"] for r in lire(
            dossier, "primary-screen-replicate-collapsed-treatment-info.csv")
            if r["screen_id"] == "HTS"}
    except FileNotFoundError:
        return missing("métadonnées absentes")
    comptes = Counter(reps[0][2] for reps in conditions.values())
    if comptes.keys() != catalogue:
        raise ValueError("Catalogue HTS discordant.")
    return {
        "plaques": len(plaques),
        "vehicules_par_plaque": sorted({len(p[VEHICULE]) for p in plaques.values()}),
        "positifs_par_plaque": sorted({len(p[POSITIF]) for p in plaques.values()}),
        "conditions": len(conditions),
        "repetitions": sorted({len(v) for v in conditions.values()}),
        "identifiants_broad": len(comptes),
        "identifiants_multi_positions": sum(n > 1 for n in comptes.values()),
        "controle_qualite_numerique": "non effectué",
    }


if __name__ == "__main__":
    print(json.dumps(audit(Path("data/controle-prism")), ensure_ascii=False))
