"""Audit des structures de développement DP7, sans lecture de réponses."""

import argparse
import csv
import io
import json
import re
from functools import lru_cache
from collections import defaultdict

from src.controle_dp7 import PLAN, panel, table
from src.faisabilite_prism_24q2 import ROOT, charger
from src.identite_transfert import cles_par_id, lire_hub, recouper_versions
from src.recouvrement_rep1m import identifiant, normal
from src.reponse_lignees import missing


def index_hub(lignes):
    """Les SMILES sont sensibles à la casse. Ne jamais les passer en minuscules."""
    index = defaultdict(set)
    for r in lignes:
        s = r["smiles"].strip()
        if normal(s) and re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", r["InChIKey"]):
            index[s].add(r["InChIKey"])
    return index


def bilan(anciens, nouveaux, historique, versions, convertir=None):
    if not anciens or not nouveaux or anciens & nouveaux:
        return missing("panel ambigu")
    structures = defaultdict(set)
    for r in historique:
        if r["screen_id"] == "HTS" and r["broad_id"] in anciens and normal(r["smiles"]):
            structures[r["broad_id"]].add(r["smiles"].strip())
    versions = [list(v) for v in versions]
    index = index_hub(r for version in versions for r in version)
    exactes, calculees = [], []
    ambigues = erreurs = accords = desaccords = 0
    multiples = incompletes = divergentes = 0
    for ident, valeurs in structures.items():
        if len(valeurs) != 1:
            ambigues += 1
            continue
        s, = valeurs
        cles = index.get(s, set())
        for cle in cles:
            exactes.append(dict(broad_id=ident, InChIKey=cle, deprecated_broad_id=""))
        if convertir is None:
            continue
        champs = [v.strip() for v in s.split(", ")]
        multiples += len(champs) > 1
        candidats = {v for v in champs if normal(v)}
        conversions = {v: convertir(v) for v in sorted(candidats)}
        valides = {k for k in conversions.values()
                   if k and re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", k)}
        incompletes += any(not normal(v) for v in champs) or any(
            not k or k not in valides for k in conversions.values())
        if not valides:
            erreurs += 1
            continue
        divergentes += len(valides) > 1
        for cle in valides:
            calculees.append(dict(broad_id=ident, InChIKey=cle, deprecated_broad_id=""))
        if len(cles) == 1:
            if valides == cles:
                accords += 1
            else:
                desaccords += 1

    def comparer(*supplements):
        r = recouper_versions(anciens, nouveaux, [*versions, *supplements], set())
        return dict(dp7=r["dp7"], rep1m=r["rep1m"],
                    connectivites_possibles=r["connectivites_possibles"])

    resultat = dict(sans_structure=len(anciens - structures.keys()), ambigues=ambigues,
                    initial=comparer(), par_texte=comparer(exactes), passage_autorise=False)
    sans_cle = anciens - structures.keys()
    if sans_cle:
        r = recouper_versions(sans_cle, nouveaux, versions, set())
        resultat["sans_structure_ni_cle"] = r["dp7"]["absentes"]
    else:
        resultat["sans_structure_ni_cle"] = 0
    if convertir is not None:
        avant, _ = cles_par_id(anciens, versions)
        apres, _ = cles_par_id(anciens, [*versions, exactes, calculees])
        absentes = [apres[i] for i in anciens if not avant[i]]
        resultat["initialement_absentes"] = dict(
            uniques=sum(len(v) == 1 for v in absentes),
            conflits=sum(len(v) > 1 for v in absentes),
            absentes=sum(not v for v in absentes))
        resultat["plusieurs_connectivites"] = sum(
            len({cle[:14] for cle in valeurs}) > 1 for valeurs in apres.values())
        resultat.update(converties=len(structures) - ambigues - erreurs, echecs=erreurs,
                        multiples=multiples, incompletes=incompletes, divergentes=divergentes,
                        accords_texte=accords, desaccords_texte=desaccords,
                        cumule=comparer(exactes, calculees))
    return resultat


def conversion_rdkit():
    from rdkit import Chem, rdBase

    if rdBase.rdkitVersion != "2026.09.3" or not Chem.inchi.INCHI_AVAILABLE:
        raise ValueError("Version RDKit ou prise en charge InChI incompatible.")
    params = Chem.SmilesParserParams()
    params.parseName = False
    params.allowCXSMILES = False

    @lru_cache(maxsize=8192)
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


def audit(data, convertir=None):
    racine = data / "controle-prism"
    lignes = list(table(racine, "primary-screen-replicate-treatment-info.csv"))
    _, _, ids, plan = panel(lignes)[:4]
    if plan != PLAN or len(ids) != 4139:
        raise ValueError("Panel DP7 modifié.")
    catalogue = csv.DictReader(io.StringIO(charger(racine / "24q2" / "46630981.csv")))
    nouveaux = [identifiant(r) for r in catalogue if r["screen"] == "REP.1M"]
    if len(nouveaux) != 1278 or len(set(nouveaux)) != len(nouveaux):
        raise ValueError("Inventaire REP1M modifié.")
    versions = [list(lire_hub(racine, an)) for an in (2020, 2024)]
    return bilan(set(ids), set(nouveaux), lignes, versions, convertir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rdkit", action="store_true")
    args = parser.parse_args()
    try:
        resultat = audit(ROOT / "data", conversion_rdkit() if args.rdkit else None)
    except ModuleNotFoundError as exc:
        if exc.name != "rdkit":
            raise
        resultat = missing("RDKit absent")
    except FileNotFoundError:
        resultat = missing("métadonnées absentes")
    print(json.dumps(resultat, ensure_ascii=False))
