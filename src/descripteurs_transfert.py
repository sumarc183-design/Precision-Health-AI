"""Descripteurs chimiques communs au transfert. Audit des seules métadonnées."""

import csv
import io
import json
from collections import Counter
from functools import lru_cache

from src.controle_dp7 import PLAN, panel, table
from src.faisabilite_prism_24q2 import ROOT, charger, verifier_mesures
from src.identite_transfert import classer_si_separe, lire_hub
from src.recouvrement_rep1m import identifiant, normal
from src.reponse_lignees import missing

TAILLE = 2048


def lecteur():
    from rdkit import Chem, rdBase
    from rdkit.Chem import rdFingerprintGenerator

    if rdBase.rdkitVersion != "2026.09.3" or not Chem.inchi.INCHI_AVAILABLE:
        raise ValueError("version RDKit ou prise en charge InChI incompatible")
    params = Chem.SmilesParserParams()
    params.parseName = False
    params.allowCXSMILES = False
    generateur = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=TAILLE, includeChirality=True)

    @lru_cache(maxsize=8192)
    def convertir(texte):
        with rdBase.BlockLogs():
            try:
                mol = Chem.MolFromSmiles(texte, params)
                if mol is None or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
                    return None
                cle = Chem.MolToInchiKey(mol)
                bits = tuple(generateur.GetFingerprint(mol).GetOnBits())
                return (cle, bits) if cle and bits else None
            except (ValueError, RuntimeError):
                return None

    return convertir


def _fiche(valeurs, convertir):
    if (not isinstance(valeurs, (list, tuple, set)) or not valeurs
            or any(not isinstance(s, str) or not normal(s) for s in valeurs)):
        return "absente", None
    if any("|" in s for s in valeurs):
        return "extension", None
    fiches = {convertir(s.strip()) for s in valeurs}
    if None in fiches:
        return "illisible", None
    if len({cle for cle, _ in fiches}) != 1:
        return "cles_multiples", None
    if len(fiches) != 1:
        return "vecteurs_multiples", None
    return "unique", fiches.pop()


def _index(inventaire, convertir):
    etats = Counter()
    empreintes = {}
    for valeurs in inventaire.values():
        etat, fiche = _fiche(valeurs, convertir)
        etats[etat] += 1
        if fiche:
            cle, bits = fiche
            empreintes.setdefault(bits, set()).add(cle)
    bilan = dict(total=len(inventaire), etats=dict(sorted(etats.items())),
                 vecteurs_distincts=len(empreintes),
                 vecteurs_avec_plusieurs_cles=sum(len(v) > 1 for v in empreintes.values()))
    return bilan, empreintes


def bilan_catalogues(anciens, nouveaux, convertir):
    dp7, a = _index(anciens, convertir)
    rep1m, b = _index(nouveaux, convertir)
    communs = a.keys() & b.keys()
    return dict(dp7=dp7, rep1m=rep1m, vecteurs_communs=len(communs),
                communs_sans_cle_identique=sum(a[i].isdisjoint(b[i]) for i in communs),
                passage_autorise=False)


def classer_structures(profils, connus, indicateurs, origines, candidats, *,
                       familles_origines, familles_chimiques, lots_appris, lots_reserves):
    """Entrées par identifiant, chaque valeur contient toutes les écritures disponibles."""
    if not all(isinstance(d, dict) and d for d in (connus, candidats)):
        return missing("inventaire chimique incomplet")
    try:
        convertir = lecteur()
    except (ModuleNotFoundError, ValueError):
        return missing("lecteur chimique indisponible")
    blocs, vecteurs = set(), set()
    matrices = []
    for lot in (connus, candidats):
        lignes = {}
        for ident, valeurs in lot.items():
            etat, fiche = _fiche(valeurs, convertir)
            if fiche is None:
                return missing("structure non résolue (" + etat + ")")
            cle, bits = fiche
            if cle[:14] in blocs or bits in vecteurs:
                return missing("connectivité ou vecteur chimique répété")
            blocs.add(cle[:14])
            vecteurs.add(bits)
            ligne = [0] * TAILLE
            for bit in bits:
                ligne[bit] = 1
            lignes[ident] = ligne
        matrices.append(lignes)
    return classer_si_separe(
        profils, matrices[0], indicateurs, origines, matrices[1],
        familles_origines=familles_origines, familles_chimiques=familles_chimiques,
        lots_appris=lots_appris, lots_reserves=lots_reserves)


def _uniques(anciens, nouveaux, convertir):
    """Écarter aussi les doublons dont l’autre membre serait exclu plus tard."""
    presents = set()
    for valeurs in anciens.values():
        _, fiche = _fiche(valeurs, convertir)
        if fiche:
            presents.add(fiche[1])
    candidats = {}
    for ident, valeurs in nouveaux.items():
        _, fiche = _fiche(valeurs, convertir)
        if fiche:
            candidats[ident] = fiche[1]
    effectifs = Counter(candidats.values())
    return {i for i, bits in candidats.items() if bits not in presents and effectifs[bits] == 1}


def _croiser(hist, catalogue, versions, mesures, uniques):
    from src.separation_transfert import examiner, lecteur_hub
    from src.structures_dp7 import conversion_rdkit

    convertir, extension = conversion_rdkit(), lecteur_hub()

    def plafond(lignes):
        return examiner(hist, catalogue, versions, convertir, extension, lignes)["controle_b"]

    initial = plafond(mesures)
    # Seul le décompte des triplets varie. Tous les témoins et liens sont conservés.
    filtre = plafond([r for r in mesures if r["perturbation_type"] != "trt_cp"
                      or r["broad_id"] in uniques])
    return {nom: dict(avant=initial["plafond_" + nom], apres=filtre["plafond_" + nom])
            for nom in ("triplets", "stricts")}


def audit(data):
    racine = data / "controle-prism"
    lignes = list(table(racine, "primary-screen-replicate-treatment-info.csv"))
    _, _, ids, plan = panel(lignes)[:4]
    if plan != PLAN or len(set(ids)) != 4139:
        raise ValueError("panel DP7 modifié")
    anciens = {i: set() for i in ids}
    for r in lignes:
        if r["screen_id"] == "HTS" and r["broad_id"] in anciens:
            anciens[r["broad_id"]].update(r["smiles"].split(", "))
    catalogue = list(csv.DictReader(io.StringIO(charger(racine / "24q2" / "46630981.csv"))))
    codes = [identifiant(r) for r in catalogue if r["screen"] == "REP.1M"]
    if len(codes) != 1278 or len(set(codes)) != len(codes) or not all(map(normal, codes)):
        raise ValueError("inventaire REP1M modifié")
    nouveaux = {i: set() for i in codes}
    versions = [list(lire_hub(racine, an)) for an in (2020, 2024)]
    for version in versions:
        for r in version:
            if r["broad_id"] in nouveaux:
                nouveaux[r["broad_id"]].add(r["smiles"])
    convertir = lecteur()
    resultat = bilan_catalogues(anciens, nouveaux, convertir)
    mesures = list(csv.DictReader(io.StringIO(charger(racine / "24q2" / "46631146.csv"))))
    verifier_mesures(mesures)
    hist = [r for r in lignes if r["screen_id"] == "HTS" and r["broad_id"] in anciens]
    resultat["plafonds_b"] = _croiser(hist, catalogue, versions, mesures,
                                       _uniques(anciens, nouveaux, convertir))
    return resultat


if __name__ == "__main__":
    try:
        resultat = audit(ROOT / "data")
    except (FileNotFoundError, ModuleNotFoundError, ValueError) as exc:
        resultat = missing(str(exc))
    print(json.dumps(resultat, ensure_ascii=False))
