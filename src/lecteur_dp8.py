"""Raccordement PRISM. En ligne de commande, seules les métadonnées sont lues."""

import hashlib
import json

from src import controle_dp7 as controle
from src import validation_dp8 as validation
from src.absences_dp7 import lire
from src.controles_hts import VEHICULE, POSITIF
from src.reponse_lignees import missing
from src.sensibilite_dp7 import triplets


def separation(apprentissage, reserve):
    bilan = {}
    for cle in ("modele", "origine", "profil", "condition", "pool"):
        ensembles = []
        for lignes in (apprentissage, reserve):
            if cle == "origine":
                valeurs = []
                for ligne in lignes:
                    famille = ligne[cle]
                    if not isinstance(famille, list) or ligne["modele"] not in famille:
                        raise ValueError("Origine ambiguë.")
                    valeurs.extend(famille)
            else:
                valeurs = [ligne[cle] for ligne in lignes]
            if not valeurs or any(not isinstance(v, str) or not v.strip() or v == "NA"
                                  for v in valeurs):
                raise ValueError("Identifiant absent.")
            uniques = set(valeurs)
            if cle != "pool" and len(uniques) != len(valeurs):
                raise ValueError("Doublon dans un lot.")
            ensembles.append(uniques)
        if ensembles[0] & ensembles[1]:
            raise ValueError(f"Chevauchement entre lots ({cle}).")
        bilan[cle] = [len(e) for e in ensembles]
    return bilan


def metadonnees(data):
    # Reconstruit les composantes, y compris les liens indirects hors panel.
    ids, plan = controle.selection(data)
    lots = {}
    for lot, attendu in controle.listes.LISTES.items():
        brut = (data / "controle-depmap" / f"liste-{lot}.json").read_bytes()
        if hashlib.sha256(brut).hexdigest() != attendu:
            raise ValueError("Liste modifiée.")
        document = json.loads(brut)
        if document["lot"] != lot:
            raise ValueError("Lot incorrect.")
        lots[lot] = document["lignes"]
    bilan = separation(lots["DP7"], lots["DP8"])
    if (ids != {r["modele"] for r in lots["DP7"]} or bilan["modele"] != [284, 265]
            or bilan["pool"] != [12, 11]):
        raise ValueError("Périmètre modifié.")
    plaques = plan[0][0]
    if len(plaques) != 39 or any(len(p[role]) != 32 for p in plaques.values()
                                 for role in (VEHICULE, POSITIF)):
        raise ValueError("Témoins HTS incomplets.")
    groupes = {r["modele"]: r["pool"] for r in lots["DP8"]}
    noms = sorted(groupes)
    axes = (noms, list(plan[2]), [groupes[n] for n in noms])
    return axes, plan, bilan


def _reponses(flux, empreinte, axes, plan):
    noms, sorties, groupes = axes
    if noms != sorted(set(noms)) or sorties != list(plan[2]) or len(noms) != len(groupes):
        raise ValueError("Ordre des axes incohérent.")
    colonnes = sorted(c for roles in plan[0][0].values() for cols in roles.values() for c in cols)
    x = lire(flux, empreinte, set(noms), colonnes)
    index = {c: i for i, c in enumerate(colonnes)}
    y, _, _ = triplets(x, index, plan)
    return axes, y


def valider_reserve():
    """À appeler seulement après accord de passage et engagement Git complet."""
    data = controle.RACINE / "data"
    try:
        axes, plan, _ = metadonnees(data)
    except (ValueError, KeyError, OSError):
        return missing("séparation ou panel non vérifiés")

    def apres_verrou():
        mfi = controle.axes.MFI
        with (data / "matrices-prism" / mfi).open("rb") as flux:
            return _reponses(flux, controle.axes.EMPREINTES[mfi], axes, plan)

    return validation.passage_reserve(axes, apres_verrou)


if __name__ == "__main__":
    try:
        axes, plan, bilan = metadonnees(controle.RACINE / "data")
        rapport = dict(effectifs_dp7_dp8=bilan, sorties=len(axes[1]), plaques=len(plan[0][0]))
    except (ValueError, KeyError, OSError):
        rapport = missing("métadonnées non vérifiées")
    print(json.dumps(rapport, ensure_ascii=False))
