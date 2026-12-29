"""La propagation des bornes est-elle exacte sur le réseau réel de Human-GEM ?

Sur des branches fictives disjointes, `propager` retrouve exactement la limite du
solveur. Ce module pose la même question sur des sous-réseaux tirés du modèle
réel, où les métabolites sont partagés et les réactions couplées. Si l'écart
reste nul, la programmation linéaire n'ajoute rien de mesurable à ce signal, et
il faut l'écrire ainsi. Voir docs/plans/EXACTITUDE-PROPAGATION-GEM.md.

Le programme ne rend que des agrégats par sous-réseau. Les capacités réaction par
réaction ne sortent pas, pour qu'aucune réaction ne soit choisie sur son écart.

Recherche seulement : aucune sortie n'est une prescription, une dose ou un
diagnostic.
"""

import json
import random
import re
from collections import deque
from pathlib import Path

import numpy as np

from src.contraste_capacites import propager
from src.moteur3_reference_graphe import reactions_of_gene
from src.precontrole_metabolique import verified

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "audit-graphe"
POPULATION = 2859
TAILLE = 30
GRAINE = 42
PLAFOND_REACTIONS = 120
TOLERANCE = 1e-6
ABSENT = "données insuffisantes"


def reseau(lignes):
    """Lecture littérale de Human-GEM, coefficients et deux bornes conservés.

    `parse_model` jette les coefficients, qui ne servent pas à l'atteignabilité.
    Ici ils sont la matière même du calcul, et les bornes du modèle ne sont jamais
    remplacées par une valeur de confort : une réaction qui n'en déclare pas est
    refusée plutôt que devinée.
    """
    reactions = {}
    courant = None
    dans_metabolites = False

    def fermer(entree):
        if not entree:
            return
        stoechiometrie = {m: float(c) for m, c in entree["metabolites"].items()}
        if not stoechiometrie:
            return
        if "lower_bound" not in entree or "upper_bound" not in entree:
            raise ValueError(f"Bornes absentes pour {entree['id']}.")
        reactions[str(entree["id"])] = {
            "stoechiometrie": stoechiometrie,
            "basse": float(entree["lower_bound"]),
            "haute": float(entree["upper_bound"]),
            "regle": str(entree.get("gene_reaction_rule") or ""),
        }

    for ligne in lignes:
        nue = ligne.strip()
        if nue.startswith("- id: MAR"):
            fermer(courant)
            courant = {"id": nue[6:], "metabolites": {}}
            dans_metabolites = False
        elif courant is None:
            continue
        elif nue == "- metabolites: !!omap":
            dans_metabolites = True
        elif dans_metabolites and nue.startswith("- MAM"):
            nom, _, coefficient = nue[2:].partition(": ")
            courant["metabolites"][nom] = coefficient
        else:
            dans_metabolites = False
            for champ in ("lower_bound", "upper_bound", "gene_reaction_rule"):
                prefixe = f"- {champ}: "
                if nue.startswith(prefixe):
                    courant[champ] = nue[len(prefixe):]
    fermer(courant)
    if not reactions:
        raise ValueError("Le fichier lu ne contient aucune réaction.")
    return reactions


def ordre_ensembl(regles, *, population=POPULATION):
    """Les gènes portant au moins une réaction, dans l'ordre déjà retenu."""
    identifiants = sorted(set(re.findall(r"ENSG[0-9]+", " ".join(regles))))
    if len(identifiants) != population:
        raise ValueError("Population inattendue.")
    return identifiants


def index_metabolites(reactions):
    """Métabolite vers les réactions qui le portent."""
    index = {}
    for identifiant, reaction in reactions.items():
        for metabolite in reaction["stoechiometrie"]:
            index.setdefault(metabolite, set()).add(identifiant)
    return index


def sous_reseau(reactions, index, depart, *, plafond=PLAFOND_REACTIONS):
    """Expansion en largeur depuis les réactions du gène, plafonnée.

    L'ordre de visite est trié à chaque étape : le sous-réseau ne dépend pas de
    l'ordre d'un ensemble Python, qui varie d'une exécution à l'autre.
    """
    attente = deque(sorted(r for r in depart if r in reactions))
    vus = set(attente)
    retenues = []
    while attente and len(retenues) < plafond:
        identifiant = attente.popleft()
        retenues.append(identifiant)
        for metabolite in sorted(reactions[identifiant]["stoechiometrie"]):
            for voisin in sorted(index.get(metabolite, ())):
                if voisin not in vus:
                    vus.add(voisin)
                    attente.append(voisin)
    return retenues


def contraintes(reactions, retenues):
    """Matrice d'égalité et bornes du sous-réseau.

    Un métabolite présent dans une seule réaction conservée devient échangeable :
    la coupure retire des contraintes, elle n'en ajoute pas. Les deux méthodes en
    profitent également.
    """
    compte = {}
    for identifiant in retenues:
        for metabolite in reactions[identifiant]["stoechiometrie"]:
            compte[metabolite] = compte.get(metabolite, 0) + 1
    positions = {m: i for i, m in enumerate(sorted(m for m, n in compte.items() if n >= 2))}
    matrice = np.zeros((len(positions), len(retenues)))
    for colonne, identifiant in enumerate(retenues):
        for metabolite, coefficient in reactions[identifiant]["stoechiometrie"].items():
            if metabolite in positions:
                matrice[positions[metabolite], colonne] = coefficient
    bornes = {i: (reactions[i]["basse"], reactions[i]["haute"]) for i in retenues}
    return matrice, bornes


def capacites(matrice, bornes):
    """Capacité maximale exacte de chaque réaction, par programmation linéaire."""
    from scipy.optimize import linprog

    limites = list(bornes.values())
    egalites = np.zeros(matrice.shape[0])
    maxima = []
    for colonne in range(len(limites)):
        objectif = np.zeros(len(limites))
        objectif[colonne] = -1.0
        resultat = linprog(objectif, A_eq=matrice, b_eq=egalites, bounds=limites,
                           method="highs")
        if not resultat.success:
            return None
        maxima.append(float(-resultat.fun))
    return maxima


def ecart_relatif(exact, borne):
    """Échelle au dénominateur plutôt que la valeur exacte, qui peut être nulle."""
    return abs(borne - exact) / max(abs(exact), abs(borne), 1.0)


def divergences(exactes, propagees, *, tolerance=TOLERANCE):
    """Mesure principale : combien de réactions séparent les deux méthodes.

    `bornes_sous_l_exact` est un contrôle de correction, pas une mesure : la
    propagation relâche des contraintes, sa borne ne peut donc pas être inférieure
    au maximum exact. Un seul cas suffirait à invalider la comparaison entière,
    et il doit se voir plutôt que de se fondre dans la part de divergence.
    """
    relatifs = [ecart_relatif(e, p) for e, p in zip(exactes, propagees, strict=True)]
    return {
        "reactions_comparees": len(relatifs),
        "reactions_divergentes": sum(1 for r in relatifs if r > tolerance),
        "ecart_relatif_maximal": max(relatifs, default=0.0),
        "bornes_sous_l_exact": sum(
            1 for e, p in zip(exactes, propagees, strict=True) if p < e - tolerance),
    }


def signes_discordants(avant_exact, apres_exact, avant_borne, apres_borne,
                       *, tolerance=TOLERANCE):
    """Mesure secondaire : le signe que le classement consomme change-t-il ?

    Une réaction dont la capacité initiale est nulle n'a pas de perte relative :
    elle est écartée et comptée, jamais remplacée par zéro.
    """
    pertes = {}
    ecartees = 0
    for indice, (ae, pe, ab, pb) in enumerate(
            zip(avant_exact, apres_exact, avant_borne, apres_borne, strict=True)):
        if abs(ae) <= tolerance or abs(ab) <= tolerance:
            ecartees += 1
            continue
        pertes[indice] = ((ae - pe) / abs(ae), (ab - pb) / abs(ab))
    indices = sorted(pertes)
    couples = discordants = 0
    for rang, premier in enumerate(indices):
        for second in indices[rang + 1:]:
            couples += 1
            solveur = pertes[premier][0] - pertes[second][0]
            propagation = pertes[premier][1] - pertes[second][1]
            if np.sign(np.round(solveur, 9)) != np.sign(np.round(propagation, 9)):
                discordants += 1
    return {"couples_compares": couples, "couples_discordants": discordants,
            "reactions_sans_perte_definie": ecartees}


def examiner(reactions, index, gene):
    """Un sous-réseau, deux méthodes, avant et après coupure du gène.

    Un sous-réseau qui ne remplit pas les conditions du plan est rendu avec son
    motif, pour qu'il soit écarté et remplacé par le gène suivant du tirage. Les
    motifs sont comptés séparément : un débit nul interdit n'est pas la même chose
    qu'une propagation qui ne se stabilise pas.
    """
    depart = reactions_of_gene({i: r["regle"] for i, r in reactions.items()}, gene)
    retenues = sous_reseau(reactions, index, depart)
    if not retenues:
        return {"statut": ABSENT, "motif": "aucune réaction interne"}
    matrice, bornes = contraintes(reactions, retenues)
    if any(basse > 0.0 or haute < 0.0 for basse, haute in bornes.values()):
        return {"statut": ABSENT, "motif": "débit nul interdit"}
    coupees = {i: ((0.0, 0.0) if i in depart else b) for i, b in bornes.items()}
    try:
        avant_borne = list(propager(matrice, bornes).values())
        apres_borne = list(propager(matrice, coupees).values())
    except ValueError:
        return {"statut": ABSENT, "motif": "propagation non stabilisée"}
    avant_exact = capacites(matrice, bornes)
    apres_exact = capacites(matrice, coupees)
    if avant_exact is None or apres_exact is None:
        return {"statut": ABSENT, "motif": "programme linéaire non résolu"}
    return {
        "statut": "comparé",
        "gene": gene,
        "reactions_du_gene": len(depart),
        **divergences(avant_exact, avant_borne),
        **signes_discordants(avant_exact, apres_exact, avant_borne, apres_borne),
    }


def bilan(reactions, *, taille=TAILLE, graine=GRAINE, population=POPULATION):
    """Parcourt le tirage jusqu'à `taille` sous-réseaux retenus."""
    index = index_metabolites(reactions)
    candidats = ordre_ensembl([r["regle"] for r in reactions.values()],
                              population=population)
    tirage = random.Random(graine).sample(candidats, len(candidats))
    retenus, ecartes = [], {}
    for gene in tirage:
        if len(retenus) == taille:
            break
        rapport = examiner(reactions, index, gene)
        if rapport.get("statut") == ABSENT:
            motif = rapport["motif"]
            ecartes[motif] = ecartes.get(motif, 0) + 1
            continue
        retenus.append(rapport)
    divergents = [r for r in retenus if r["reactions_divergentes"]]
    return {
        "sous_reseaux": retenus,
        "sous_reseaux_retenus": len(retenus),
        "sous_reseaux_ecartes": sum(ecartes.values()),
        "ecartes_par_motif": dict(sorted(ecartes.items())),
        "sous_reseaux_divergents": len(divergents),
        "ecart_relatif_maximal": max(
            (r["ecart_relatif_maximal"] for r in retenus), default=0.0),
        "couples_discordants": sum(r["couples_discordants"] for r in retenus),
        "couples_compares": sum(r["couples_compares"] for r in retenus),
        "reactions_comparees": sum(r["reactions_comparees"] for r in retenus),
        "reactions_divergentes": sum(r["reactions_divergentes"] for r in retenus),
        "bornes_sous_l_exact": sum(r["bornes_sous_l_exact"] for r in retenus),
        "benefice_propre_du_solveur": (
            "aucun écart mesuré" if not divergents else "écart mesuré, à quantifier"),
        "cas_reserves_ouverts": 0,
    }


def exactitude(dossier=DOSSIER):
    try:
        modele = verified(dossier / "Human-GEM.yml")
    except FileNotFoundError:
        return {"statut": ABSENT, "motif": "modèle absent"}
    return bilan(reseau(modele.decode().splitlines()))


if __name__ == "__main__":
    print(json.dumps(exactitude(), ensure_ascii=False, indent=2, sort_keys=True))
