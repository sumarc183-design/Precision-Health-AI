"""Recoupements de noms entre DP7 et REP1M. Aucune lecture des réponses."""

import csv
import hashlib
import re
import io
import json
from collections import defaultdict

from src.controle_dp7 import PLAN, panel, table
from src.faisabilite_prism_24q2 import ROOT, charger
from src.recouvrement_rep1m import identifiant, normal
from src.pretraitement_prism import separation
from src.reponse_lignees import missing
from src.transfert_composes import classer
from src.separation_prism import composantes


def classer_si_separe(profils, descripteurs, indicateurs, origines, candidats, *,
                      familles_origines, familles_chimiques, lots_appris, lots_reserves):
    """Exiger des identités déjà résolues et des lots distincts avant le calcul."""
    for appris, reserve, familles in ((profils, origines, familles_origines),
                                       (descripteurs, candidats, familles_chimiques)):
        if (not all(isinstance(d, dict) and d for d in (appris, reserve, familles))
                or familles.keys() != appris.keys() | reserve.keys()
                or not all(isinstance(v, str) and normal(v) and normal(v) != "inconnu"
                           for v in familles.values())
                or len({normal(v) for v in familles.values()}) != len(appris) + len(reserve)):
            return missing("familles absentes, partagées ou répétées")
    if (not separation(lots_appris, lots_reserves) or lots_appris.keys() != profils.keys()
            or lots_reserves.keys() != origines.keys()):
        return missing("lots partagés ou incomplets")
    return classer(profils, descripteurs, indicateurs, origines, candidats)


def noms_communs(historique, catalogue, hub=None, versions=None):
    """Les liens sont des alertes de recoupement, jamais une preuve d'identité."""
    noms = defaultdict(set)
    structures = defaultdict(set)
    for r in historique:
        cle = r["broad_id"]
        noms[cle].add(normal(r["name"]))
        if normal(r["smiles"]):
            structures[cle].add(r["smiles"].strip())
    anciens = set(noms)
    initiaux = set().union(*noms.values()) - {""}
    nouveaux = {}
    liens = set()
    for r in catalogue:
        cle = identifiant(r)
        if not normal(cle):
            return missing("identifiant absent")
        nom = normal(r["Drug.Name"])
        if r["screen"] == "REP.1M":
            if cle in nouveaux:
                return missing("identifiant répété")
            nouveaux[cle] = nom
        elif r["screen"] != "REP.PRIMARY":
            continue
        noms[cle].add(nom)
        # Une virgule interne à un nom chimique peut ne pas être un séparateur.
        noms[cle].update(normal(s) for s in r["Synonyms"].split(", "))
    if not anciens or not nouveaux or not all(normal(k) for k in anciens):
        return missing("inventaire incomplet")
    for cle, valeurs in noms.items():
        liens.update((cle, "nom:" + v) for v in valeurs if v)
    directs = {k for k, v in nouveaux.items() if v in initiaux}
    alertes = set()
    internes = set()
    for famille in composantes(set(noms), liens):
        bloc = famille & nouveaux.keys()
        if famille & anciens:
            alertes.update(bloc)
        if len(bloc) > 1:
            internes.update(bloc)
    bilan = dict(dp7=len(anciens), dp7_avec_smiles=len(structures),
                dp7_plusieurs_smiles=sum(len(s) > 1 for s in structures.values()),
                rep1m=len(nouveaux), noms_directs=len(directs),
                recoupements=len(alertes), supplementaires=len(alertes - directs),
                groupes_internes_entrees=len(internes),
                identite_chimique="données insuffisantes", passage_autorise=False)
    if hub is not None:
        bilan['hub'] = echantillons(anciens, set(nouveaux), hub, alertes)
    if versions is not None:
        bilan["jusqua_2024"] = recouper_versions(anciens, set(nouveaux), versions[:2], alertes)
        bilan["versions"] = recouper_versions(anciens, set(nouveaux), versions, alertes)
    return bilan


def echantillons(anciens, nouveaux, lignes, alertes):
    """Jointure exacte, sans tronquer les identifiants ou utiliser le nom."""
    cles = defaultdict(set)
    presents = set()
    for r in lignes:
        cle = r["broad_id"]
        presents.add(cle)
        valeur = r["InChIKey"]
        if re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", valeur):
            cles[cle].add(valeur)
    def uniques(ids):
        return {k: next(iter(cles[k])) for k in ids if len(cles[k]) == 1}

    a, b = uniques(anciens), uniques(nouveaux)
    exactes = set(a.values())
    blocs = {s[:14] for s in exactes}
    return dict(dp7_ids=len(anciens & presents), rep1m_ids=len(nouveaux & presents),
                dp7_cles=len(a), rep1m_cles=len(b),
                cles_communes=sum(s in exactes for s in b.values()),
                hors_alertes_noms=sum(s[:14] in blocs and k not in alertes for k, s in b.items()),
                connectivites_communes=sum(s[:14] in blocs for s in b.values()))


def cles_par_id(panel_ids, versions):
    """Réunir les clés candidates des lots reliés, sans résoudre les conflits."""
    cles = defaultdict(set)
    liens = set()
    sans_id = 0
    for version in versions:
        for ligne in version:
            ident = ligne["broad_id"]
            if not ident or not ident.strip():
                sans_id += 1
                continue
            for alias in ligne["deprecated_broad_id"].split("|"):
                if alias.strip():
                    liens.add((ident, alias.strip()))
            valeur = ligne["InChIKey"]
            if re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", valeur):
                cles[ident].add(valeur)

    # Les identifiants hors panel peuvent servir de pont entre versions.
    relies = {i for paire in liens for i in paire}
    par_id = {i: cles[i] for i in panel_ids - relies}
    for famille in composantes(relies, liens):
        valeurs = set().union(*(cles[i] for i in famille))
        for ident in famille & panel_ids:
            par_id[ident] = valeurs

    return par_id, sans_id


def recouper_versions(anciens, nouveaux, versions, alertes):
    """Conserver les conflits et tous les liens d'identifiants dépréciés."""
    par_id, sans_id = cles_par_id(anciens | nouveaux, versions)

    def bilan(ids):
        return dict(uniques=sum(len(par_id[i]) == 1 for i in ids),
                    conflits=sum(len(par_id[i]) > 1 for i in ids),
                    absentes=sum(not par_id[i] for i in ids))

    # Même une clé contestée doit signaler un risque de recouvrement.
    blocs = {s[:14] for i in anciens for s in par_id[i]}
    risques = {i for i in nouveaux if any(s[:14] in blocs for s in par_id[i])}
    return dict(sans_identifiant=sans_id, dp7=bilan(anciens), rep1m=bilan(nouveaux),
                connectivites_possibles=len(risques),
                hors_noms=len(risques - alertes), union_alertes=len(risques | alertes))


HUB = {
    2020: ("repurposing_samples_20200324.txt",
           "3324dfac93d19ceaeafbe7d9e466127709328777cb2f6c5a465740cd327088e9"),
    2024: ("repurposing_samples_20240610.txt",
           "f0bff0ce9a049e08b6728adb2beb65583f9bf225b4fc49960dc3193196ba5ebb"),
    2025: ("repo-sample-annotation-20250818.txt",
           "06eb19ad48f0e3301dbead3e184c14fd37b31c220151d5cd87fa487483db73fd"),
}

# Versions postérieures à 24Q2 : contrôle rétrospectif des identités seulement,
# jamais une entrée de prédicteur.
POSTERIEURES = (2025,)


def lire_hub(racine, version=2024, *, retrospectif=False):
    """Refuser une version postérieure avant toute lecture du fichier."""
    if version in POSTERIEURES and not retrospectif:
        raise ValueError(f"Version {version} postérieure à 24Q2 : réservée "
                         "au contrôle rétrospectif des identités.")
    fichier, attendu = HUB[version]
    brut = (racine / fichier).read_bytes()
    if hashlib.sha256(brut).hexdigest() != attendu:
        raise ValueError("Empreinte du catalogue Hub incorrecte.")
    return csv.DictReader((s for s in io.StringIO(brut.decode("utf-8-sig"))
                           if not s.startswith(("!", "#"))), delimiter="\t")


def audit(data):
    racine = data / "controle-prism"
    lignes = list(table(racine, "primary-screen-replicate-treatment-info.csv"))
    _, _, ids, plan = panel(lignes)[:4]
    if plan != PLAN or len(ids) != 4139:
        raise ValueError("Panel DP7 modifié.")
    ids = set(ids)
    historique = (r for r in lignes if r["screen_id"] == "HTS" and r["broad_id"] in ids)
    catalogue = csv.DictReader(io.StringIO(charger(racine / "24q2" / "46630981.csv")))
    return noms_communs(historique, catalogue, lire_hub(racine),
                        [list(lire_hub(racine, an, retrospectif=True))
                         for an in (2020, 2024, 2025)])


if __name__ == "__main__":
    try:
        resultat = audit(ROOT / "data")
    except FileNotFoundError:
        resultat = missing("métadonnées absentes")
    print(json.dumps(resultat, ensure_ascii=False))
