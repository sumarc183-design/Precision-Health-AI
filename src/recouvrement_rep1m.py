"""Audit agrégé des annotations de REP1M, sans matrice ni réponse expérimentale."""

import csv
import io
import json
import re
from collections import Counter, defaultdict

from src.controle_dp7 import PLAN, panel, table
from src.faisabilite_prism_24q2 import ROOT, charger, verifier_mesures
from src.moteur3_reference_graphe import parse_model
from src.precontrole_metabolique import verified
from src.reponse_lignees import missing


def normal(texte):
    t = texte.strip().casefold()
    return "" if t in {"na", "n/a", "-", "nan", "none", "null", "unknown",
                       "not available", "not applicable"} else t


def identifiant(ligne):
    return ligne["IDs"].removeprefix("BRD:")


def recouvrement(catalogue, mesures, historique, genes, actifs):
    """Les rapprochements de libellés ne constituent pas une preuve d'identité."""
    verifier_mesures(mesures)
    anciens = {r["broad_id"] for r in historique}
    primaires = [r for r in catalogue if r["screen"] == "REP.PRIMARY"]
    correspondances = [r for r in primaires if identifiant(r) in anciens]
    nouveaux = [r for r in catalogue if r["screen"] == "REP.1M"]
    ids = {identifiant(r) for r in nouveaux}
    if (not anciens or not primaires or not ids or len(ids) != len(nouveaux)
            or not all(normal(i) for i in anciens | ids)):
        raise ValueError("Catalogue absent ou dupliqué.")
    if len(correspondances) != len({identifiant(r) for r in correspondances}):
        raise ValueError("Correspondance historique ambiguë.")
    noms = {normal(r["name"]) for r in historique}
    noms.update(normal(r["Drug.Name"]) for r in correspondances)
    occurrences = Counter(normal(r["Drug.Name"]) for r in nouveaux)
    groupes = defaultdict(lambda: defaultdict(list))
    for r in mesures:
        if r["screen"] == "REP1M" and r["perturbation_type"] == "trt_cp":
            groupes[r["broad_id"]][r["culture"]].append(
                (r["compound_plate"], r["rep"], r["perturbation_well"]))
    if set(groupes) != ids:
        raise ValueError("Inventaires discordants.")

    def triplet(cle):
        a, b = (groupes[cle][g] for g in ("PR500A", "PR500B"))
        return (len(a) == 3 and sorted(a) == sorted(b)
                and all(normal(p) and normal(w) for p, _, w in a)
                and len({p for p, _, _ in a}) == 1
                and {rep for _, rep, _ in a} == {"X1", "X2", "X3"})

    symboles, alias = defaultdict(set), defaultdict(set)
    for r in genes:
        symbole = r["geneSymbols"].strip()
        if symbole and r["genes"] in actifs:
            symboles[symbole].add(r["genes"])
        for nom in [symbole, *r["geneAliases"].split(";")]:
            if normal(nom):
                alias[normal(nom)].add(r["genes"])

    def cibles(champs):
        return {s.strip() for texte in champs for s in texte.split(",") if normal(s)}

    def correspondances_possibles(champs):
        return {g for t in cibles(champs) for g in alias.get(normal(t), ())}

    dp7 = cibles(r["target"] for r in historique)
    elargi = correspondances_possibles(r["repurposing_target"] for r in primaires)
    rapproche = correspondances_possibles(dp7)
    rapproche.update(correspondances_possibles(r["repurposing_target"] for r in correspondances))
    retenus = []
    for r in nouveaux:
        nom = normal(r["Drug.Name"])
        if (nom and occurrences[nom] == 1 and nom not in noms and identifiant(r) not in anciens
                and triplet(identifiant(r))):
            retenus.append(r)
    simples = [r["repurposing_target"].strip() for r in retenus
               if normal(r["repurposing_target"]) and "," not in r["repurposing_target"]
               and len(symboles.get(r["repurposing_target"].strip(), ())) == 1]
    directs = {g for t in dp7 for g in symboles.get(t, ())}
    absents = Counter(next(iter(symboles[t])) for t in simples if not symboles[t] & directs)
    ambigus = {g for t in simples if len(alias[normal(t)]) != 1 for g in symboles[t]}
    restants = set(absents) - rapproche - ambigus
    non_retrouves = restants - elargi
    return dict(
        dp7=len(anciens), dp7_rapproches=len(correspondances),
        identifiants_communs=len(ids & anciens),
        entrees=len(ids), sans_cible=sum(not normal(r["repurposing_target"]) for r in nouveaux),
        dp7_sans_cible=len(anciens - {r["broad_id"] for r in historique if normal(r["target"])}),
        triplets_communs=sum(triplet(i) for i in ids),
        apres_filtre_nom_et_structure=len(retenus), cibles_simples=len(simples),
        genes_simples=len(set().union(*(symboles[t] for t in simples))),
        absents_dp7_litteral=len(absents), entrees_absentes_dp7=sum(absents.values()),
        ambigus_ou_recoupes_dp7_elargi=len(set(absents) - restants),
        retrouves_hors_dp7_dans_primary=len(restants & elargi),
        non_retrouves=len(non_retrouves),
        entrees_non_retrouvees=sum(absents[g] for g in non_retrouves),
        nouveaute="données insuffisantes", passage_lance=False)


def audit(data):
    def lire(nom):
        return list(csv.DictReader(io.StringIO(charger(data / "controle-prism" / "24q2" / nom))))

    brut = list(table(data / "controle-prism", "primary-screen-replicate-treatment-info.csv"))
    plan = panel(brut)
    if plan[3] != PLAN or len(plan[2]) != 4139:
        raise ValueError("Panel DP7 modifié.")
    ids = set(plan[2])
    historique = [r for r in brut if r["screen_id"] == "HTS" and r["broad_id"] in ids]
    dossier = data / "audit-graphe"
    regles = parse_model(verified(dossier / "Human-GEM.yml").decode().splitlines())[1]
    actifs = set(re.findall(r"ENSG[0-9]+", " ".join(regles.values())))
    genes = csv.DictReader(verified(dossier / "genes.tsv").decode().splitlines(), delimiter="\t")
    return recouvrement(lire("46630981.csv"), lire("46631146.csv"), historique, genes, actifs)


if __name__ == "__main__":
    try:
        bilan = audit(ROOT / "data")
    except FileNotFoundError:
        bilan = missing("métadonnées absentes")
    print(json.dumps(bilan, ensure_ascii=False))
