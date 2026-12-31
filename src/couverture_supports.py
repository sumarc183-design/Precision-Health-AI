"""Audit de couverture des supports REP1M à partir des seules métadonnées."""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict

from src.faisabilite_prism_24q2 import ROOT, charger, verifier_mesures
from src.recouvrement_rep1m import identifiant, normal
from src.reponse_lignees import missing
from src.separation_transfert import controle_b


def decrire(mesures, catalogue):
    lignes = [r for r in mesures if r["screen"] == "REP1M" and r["culture"] == "PR500B"]
    _, triplets, stricts = controle_b(lignes)
    annotations = {}
    for r in catalogue:
        if r["screen"] == "REP.1M":
            cle = identifiant(r)
            if not normal(cle) or cle in annotations:
                raise ValueError("Identifiant de composé absent ou dupliqué.")
            annotations[cle] = r
    inventaire = {r["broad_id"] for r in lignes if r["perturbation_type"] == "trt_cp"}
    if inventaire != set(annotations):
        raise ValueError("Les inventaires de B et du catalogue diffèrent.")
    if not stricts or stricts == triplets:
        return missing("deux groupes de triplets requis")

    par_support = defaultdict(set)
    controles = defaultdict(lambda: defaultdict(Counter))
    for r in lignes:
        support = r["compound_plate"]
        role = r["perturbation_type"]
        controles[support][r["prism_replicate"]][role] += 1
        if role == "trt_cp" and r["broad_id"] in triplets:
            par_support[support].add(r["broad_id"])

    def couverture(ids):
        cibles = {s for i in ids for t in annotations[i]["repurposing_target"].split(",")
                  if (s := normal(t))}
        return dict(entrees=len(ids), avec_cible=sum(
            bool(normal(annotations[i]["repurposing_target"])) for i in ids),
            avec_mecanisme=sum(bool(normal(annotations[i]["MOA"])) for i in ids),
            cibles_distinctes=len(cibles)), cibles

    supports = {}
    for nom, plaques in sorted(controles.items()):
        comptes, _ = couverture(par_support[nom])
        supports[nom] = dict(**comptes, stricts=len(par_support[nom] & stricts),
                             vehicules=sorted(p["ctl_vehicle"] for p in plaques.values()),
                             positifs=sorted(p["trt_poscon"] for p in plaques.values()))
    inclus, a = couverture(stricts)
    exclus, b = couverture(triplets - stricts)
    return dict(inventaire=len(inventaire), sans_triplet=len(inventaire - triplets),
                supports=supports, stricts=inclus, autres_triplets=exclus,
                supports_representes=sum(s["stricts"] > 0 for s in supports.values()),
                cibles_communes=len(a & b), cibles_uniquement_exclues=len(b - a),
                passage_autorise=False, performance="non mesurée")


def couverture_prudente(data, mesures, catalogue):
    """Conserver le graphe complet, restreindre uniquement le décompte final."""
    from src.controle_dp7 import PLAN, panel, table
    from src.identite_transfert import lire_hub
    from src.separation_transfert import examiner, lecteur_hub
    from src.structures_dp7 import conversion_rdkit

    racine = data / "controle-prism"
    lignes = list(table(racine, "primary-screen-replicate-treatment-info.csv"))
    _, _, ids, plan = panel(lignes)[:4]
    if plan != PLAN or len(ids) != 4139:
        raise ValueError("Panel DP7 modifié.")
    ids = set(ids)
    hist = [r for r in lignes if r["screen_id"] == "HTS" and r["broad_id"] in ids]
    versions = [list(lire_hub(racine, an)) for an in (2020, 2024)]
    convertir, extension = conversion_rdkit(), lecteur_hub()
    def effectifs(groupe):
        lignes_b = [r for r in mesures if r["perturbation_type"] != "trt_cp"
                    or r["broad_id"] in groupe]
        resultat = examiner(hist, catalogue, versions, convertir, extension, lignes_b)
        return resultat["controle_b"]

    groupes = {}
    for champ in (None, "repurposing_target", "MOA"):
        groupe = {identifiant(r) for r in catalogue if r["screen"] == "REP.1M"
                  and (champ is None or normal(r[champ]))}
        stats = effectifs(groupe)
        n = stats["plafond_stricts"]
        groupes[champ or "total"] = dict(stricts=n, autres=stats["plafond_triplets"] - n)
    return groupes


def audit(data, prudent=False):
    def lire(nom):
        contenu = charger(data / "controle-prism" / "24q2" / nom)
        return list(csv.DictReader(io.StringIO(contenu)))
    mesures = lire("46631146.csv")
    verifier_mesures(mesures)
    catalogue = lire("46630981.csv")
    resultat = decrire(mesures, catalogue)
    if prudent and "supports" in resultat:
        resultat["prudent"] = couverture_prudente(data, mesures, catalogue)
    return resultat


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prudent", action="store_true")
    args = parser.parse_args()
    try:
        resultat = audit(ROOT / "data", args.prudent)
    except ModuleNotFoundError as exc:
        if exc.name != "rdkit":
            raise
        resultat = missing("RDKit absent")
    except FileNotFoundError:
        resultat = missing("métadonnées absentes")
    print(json.dumps(resultat, ensure_ascii=False))
