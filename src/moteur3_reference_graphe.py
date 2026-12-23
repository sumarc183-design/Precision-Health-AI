"""Référence simple du moteur 3 : l'atteignabilité, sans programmation linéaire.

Applique la section 6 de docs/plans/PROTOCOLE-MOTEUR-1-VERS-3.md. La question
posée au modèle métabolique — « que devient le réseau si cette réaction est
coupée ? » — admet une réponse bien plus simple qu'un calcul de flux : parcourir
le graphe et voir quels métabolites cessent d'être atteignables.

C'est la référence que la brique mécanistique doit battre. Si le calcul de flux
ne dit rien de plus que ce parcours, la brique n'apporte rien, et il faudra
l'écrire ainsi.

Le parcours est l'expansion de réseau, dans sa forme la plus stricte : une
réaction ne peut avancer que si **tous** ses substrats sont déjà atteignables.
C'est volontairement sévère. La variante permissive, qui n'exige qu'un substrat,
rend presque tout atteignable et ne distingue plus rien ; une référence qui ne
distingue rien n'est pas une référence.

Deux choix auraient pu être des paramètres libres, et ne le sont pas :

- **L'ensemble de départ** n'est pas choisi : ce sont les métabolites que le
  modèle lui-même déclare échangeables avec l'extérieur. Le choisir à la main
  reviendrait à décider du résultat.
- **Le sens des réactions réversibles** n'est pas choisi non plus : une réaction
  réversible avance dans les deux sens, chacun soumis à la même exigence sur ses
  substrats.

Ce module ne contient que des fonctions pures. Il ne lit aucun fichier et
n'interroge aucune interface.

Recherche seulement : aucune sortie de ce module n'est une prescription, une dose
ou un diagnostic.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Mapping, Sequence

from src.classement_moteurs_1_2 import SEED, InsufficientData

#: Nombre de cas du jeu de comparaison, fixé avant tout calcul de flux.
COMPARISON_CASES = 20


class Reaction:
    """Une réaction du réseau, réduite à ce que l'atteignabilité demande.

    Les coefficients stœchiométriques ne servent pas ici : l'atteignabilité ne
    sait pas compter, elle ne sait que dire si un métabolite est accessible. Cette
    pauvreté est le propre de la référence, pas un oubli.
    """

    __slots__ = ("identifier", "substrates", "products", "reversible")

    def __init__(
        self,
        identifier: str,
        substrates: Iterable[str],
        products: Iterable[str],
        reversible: bool = False,
    ) -> None:
        self.identifier = identifier
        self.substrates = frozenset(substrates)
        self.products = frozenset(products)
        self.reversible = bool(reversible)

    def directions(self) -> tuple[tuple[frozenset[str], frozenset[str]], ...]:
        """Les sens dans lesquels la réaction peut avancer."""
        forward = (self.substrates, self.products)
        if not self.reversible:
            return (forward,)
        return (forward, (self.products, self.substrates))

    def __repr__(self) -> str:  # pragma: no cover
        return f"Reaction({self.identifier!r})"


def reachable_metabolites(
    reactions: Sequence[Reaction], seeds: Iterable[str], blocked: Iterable[str] = ()
) -> frozenset[str]:
    """Métabolites atteignables depuis l'ensemble de départ, réactions coupées mises à part.

    Le premier passage résout les directions déjà accessibles. Pour les autres,
    chaque substrat manquant débloque une seule fois les directions qui l’attendent.
    """
    cut = {str(identifier) for identifier in blocked}
    reached = set(seeds)
    pending = []
    initial_size = len(reached)
    for reaction in reactions:
        if reaction.identifier in cut:
            continue
        for needed, produced in reaction.directions():
            if needed <= reached:
                reached.update(produced)
            elif not produced <= reached:
                pending.append((needed, produced))

    if not pending or len(reached) == initial_size:
        return frozenset(reached)

    # Construire l’index avant de propager pour compter chaque arrivée une fois.
    waiting: dict[str, list[int]] = {}
    remaining = []
    ready = []
    for i, (needed, _) in enumerate(pending):
        missing = needed - reached
        remaining.append(len(missing))
        if not missing:
            ready.append(i)
        for key in missing:
            waiting.setdefault(key, []).append(i)
    while ready:
        _, produced = pending[ready.pop()]
        for key in produced - reached:
            reached.add(key)
            for i in waiting.pop(key, ()):
                remaining[i] -= 1
                if remaining[i] == 0:
                    ready.append(i)
    return frozenset(reached)


def lost_metabolites(
    reactions: Sequence[Reaction], seeds: Iterable[str], blocked: Iterable[str]
) -> frozenset[str]:
    """Métabolites que la coupure rend inatteignables, et eux seuls.

    C'est la prédiction de la référence : la différence entre le réseau intact et
    le réseau coupé. Un métabolite qui n'était déjà pas atteignable n'est pas
    compté comme une perte — le compter gonflerait la référence et rendrait la
    comparaison trop facile à gagner.
    """
    blocked = tuple(blocked)
    if not blocked:
        raise InsufficientData("Une perte demande au moins une réaction coupée.")
    seeds = frozenset(seeds)
    intact = reachable_metabolites(reactions, seeds)
    after = reachable_metabolites(reactions, seeds, blocked=blocked)
    return intact - after


def reactions_of_gene(
    rules: Mapping[str, str], gene: str
) -> frozenset[str]:
    """Réactions dont la règle gène–réaction nomme ce gène.

    L'appariement porte sur les identifiants entiers, pas sur une sous-chaîne :
    `ENSG00000171759` ne doit pas être trouvé dans un identifiant plus long. La
    règle est découpée sur ses séparateurs plutôt que lue comme du texte.
    """
    target = gene.strip()
    if not target:
        raise InsufficientData("Aucun gène n'a été donné.")
    found = set()
    for identifier, rule in rules.items():
        tokens = (
            str(rule)
            .replace("(", " ")
            .replace(")", " ")
            .replace(" and ", " ")
            .replace(" or ", " ")
            .split()
        )
        if target in tokens:
            found.add(identifier)
    return frozenset(found)


def reference_prediction(
    reactions: Sequence[Reaction],
    rules: Mapping[str, str],
    seeds: Iterable[str],
    gene: str,
) -> dict[str, object]:
    """Prédiction complète de la référence pour une perte de fonction.

    Rend aussi le nombre de réactions coupées : une perte de fonction qui ne
    touche aucune réaction n'est pas une prédiction nulle, c'est une abstention,
    et la distinction doit rester visible dans le résultat.
    """
    cut = reactions_of_gene(rules, gene)
    if not cut:
        raise InsufficientData(
            f"Aucune réaction du modèle n'est associée au gène {gene}."
        )
    return {
        "gene": gene,
        "reactions_coupees": tuple(sorted(cut)),
        "metabolites_perdus": tuple(sorted(lost_metabolites(reactions, seeds, cut))),
    }


def draw_comparison_set(
    candidates: Sequence[Mapping[str, object]],
    cases: int = COMPARISON_CASES,
    seed: int = SEED,
) -> list[str]:
    """Jeu de comparaison : les cas où la référence parle, tirés au sort.

    Deux filtres précèdent le tirage, et aucun des deux ne regarde un résultat de
    flux, qui n'existe pas encore.

    - **Une seule réaction par gène**, comme à la section 3 du protocole : sur
      plusieurs réactions, la contrainte n'est plus attribuable à une enzyme.
    - **La référence doit perdre au moins un métabolite.** Un cas où elle se tait
      ne permet aucune comparaison ; la retenir quand même reviendrait à comparer
      à un plancher qui ne joue pas.

    Ce filtre **relève** la barre, il ne l'abaisse pas : il garde précisément les
    cas que la référence attrape déjà. Un gain du calcul de flux y est donc plus
    difficile à obtenir, pas plus facile.

    Le tirage est volontairement aveugle à la nature du gène. Choisir à la main
    les enzymes « qui ont l'air métabolique » serait un choix sur le jeu, et le
    prix de cette cécité est assumé : certains cas tirés seront biologiquement
    déroutants.
    """
    retained = sorted(
        str(candidate["symbole"])
        for candidate in candidates
        if int(candidate.get("reactions", 0)) == 1
        and int(candidate.get("perdus", 0)) >= 1
    )
    if len(retained) < cases:
        raise InsufficientData(
            f"Le jeu de comparaison demande {cases} cas, {len(retained)} sont éligibles."
        )
    return sorted(random.Random(seed).sample(retained, cases))


def parse_model(lines: Iterable[str]) -> tuple[list[Reaction], dict[str, str], frozenset[str]]:
    """Réseau, règles gène–réaction et ensemble de départ, lus depuis Human-GEM.

    L'ensemble de départ n'est pas choisi : ce sont les métabolites des réactions
    d'échange, c'est-à-dire celles qui ne portent qu'un seul métabolite. C'est la
    façon dont le modèle déclare ce qui entre et sort, et la lire évite d'avoir à
    composer un milieu à la main.

    La lecture est délibérément littérale et ne dépend d'aucune bibliothèque :
    elle ne sert qu'à construire la référence, pas à simuler. Une réaction dont le
    modèle ne donne pas les bornes est traitée comme irréversible, hypothèse la
    plus prudente puisqu'elle restreint l'atteignabilité au lieu de l'élargir.
    """
    reactions: list[Reaction] = []
    rules: dict[str, str] = {}
    boundary: set[str] = set()
    current: dict[str, object] | None = None
    in_metabolites = False

    def close(entry: dict[str, object] | None) -> None:
        if not entry:
            return
        stoichiometry = entry.get("metabolites") or {}
        if not isinstance(stoichiometry, dict):
            return
        identifier = str(entry["id"])
        if len(stoichiometry) == 1:
            boundary.update(stoichiometry)
            return
        lower = entry.get("lower_bound")
        reversible = lower is not None and float(lower) < 0.0
        substrates = [name for name, coef in stoichiometry.items() if float(coef) < 0.0]
        products = [name for name, coef in stoichiometry.items() if float(coef) > 0.0]
        reactions.append(Reaction(identifier, substrates, products, reversible))
        rules[identifier] = str(entry.get("gene_reaction_rule") or "")

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- id: MAR"):
            close(current)
            current = {"id": stripped[6:], "metabolites": {}}
            in_metabolites = False
        elif current is None:
            continue
        elif stripped == "- metabolites: !!omap":
            in_metabolites = True
        elif in_metabolites and stripped.startswith("- MAM"):
            name, _, coefficient = stripped[2:].partition(": ")
            current["metabolites"][name] = coefficient  # type: ignore[index]
        else:
            in_metabolites = False
            if stripped.startswith("- lower_bound: "):
                current["lower_bound"] = stripped[len("- lower_bound: ") :]
            elif stripped.startswith("- gene_reaction_rule: "):
                current["gene_reaction_rule"] = stripped[len("- gene_reaction_rule: ") :]
    close(current)
    if not reactions:
        raise InsufficientData("Le fichier lu ne contient aucune réaction.")
    return reactions, rules, frozenset(boundary)


def main(argv: Sequence[str] | None = None) -> int:
    """Affiche la prédiction de la référence pour un ou plusieurs gènes.

    N'écrit aucun fichier. Le modèle reste hors du dépôt.
    """
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modele", required=True, type=Path)
    parser.add_argument("--gene", required=True, action="append")
    args = parser.parse_args(argv)

    reactions, rules, seeds = parse_model(
        args.modele.read_text(encoding="utf-8").splitlines()
    )
    report: dict[str, object] = {
        "reactions_lues": len(reactions),
        "metabolites_de_depart": len(seeds),
        "atteignables_reseau_intact": len(reachable_metabolites(reactions, seeds)),
        "genes": {},
    }
    for gene in args.gene:
        try:
            prediction = reference_prediction(reactions, rules, seeds, gene)
        except InsufficientData as refus:
            report["genes"][gene] = {"abstention": str(refus)}  # type: ignore[index]
            continue
        report["genes"][gene] = {  # type: ignore[index]
            "reactions_coupees": prediction["reactions_coupees"],
            "metabolites_perdus": len(prediction["metabolites_perdus"]),
            "exemples_perdus": prediction["metabolites_perdus"][:5],
        }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
