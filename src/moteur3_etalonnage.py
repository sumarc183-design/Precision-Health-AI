"""Étalonnage sur le développement du seuil de stratification du moteur 3.

Le diagnostic du 16 décembre 2026 a montré qu'une moyenne unique sur un banc
dominé par des perturbations typiques ne distingue pas « aucun signal » de « du
signal là où la référence simple échoue » : les deux rendent zéro. La mesure
reconstruite est donc stratifiée selon la performance de la référence simple, et
le seuil de cette stratification se fixe ici, sur le développement seulement.

Ce module ne contient que des fonctions pures. Il ne lit aucune donnée de test
et ne charge aucun modèle. Le point d'entrée en ligne de commande lit les
agrégats de développement et imprime l'étalonnage, sans rien écrire.

Recherche seulement : aucune sortie de ce module n'est une prescription, une
dose ou un diagnostic.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

from src import q4_cellgemma as q4

#: Quantile de la distribution de développement qui sépare les deux strates.
#: Un tiers : une perturbation est « atypique » si la référence y fait moins bien
#: que sur deux tiers des perturbations de développement.
STRATIFICATION_QUANTILE = 1.0 / 3.0

#: Effectif minimal d'une strate pour qu'une mesure stratifiée soit publiable.
MIN_STRATUM_SIZE = 10


def leave_one_out_reference(
    total: np.ndarray, count: int, held_out: Sequence[np.ndarray]
) -> np.ndarray:
    """Référence moyenne privée des réponses d'une perturbation.

    `total` est la somme des `count` réponses de toutes les perturbations de
    référence, `held_out` les réponses de celle qu'on retire. La moyenne étant
    une somme divisée par un effectif, la soustraire est exact, et évite de
    reconstruire la référence entière une fois par perturbation.

    Sur le test, les perturbations évaluées n'ont jamais contribué à la
    référence. Sur le développement, elles y contribuent toutes. Les retirer une
    à une place les deux côtés dans la même condition ; sans ce retrait, la
    référence prédit chaque perturbation un peu mieux qu'elle ne le ferait.
    """
    remaining = count - len(held_out)
    if remaining < 1:
        raise q4.InsufficientData("Une référence laisse-un-dehors demande deux perturbations.")
    return (total - np.sum(np.vstack(list(held_out)), axis=0)) / remaining


def reference_performance(
    responses: Mapping[tuple[str, str], np.ndarray],
    perturbations: Sequence[str],
    batches: Sequence[str],
    evaluated: Sequence[int],
) -> dict[str, float]:
    """Corrélation de la référence laisse-un-dehors, par perturbation.

    Une corrélation non définie sur un lot est écartée, et non comptée pour 0 :
    il s'agit ici de décrire la référence, non de noter un modèle.
    """
    if not perturbations:
        raise q4.InsufficientData("Aucune perturbation de référence.")
    stacked = np.vstack([responses[(batch, p)] for batch in batches for p in perturbations])
    total, count = stacked.sum(axis=0), stacked.shape[0]
    scores = {}
    for perturbation in perturbations:
        reference = leave_one_out_reference(
            total, count, [responses[(batch, perturbation)] for batch in batches]
        )
        values = [
            q4.pearson(reference[evaluated], responses[(batch, perturbation)][evaluated])
            for batch in batches
        ]
        values = [v for v in values if not np.isnan(v)]
        if values:
            scores[perturbation] = float(np.mean(values))
    if not scores:
        raise q4.InsufficientData("Aucune perturbation n'a de corrélation définie.")
    return scores


def stratification_threshold(
    scores: Mapping[str, float], quantile: float = STRATIFICATION_QUANTILE
) -> float:
    """Seuil séparant les deux strates, lu sur la distribution de développement."""
    if not 0.0 < quantile < 1.0:
        raise ValueError("Le quantile se situe strictement entre 0 et 1.")
    if not scores:
        raise q4.InsufficientData("Aucun score de développement pour fixer un seuil.")
    return float(np.quantile(np.array(sorted(scores.values())), quantile))


def split_strata(
    scores: Mapping[str, float], threshold: float
) -> tuple[list[str], list[str]]:
    """Partage en « référence faible » puis « référence forte », au seuil donné.

    Le seuil appartient à la strate forte, de sorte que les deux strates ne se
    recouvrent pas et qu'aucune perturbation n'échappe au partage.
    """
    weak = sorted(p for p, r in scores.items() if r < threshold)
    strong = sorted(p for p, r in scores.items() if r >= threshold)
    return weak, strong


def strata_are_measurable(
    weak: Sequence[str], strong: Sequence[str], minimum: int = MIN_STRATUM_SIZE
) -> bool:
    """Vrai si les deux strates atteignent l'effectif minimal.

    Faux rend la mesure stratifiée non mesurable sur ce banc. Le seuil ne se
    règle pas pour rendre ce test vrai : il est fixé sur le développement avant
    le premier test.
    """
    return len(weak) >= minimum and len(strong) >= minimum


def describe(scores: Mapping[str, float], quantile: float = STRATIFICATION_QUANTILE) -> dict:
    """Étalonnage complet : distribution, seuil et effectifs des deux strates."""
    values = np.array(sorted(scores.values()))
    threshold = stratification_threshold(scores, quantile)
    weak, strong = split_strata(scores, threshold)
    return {
        "perturbations": len(values),
        "quantile": quantile,
        "seuil": threshold,
        "moyenne": float(values.mean()),
        "mediane": float(np.median(values)),
        "ecart_type": float(values.std(ddof=1)) if len(values) > 1 else 0.0,
        "minimum": float(values[0]),
        "maximum": float(values[-1]),
        "centiles": {str(c): float(np.percentile(values, c)) for c in (5, 10, 25, 50, 75, 90)},
        "reference_faible": len(weak),
        "reference_forte": len(strong),
        "mesurable": strata_are_measurable(weak, strong),
    }


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--agregats", type=Path, required=True, help="dev.npz")
    parser.add_argument("--prepare", type=Path, required=True, help="prep.npz")
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--phrases", type=Path, required=True, help="kg_sentences.json")
    arguments = parser.parse_args(argv)

    from src import q4_run

    saved = np.load(arguments.agregats, allow_pickle=True)
    if set(saved["batches"].tolist()) - set(q4.DEV_BATCHES):
        raise SystemExit("Les agrégats contiennent un lot de test : arrêt.")
    sentences = json.loads(arguments.phrases.read_text(encoding="utf-8"))
    counts = q4_run.cell_counts(arguments.annotations)
    eligible = q4.eligible_perturbations(counts, q4.DEV_BATCHES + q4.TEST_BATCHES, set(sentences))
    test_sample, _ = q4.protocol_samples(eligible)
    perturbations = [p for p in eligible if p not in set(test_sample)]

    means = q4.group_means(
        saved["sums"], saved["cells"], saved["batches"].tolist(), saved["perturbations"].tolist()
    )
    responses = {
        (batch, p): q4.observed_response(means[(batch, p)], means[(batch, q4.CONTROL_LABEL)])
        for p in perturbations
        for batch in q4.DEV_BATCHES
    }
    evaluated = np.load(arguments.prepare)["evaluated"]
    scores = reference_performance(responses, perturbations, q4.DEV_BATCHES, evaluated)
    print(json.dumps(describe(scores), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
