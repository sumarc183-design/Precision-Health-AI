"""Faisabilité DP7 vers REP1M sur métadonnées. Aucun tirage ni accès aux réponses."""

import csv
import io
import json
import re
from collections import Counter, defaultdict

from src.controle_dp7 import PLAN, panel, table
from src.faisabilite_prism_24q2 import ROOT, audit as audit_axes, charger
from src.identite_transfert import lire_hub
from src.recouvrement_rep1m import identifiant, normal
from src.reponse_lignees import missing
from src.separation_prism import composantes
from src.structures_dp7 import conversion_rdkit


def lecteur_hub():
    """Lire les annotations CXSMILES complètes, sans accepter de noms libres."""
    from rdkit import Chem, rdBase

    params = Chem.SmilesParserParams()
    params.allowCXSMILES = True
    params.strictCXSMILES = True
    params.parseName = False

    def convertir(texte):
        with rdBase.BlockLogs():
            try:
                mol = Chem.MolFromSmiles(texte, params)
                if mol is None or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
                    return None
                return Chem.MolToInchiKey(mol)
            except (ValueError, RuntimeError):
                return None

    return convertir


def compter(anciens, nouveaux, cles, liens, incomplets):
    """Conserver les intermédiaires hors panel et les clés en conflit dans le graphe."""
    if not anciens or not nouveaux or anciens & nouveaux:
        raise ValueError("Inventaires absents ou superposés.")
    graphe = set(liens)
    for code, valeurs in cles.items():
        for cle in valeurs:
            if not re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", cle):
                raise ValueError("Clé mal formée.")
            graphe.add((code, "bloc:" + cle[:14]))
    groupes = {"dp7": Counter(), "rep1m": Counter()}
    for famille in composantes(anciens | nouveaux | set(cles), graphe):
        commun = bool(famille & anciens and famille & nouveaux)
        for lot, ids in (("dp7", anciens), ("rep1m", nouveaux)):
            membres = famille & ids
            if not membres:
                continue
            if commun:
                motif = "partagees"
            elif len(membres) > 1:
                motif = "doublons"
            elif membres & incomplets:
                motif = "incompletes"
            elif (len(cles.get(next(iter(membres)), ())) != 1
                  or len({v for i in famille for v in cles.get(i, ())}) != 1):
                motif = "cles_non_uniques"
            else:
                motif = "plafond"
            groupes[lot][motif] += len(membres)
    return {lot: {m: compte[m] for m in ("partagees", "doublons", "incompletes",
                                        "cles_non_uniques", "plafond")}
            for lot, compte in groupes.items()}


def examiner(hist, catalogue, versions, convertir, convertir_hub=None, mesures=None):
    noms = defaultdict(set)
    structures = defaultdict(set)
    nouveaux = set()
    anciens = set()
    liens = set()
    cles = defaultdict(set)
    incomplets = set()
    for r in hist:
        i = r["broad_id"]
        anciens.add(i)
        noms[i].add(normal(r["name"]))
        structures[i].update(s.strip() for s in r["smiles"].split(", "))
    for r in catalogue:
        i = identifiant(r)
        if r["screen"] == "REP.1M":
            if i in nouveaux:
                raise ValueError("Entrée REP1M dupliquée.")
            nouveaux.add(i)
        elif r["screen"] != "REP.PRIMARY":
            continue
        noms[i].add(normal(r["Drug.Name"]))
        noms[i].update(normal(s) for s in r["Synonyms"].split(", "))
    for i, valeurs in noms.items():
        liens.update((i, "nom:" + v) for v in valeurs if v)
    for version in versions:
        for r in version:
            i = r["broad_id"]
            if not normal(i):
                continue
            for alias in r["deprecated_broad_id"].split("|"):
                if normal(alias):
                    liens.add((i, alias.strip()))
            if re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", r["InChIKey"]):
                cles[i].add(r["InChIKey"])
            if normal(r["smiles"]):
                liens.add((i, "texte:" + r["smiles"].strip()))
                if i in nouveaux:
                    structures[i].add(r["smiles"].strip())
    extensions = set()
    for i in sorted(anciens | nouveaux):
        if not structures[i] or not any(noms[i]):
            incomplets.add(i)
        for s in sorted(structures[i]):
            lecteur = convertir
            if i in nouveaux and " |" in s:
                extensions.add(i)
                if convertir_hub is not None:
                    lecteur = convertir_hub
            cle = lecteur(s) if normal(s) else None
            if cle:
                liens.add((i, "texte:" + s))
                cles[i].add(cle)
            else:
                incomplets.add(i)
    resultat = compter(anciens, nouveaux, cles, liens, incomplets)
    if convertir_hub is not None:
        prudent = compter(anciens, nouveaux, cles, liens, incomplets | extensions)
        resultat["plafond_rep1m_sans_extension"] = prudent["rep1m"]["plafond"]
        resultat["avec_extension"] = len(extensions)
    if mesures is not None:
        stats, triplets, stricts = controle_b(mesures)
        for nom, lot in (("triplets", triplets), ("stricts", stricts)):
            exclus = incomplets | extensions | (nouveaux - lot)
            stats["plafond_" + nom] = compter(anciens, nouveaux, cles, liens, exclus)["rep1m"]["plafond"]
        resultat["controle_b"] = stats
    return resultat


def controle_b(mesures):
    """Compatibilité structurelle avec la règle des 32 témoins DP7."""
    plaques = defaultdict(Counter)
    groupes = defaultdict(set)
    puits = set()
    sorties = defaultdict(list)
    for r in mesures:
        if r["screen"] != "REP1M" or r["culture"] != "PR500B":
            continue
        plaque, support = r["prism_replicate"], r["compound_plate"]
        place = (plaque, r["perturbation_well"])
        if place in puits or not all(normal(k) for k in (*place, support)):
            raise ValueError("Puits absent ou dupliqué.")
        puits.add(place)
        role = r["perturbation_type"]
        plaques[plaque][role] += 1
        groupes[support].add(plaque)
        if role == "trt_cp":
            sorties[r["broad_id"]].append(r)
    if not sorties or sum(map(len, groupes.values())) != len(plaques):
        raise ValueError("Affectation de plaque ambiguë.")
    conformes = {k for k, c in plaques.items() if c["ctl_vehicle"] == c["trt_poscon"] == 32}
    triplets, stricts = set(), set()
    position_fixe = 0
    for ident, lignes in sorties.items():
        p = {r["prism_replicate"] for r in lignes}
        if (len(lignes) != 3 or len(p) != 3
                or len({(r["compound_plate"], r["dose"])
                        for r in lignes}) != 1
                or not normal(lignes[0]["dose"])
                or {r["rep"] for r in lignes} != {"X1", "X2", "X3"}
                or p != groupes[lignes[0]["compound_plate"]]):
            continue
        triplets.add(ident)
        position_fixe += len({r["perturbation_well"] for r in lignes}) == 1
        if p <= conformes:
            stricts.add(ident)
    return dict(plaques=len(plaques), plaques_conformes=len(conformes),
                position_fixe=position_fixe, triplets=len(triplets), triplets_stricts=len(stricts)), triplets, stricts


def audit(data):
    axes = audit_axes(data)["rep1m"]
    racine = data / "controle-prism"
    lignes = list(table(racine, "primary-screen-replicate-treatment-info.csv"))
    _, _, ids, plan = panel(lignes)[:4]
    if plan != PLAN or len(ids) != 4139:
        raise ValueError("Panel modifié.")
    ids = set(ids)
    hist = [r for r in lignes if r["screen_id"] == "HTS" and r["broad_id"] in ids]
    cat = list(csv.DictReader(io.StringIO(charger(racine / "24q2" / "46630981.csv"))))
    if sum(r["screen"] == "REP.1M" for r in cat) != 1278:
        raise ValueError("Catalogue incomplet.")
    versions = [list(lire_hub(racine, an)) for an in (2020, 2024)]
    mesures = csv.DictReader(io.StringIO(charger(racine / "24q2" / "46631146.csv")))
    groupes = examiner(hist, cat, versions, conversion_rdkit(), lecteur_hub(), mesures)
    if sum(groupes["dp7"].values()) != len(ids):
        raise ValueError("Inventaire DP7 incomplet.")
    return dict(composes=groupes, plafond_origines_b=axes["plafond_b"],
                plaques_communes_a_b=axes["plaques_communes"],
                statut="données insuffisantes", passage_autorise=False)


if __name__ == "__main__":
    try:
        resultat = audit(ROOT / "data")
    except FileNotFoundError:
        resultat = missing("métadonnées absentes")
    except ModuleNotFoundError as exc:
        if exc.name != "rdkit":
            raise
        resultat = missing("RDKit absent")
    print(json.dumps(resultat, ensure_ascii=False))
