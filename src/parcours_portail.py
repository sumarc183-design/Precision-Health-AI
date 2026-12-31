"""Parcours fermé sur entrées fictives. Aucun accès aux matrices ni aux API."""

import argparse
import json

from src.check_pharmcat_demo import gene_result
from src.classement_moteurs_1_2 import rank_combined, rank_engine_2
from src.development_demo import evaluate_synthetic_vcf
from src.identite_transfert import classer_si_separe
from src.reponse_lignees import missing

CAS = ("cite", "non_cite", "profil_inverse", "sans_profil", "sans_appel", "manquant")
HYPOTHESES = ("DEMO:A", "DEMO:B", "DEMO:C")


def transfert(profil, ordre):
    """Chaque hypothèse pointe vers un candidat fictif. Le rang n'est pas un attribut."""
    vecteurs = {"DEMO:A": [1, 3], "DEMO:B": [1, 1], "DEMO:C": [3, 1]}
    return classer_si_separe(
        {"p": [1, 0], "q": [0, 1]}, {"x": [1, 0], "y": [0, 1]},
        {"p": {"x": 1, "y": 0}, "q": {"x": 0, "y": 1}},
        {"r": profil}, {k: vecteurs[k] for k in ordre},
        familles_origines={"p": "P", "q": "Q", "r": "R"},
        familles_chimiques={k: k for k in ("x", "y", *ordre)},
        lots_appris={"p": ("a", "b", "c"), "q": ("a", "b", "c")},
        lots_reserves={"r": ("d", "e", "f")})


def controle_appel(absent):
    """Tester la lecture d'un résultat fictif au format du matcher, sans exécuter Java."""
    sortie = {"results": [{
        "gene": "DEMO", "diplotypes": [] if absent else [{"name": "FICTIF-1"}],
        "matchData": {"missingPositions": [], "missingRequiredPositions": []},
        "uncallableHaplotypes": None, "warnings": [],
    }]}
    return gene_result(sortie, "DEMO")


def executer(mode):
    if mode not in CAS:
        raise ValueError("Scénario inconnu.")
    m1 = evaluate_synthetic_vcf(missing_genotype=mode == "manquant")
    if m1["statut"] != "piste de recherche":
        return {"statut": "données insuffisantes", "m1": m1,
                "m2": missing("génotype absent"), "m3": missing("aucun candidat"),
                "m4": missing("génotype absent")}

    citee = "DEMO:A" if mode == "non_cite" else "DEMO:C"
    reference = rank_engine_2(HYPOTHESES)
    ordre = rank_combined(reference, [citee])
    m2 = {"reference": reference, "ordre": ordre, "citee": citee}
    profil = [0, 1] if mode == "profil_inverse" else [1, 0]
    m3 = (missing("profil absent") if mode == "sans_profil"
          else transfert(profil, ordre))
    m4 = controle_appel(mode == "sans_appel")
    complet = m3["statut"] == "exploratoire" and m4["statut"] == "appel documenté"
    return {"statut": "exemple complet" if complet else "données insuffisantes",
            "m1": m1, "m2": m2, "m3": m3, "m4": m4}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cas", choices=CAS)
    print(json.dumps(executer(parser.parse_args().cas), ensure_ascii=False))
