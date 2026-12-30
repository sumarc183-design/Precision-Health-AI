"""D'où vient l'axe observé par le moteur 3, et pourquoi pas de la réponse.

Le choix de l'axe était jusqu'ici fait à la main, cas par cas. Ce module le
dérive du réseau et du gène seuls, par une règle unique écrite dans le code, et
refuse de rendre un axe issu d'un témoin négatif. Voir
docs/plans/PROVENANCE-AXES-MECANISTIQUES.md.

La source des profils candidats, elle, n'existe pas : `profils_candidats` rend
`données insuffisantes` et nomme les conditions non remplies. C'est un résultat
négatif tenu par le code, pas un chantier en attente.

Recherche seulement : aucune sortie n'est une prescription, une dose ou un
diagnostic.
"""

import json
import random
from pathlib import Path

from src.exactitude_propagation_gem import (
    capacites,
    contraintes,
    index_metabolites,
    reseau,
    sous_reseau,
)
from src.moteur3_reference_graphe import reactions_of_gene
from src.precontrole_metabolique import DIGESTS, verified

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "audit-graphe"
GRAINE = 42
TOLERANCE = 1e-6
ABSENT = "données insuffisantes"
TEMOIN = "témoin négatif"
REGLE = "perte relative maximale, égalités départagées par identifiant"

#: Sources de profils candidats déclarées, avec leur empreinte. Vide à dessein :
#: aucune source indépendante des réponses n'est disponible à ce jour.
SOURCES_DECLAREES: dict[str, str] = {}

#: Les trois conditions que le contrôle du classement exige d'une telle source.
CONDITIONS = (
    "source indépendante des réponses attendues",
    "source identique pour tous les cas",
    "source fixée avant de connaître les réponses",
)


def pertes_relatives(reactions, index, gene):
    """Perte de capacité de chaque réaction quand les réactions du gène sont coupées.

    Ne reçoit ni candidate, ni maladie, ni réponse attendue : la signature elle-même
    interdit de consulter la réponse. Une réaction sans capacité initiale n'a pas de
    perte relative et n'est pas inscrite, jamais remplacée par zéro.

    Les réactions du gène sont exclues des pertes : coupées, elles perdent tout par
    construction, et un axe qui tombe toujours sur la réaction coupée n'observe
    rien. Le signal exige déjà une réaction distincte des réactions contraintes.
    """
    regles = {i: r["regle"] for i, r in reactions.items()}
    depart = reactions_of_gene(regles, gene)
    retenues = sous_reseau(reactions, index, depart)
    if not retenues:
        return None
    matrice, bornes = contraintes(reactions, retenues)
    coupees = {i: ((0.0, 0.0) if i in depart else b) for i, b in bornes.items()}
    avant = capacites(matrice, bornes)
    apres = capacites(matrice, coupees)
    if avant is None or apres is None:
        return None
    pertes = {}
    for identifiant, initiale, finale in zip(retenues, avant, apres, strict=True):
        if identifiant not in depart and abs(initiale) > TOLERANCE:
            pertes[identifiant] = (initiale - finale) / abs(initiale)
    return {"pertes": pertes, "retenues": retenues,
            "hors_du_gene": [i for i in retenues if i not in depart]}


def _provenance(gene, mesure, maximum, egalites):
    """Trace issue du réseau seul. Tout champ ajouté ici doit l'être aussi."""
    return {
        "regle": REGLE,
        "gene": gene,
        "reactions_du_sous_reseau": len(mesure["retenues"]),
        "reactions_avec_capacite": len(mesure["pertes"]),
        "perte_relative": maximum,
        "egalites_a_la_tolerance": egalites,
        "modele": DIGESTS["Human-GEM.yml"],
    }


def axe_du_gene(reactions, index, gene):
    """L'axe désigné par la règle, avec sa provenance."""
    return _designer(gene, pertes_relatives(reactions, index, gene))


def _designer(gene, mesure):
    if mesure is None:
        return {"statut": ABSENT, "motif": "sous-réseau non calculable"}
    pertes = mesure["pertes"]
    if not pertes:
        motif = ("aucune réaction hors du gène" if not mesure["hors_du_gene"]
                 else "aucune capacité initiale")
        return {"statut": ABSENT, "motif": motif}
    maximum = max(pertes.values())
    if maximum <= TOLERANCE:
        return {"statut": ABSENT, "motif": "aucune perte mesurable"}
    candidates = sorted(i for i, p in pertes.items() if maximum - p <= TOLERANCE)
    return {
        "statut": "axe désigné",
        "axe": candidates[0],
        "provenance": _provenance(gene, mesure, maximum, len(candidates)),
    }


def axe_permute(reactions, index, gene, gene_source):
    """Témoin négatif : l'axe d'un autre gène, appliqué à celui-ci."""
    return _permuter(gene, gene_source, axe_du_gene(reactions, index, gene_source),
                     pertes_relatives(reactions, index, gene))


def _permuter(gene, gene_source, emprunte, mesure):
    if gene == gene_source:
        return {"statut": ABSENT, "motif": "permutation impossible"}
    if emprunte.get("statut") != "axe désigné":
        return {"statut": ABSENT, "motif": "axe source non désigné"}
    if mesure is None or emprunte["axe"] not in mesure["retenues"]:
        return {"statut": ABSENT, "motif": "axe emprunté hors du sous-réseau"}
    provenance = dict(emprunte["provenance"])
    provenance.update({"statut_temoin": TEMOIN, "gene_source": gene_source,
                       "gene": gene})
    return {"statut": "axe désigné", "axe": emprunte["axe"],
            "provenance": provenance}


def axe_aleatoire(reactions, index, gene, *, graine=GRAINE):
    """Témoin négatif : une réaction du sous-réseau tirée au sort."""
    return _tirer(gene, pertes_relatives(reactions, index, gene), graine)


def _tirer(gene, mesure, graine):
    if mesure is None or not mesure["retenues"]:
        return {"statut": ABSENT, "motif": "sous-réseau non calculable"}
    tire = random.Random(graine).choice(sorted(mesure["retenues"]))
    provenance = _provenance(gene, mesure, mesure["pertes"].get(tire), 0)
    provenance.update({"statut_temoin": TEMOIN, "regle": "tirage au sort"})
    return {"statut": "axe désigné", "axe": tire, "provenance": provenance}


def refuser_temoin(axe):
    """Garde-fou : un axe de témoin négatif ne peut pas servir à une mesure.

    Appelé par tout code qui consomme un axe pour produire un chiffre publié.
    Lève plutôt que de rendre une valeur de repli : un témoin qui passerait pour
    un axe réel fausserait la mesure sans laisser de trace.
    """
    provenance = axe.get("provenance") or {}
    if provenance.get("statut_temoin") == TEMOIN:
        raise ValueError("Axe de témoin négatif refusé pour une mesure.")
    if provenance.get("regle") != REGLE:
        raise ValueError("Axe produit par une autre règle que celle du plan.")
    return axe["axe"]


def profils_candidats(source=None):
    """La source indépendante de profils candidats, si elle existait.

    Elle n'existe pas. Donner une maladie candidate une signature métabolique au
    moyen d'une base d'associations gène–maladie ferait rentrer ce qu'Open Targets
    agrège déjà : la mesure tournerait en rond. Le refus est donc définitif tant
    qu'aucune source n'est déclarée, et non un appel à en bricoler une.
    """
    if source is None or source not in SOURCES_DECLAREES:
        return {"statut": ABSENT,
                "motif": "aucune source indépendante de profils candidats",
                "conditions_non_remplies": list(CONDITIONS),
                "sources_declarees": sorted(SOURCES_DECLAREES)}
    return {"statut": "source déclarée", "source": source,
            "empreinte": SOURCES_DECLAREES[source]}


def bilan(reactions, genes, *, graine=GRAINE):
    """Part des gènes pour lesquels la règle désigne un axe unique."""
    if not genes or len(set(genes)) != len(genes):
        return {"statut": ABSENT, "motif": "liste vide ou gène dupliqué"}
    index = index_metabolites(reactions)
    mesures = {g: pertes_relatives(reactions, index, g) for g in genes}
    axes = {g: _designer(g, mesures[g]) for g in genes}
    designes, uniques, motifs = [], 0, {}
    for gene in genes:
        axe = axes[gene]
        if axe["statut"] != "axe désigné":
            motifs[axe["motif"]] = motifs.get(axe["motif"], 0) + 1
            continue
        designes.append({"gene": gene, "axe": axe["axe"],
                         **{c: axe["provenance"][c] for c in
                            ("perte_relative", "egalites_a_la_tolerance",
                             "reactions_avec_capacite")}})
        uniques += axe["provenance"]["egalites_a_la_tolerance"] == 1
    temoins = {"permutation": 0, "hasard": 0}
    accords = dict.fromkeys(temoins, 0)
    comparables = dict.fromkeys(temoins, 0)
    for position, gene in enumerate(genes):
        voisin = genes[(position + 1) % len(genes)]
        controles = {"permutation": _permuter(gene, voisin, axes[voisin], mesures[gene]),
                     "hasard": _tirer(gene, mesures[gene], graine)}
        for nom, controle in controles.items():
            if controle["statut"] != "axe désigné":
                continue
            temoins[nom] += 1
            if axes[gene]["statut"] == "axe désigné":
                comparables[nom] += 1
                accords[nom] += controle["axe"] == axes[gene]["axe"]
    return {
        "genes_examines": len(genes),
        "axes_designes": len(designes),
        "axes_uniques": uniques,
        "axes_par_gene": designes,
        "motifs_d_abstention": dict(sorted(motifs.items())),
        "temoins_par_permutation_applicables": temoins["permutation"],
        "temoins_aleatoires_tires": temoins["hasard"],
        "temoins_comparables": comparables,
        "temoins_meme_axe": accords,
        "profils_candidats": profils_candidats(),
        "graine": graine,
        "cas_reserves_ouverts": 0,
    }


def provenance(dossier=DOSSIER, genes=None):
    try:
        modele = verified(dossier / "Human-GEM.yml")
    except FileNotFoundError:
        return {"statut": ABSENT, "motif": "modèle absent"}
    reactions = reseau(modele.decode().splitlines())
    if genes is None:
        from src.exactitude_propagation_gem import TAILLE, ordre_ensembl
        candidats = ordre_ensembl([r["regle"] for r in reactions.values()])
        genes = random.Random(GRAINE).sample(candidats, len(candidats))[:TAILLE]
    return bilan(reactions, list(genes))


if __name__ == "__main__":
    print(json.dumps(provenance(), ensure_ascii=False, indent=2, sort_keys=True))
