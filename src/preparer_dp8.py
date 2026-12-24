"""Préparer les quatre prédictions à partir des réponses DP7 et des profils ARN.

Aucun appel automatique. La préparation ne lance jamais le passage réservé.
"""

import argparse
import json
import subprocess

import numpy as np

from src import controle_dp7 as controle
from src import validation_dp8 as validation
from src import validation_interne_dp7 as base
from src.lecteur_dp8 import metadonnees
from src.reponse_lignees import missing


FORME_DP7 = (284, 4139)
COUPLES_DP7 = 1054093
VARIABLES_ARN = 19193


def profils(flux, empreinte, apprentissage, reserve, largeur):
    """Lire les deux lots dans le même ordre de variables, sans ajustement sur DP8."""
    noms = list(apprentissage) + list(reserve)
    positions = {nom: i for i, nom in enumerate(noms)}
    if not apprentissage or not reserve or len(positions) != len(noms):
        raise ValueError("Origines répétées, partagées ou absentes.")
    matrice = np.full((len(noms), largeur), np.nan)
    for nom, valeurs in controle.lignes(flux, empreinte, set(noms)):
        if not valeurs or len(valeurs) != largeur:
            raise ValueError("Profil ARN incomplet.")
        matrice[positions[nom]] = list(valeurs.values())
    if not np.isfinite(matrice).all():
        raise ValueError("Profil ARN absent ou non fini.")
    return matrice[:len(apprentissage)], matrice[len(apprentissage):]


def entrees(data):
    if not base.autorise():
        raise ValueError("Plan d'apprentissage modifié.")
    axes, _, _ = metadonnees(data)
    ids, _ = controle.selection(data)
    # Le chargeur DP7 trie les identifiants avant de remplir sa matrice.
    x_hts, index, plan = base.charger(data)
    if list(plan[2]) != axes[1] or len(x_hts) != len(ids):
        raise ValueError("Axes d'apprentissage incohérents.")
    repetitions, _, _ = base.triplets(x_hts, index, plan)
    y = base.medianes(repetitions)
    if y.shape != FORME_DP7 or np.isfinite(y).sum() != COUPLES_DP7:
        raise ValueError("Couverture DP7 modifiée.")
    nom = controle.axes.ARN
    with (data / "matrices-prism" / nom).open("rb") as flux:
        x, z = profils(flux, controle.axes.EMPREINTES[nom], sorted(ids), axes[0], VARIABLES_ARN)
    return axes, x, z, y


def preparer():
    """Créer une seule fois les fichiers locaux et le manifeste à commiter séparément."""
    racine = controle.RACINE
    dossier = racine / "data" / "controle-depmap" / "validation-dp8"
    cible = racine / validation.MANIFESTE
    if dossier.exists() or cible.exists():
        return missing("préparation déjà engagée")
    try:
        revision = base.revision()
        document = validation.engagement(revision)
        axes, x, z, y = entrees(racine / "data")
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            pred = validation.prevoir(x, z, y)
        if base.revision() != revision or validation.engagement(revision) != document:
            return missing("code ou protocole modifié pendant la préparation")
        sceau = validation.sceller(dossier, axes, pred)
        validation.verifier(dossier, axes, sceau)
        document.update(predictions=sceau, revision_preparation=revision)
        contenu = json.dumps(document, sort_keys=True, indent=2, allow_nan=False) + "\n"
        validation._ecrire(cible, contenu.encode())
    except (ValueError, KeyError, OSError, FloatingPointError, subprocess.CalledProcessError) as exc:
        return missing(f"préparation interrompue ({type(exc).__name__})")
    return dict(statut="prédictions scellées", manifeste=validation.MANIFESTE,
                origines=len(axes[0]), sorties=len(axes[1]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sceller", action="store_true", required=True,
                        help="Produire les prédictions après accord de préparation.")
    parser.parse_args()
    print(json.dumps(preparer(), ensure_ascii=False))
