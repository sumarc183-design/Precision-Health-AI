"""Calculs de l'évaluation Q4 de CellGemma, selon docs/plans/PROTOCOLE-Q4.md.

Ce module ne contient que des fonctions pures : tirage de l'échantillon,
réponse observée, référence moyenne, requête au format de la fiche du modèle,
lecture de la sortie, corrélation et intervalle de confiance. Il ne lit aucune
donnée et ne charge aucun modèle, ce qui permet de le tester sur des données
synthétiques.

Recherche seulement : aucune sortie de ce module n'est une prescription, une
dose ou un diagnostic.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np

DEV_BATCHES = ("batch1", "batch2")
TEST_BATCHES = ("batch3", "batch4")
CONTROL_LABEL = "Nontargeting"
MIN_CELLS_PER_BATCH = 50
TEST_SAMPLE_SIZE = 40
TEST_SAMPLE_SEED = 42
DEV_SAMPLE_SIZE = 10
DEV_SAMPLE_SEED = 43
NORMALIZATION_TARGET = 10_000.0
EVALUATED_GENES = 1_000
PROMPT_GENES = 1_000
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 42
MIN_UNITS = 20

PREAMBLE = (
    "Examine how the single-cell sample, captured in 'Source:', responds "
    "transcriptionally to the perturbation under the stated experimental "
    "conditions. You are given the dataset-wide average prediction in 'Mean "
    "Global prediction:' and you need to predict the residual from that mean "
    "to the true final expression."
)


class InsufficientData(ValueError):
    """Les données ne permettent pas d'appliquer le protocole."""


def eligible_perturbations(
    cell_counts: Mapping[tuple[str, str], int],
    batches: Sequence[str],
    genes_with_sentence: set[str],
    min_cells: int = MIN_CELLS_PER_BATCH,
) -> list[str]:
    """Perturbations avec assez de cellules dans chaque lot et une phrase KG."""
    perturbations = {p for _, p in cell_counts} - {CONTROL_LABEL}
    return sorted(
        p
        for p in perturbations
        if p in genes_with_sentence
        and all(cell_counts.get((batch, p), 0) >= min_cells for batch in batches)
    )


def draw_sample(candidates: Sequence[str], size: int, seed: int) -> list[str]:
    """Tire `size` perturbations, dans l'ordre du tirage, après tri par nom."""
    ordered = sorted(candidates)
    if size > len(ordered):
        raise InsufficientData(f"{len(ordered)} candidates pour un échantillon de {size}.")
    rng = np.random.default_rng(seed)
    picked = rng.choice(len(ordered), size=size, replace=False)
    return [ordered[i] for i in picked]


def protocol_samples(eligible: Sequence[str]) -> tuple[list[str], list[str]]:
    """Échantillon de test (graine 42) puis de développement (graine 43)."""
    test = draw_sample(eligible, TEST_SAMPLE_SIZE, TEST_SAMPLE_SEED)
    remaining = [p for p in eligible if p not in set(test)]
    dev = draw_sample(remaining, DEV_SAMPLE_SIZE, DEV_SAMPLE_SEED)
    return test, dev


def normalized_log(counts: np.ndarray, totals: np.ndarray) -> np.ndarray:
    """log1p des comptes ramenés à 10 000 par cellule. Lignes = cellules."""
    totals = np.asarray(totals, dtype=np.float64).reshape(-1, 1)
    if np.any(totals <= 0):
        raise InsufficientData("Une cellule a un total de comptes nul.")
    return np.log1p(np.asarray(counts, dtype=np.float64) / totals * NORMALIZATION_TARGET)


def observed_response(group_mean: np.ndarray, control_mean: np.ndarray) -> np.ndarray:
    """Réponse observée : moyenne perturbée moins moyenne des témoins du même lot."""
    return np.asarray(group_mean, dtype=np.float64) - np.asarray(control_mean, dtype=np.float64)


def mean_reference(responses: Sequence[np.ndarray]) -> np.ndarray:
    """Référence : réponse moyenne des perturbations de développement."""
    if not responses:
        raise InsufficientData("Aucune réponse de développement pour la référence.")
    return np.mean(np.vstack(responses), axis=0)


def select_evaluated_genes(
    dev_control_mean: np.ndarray,
    gene_symbols: Sequence[str],
    model_genes: set[str],
    count: int = EVALUATED_GENES,
) -> list[int]:
    """Indices des gènes évalués : les plus exprimés chez les témoins de développement."""
    order = np.argsort(-np.asarray(dev_control_mean), kind="stable")
    chosen = [int(i) for i in order if gene_symbols[i].upper() in model_genes][:count]
    if len(chosen) < count:
        raise InsufficientData(f"{len(chosen)} gènes communs pour {count} demandés.")
    return chosen


def ranked_genes(values: np.ndarray, gene_symbols: Sequence[str], k: int = PROMPT_GENES) -> str:
    """Les k gènes à valeur positive, du plus élevé au plus faible, séparés par un espace."""
    values = np.asarray(values)
    order = np.argsort(-values, kind="stable")
    return " ".join([gene_symbols[i].upper() for i in order if values[i] > 0][:k])


def build_prompt(
    knowledge_sentence: str,
    control_expression: np.ndarray,
    reference_response: np.ndarray,
    gene_symbols: Sequence[str],
) -> str:
    """Requête au format de la fiche du modèle, sans modification du modèle de texte."""
    baseline = np.maximum(0.0, np.asarray(control_expression) + np.asarray(reference_response))
    return (
        f"{PREAMBLE}\n\nGene knockdown: {knowledge_sentence.strip()}\n\n"
        f"Source: {ranked_genes(control_expression, gene_symbols)}\n\n"
        f"Mean Global prediction: {ranked_genes(baseline, gene_symbols)}\n"
        "Target: "
    )


def chat_wrap(prompt: str) -> str:
    """Encadrement Gemma 4 utilisé par la fiche du modèle."""
    return f"<bos><|turn>user\n{prompt}<turn|>\n<|turn>model\n"


def parse_signed_genes(text: str, known_genes: set[str]) -> tuple[list[str], list[str]]:
    """Gènes `+GENE` et `-GENE` connus, dans l'ordre de la sortie, sans doublon."""
    up: list[str] = []
    down: list[str] = []
    seen: set[str] = set()
    for token in text.split():
        if len(token) < 2 or token[0] not in "+-":
            continue
        gene = token[1:].upper()
        if gene not in known_genes or gene in seen:
            continue
        seen.add(gene)
        (up if token[0] == "+" else down).append(gene)
    return up, down


def decoder_features(up: Sequence[str], down: Sequence[str]) -> list[tuple[str, list[float]]]:
    """Entrées du décodeur publié : sens, rang, effectifs et tâche « mean_global »."""
    task = [0.0] * 7 + [1.0]
    rows = []
    for is_up, genes in ((1.0, up), (0.0, down)):
        for rank, gene in enumerate(genes):
            rows.append((gene, [is_up, float(rank), float(len(up)), float(len(down))] + task))
    return rows


def signature_scores(up: Sequence[str], down: Sequence[str], gene_symbols: Sequence[str]) -> np.ndarray:
    """Score signé par gène, sans décodeur : de ±1 au premier rang vers 0 au dernier, 0 si absent."""
    index = {symbol.upper(): i for i, symbol in enumerate(gene_symbols)}
    scores = np.zeros(len(gene_symbols))
    for sign, genes in ((1.0, up), (-1.0, down)):
        for rank, gene in enumerate(genes):
            scores[index[gene]] = sign * (1.0 - rank / len(genes))
    return scores


def pearson(a: np.ndarray, b: np.ndarray) -> float:
    """Corrélation de Pearson ; NaN si l'une des séries est constante."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.shape != b.shape or a.size < 2:
        raise ValueError("Deux séries de même longueur, au moins deux valeurs.")
    a = a - a.mean()
    b = b - b.mean()
    denominator = np.sqrt((a * a).sum() * (b * b).sum())
    if denominator == 0:
        return float("nan")
    return float((a * b).sum() / denominator)


def perturbation_gap(
    observed_by_batch: Sequence[np.ndarray],
    model_by_batch: Sequence[np.ndarray],
    reference: np.ndarray,
) -> float:
    """Écart r(modèle) − r(référence), moyenné sur les lots de test d'une perturbation."""
    if not observed_by_batch or len(observed_by_batch) != len(model_by_batch):
        raise ValueError("Une prédiction par lot observé.")
    gaps = [
        pearson(model, observed) - pearson(reference, observed)
        for observed, model in zip(observed_by_batch, model_by_batch)
    ]
    return float(np.mean(gaps))


def bootstrap_interval(
    gaps: Sequence[float],
    resamples: int = BOOTSTRAP_RESAMPLES,
    seed: int = BOOTSTRAP_SEED,
    level: float = 0.95,
) -> tuple[float, float, float]:
    """Moyenne et intervalle percentile, rééchantillonné par perturbation."""
    values = np.asarray(gaps, dtype=np.float64)
    if values.size == 0 or np.isnan(values).any():
        raise InsufficientData("Écarts manquants ou non définis.")
    rng = np.random.default_rng(seed)
    means = values[rng.integers(0, values.size, size=(resamples, values.size))].mean(axis=1)
    tail = (1.0 - level) / 2.0
    low, high = np.quantile(means, [tail, 1.0 - tail])
    return float(values.mean()), float(low), float(high)


def decision(lower_bound: float, engines_1_2_pass: bool, units: int, min_units: int = MIN_UNITS) -> str:
    """Règle de SPRINT-10J appliquée telle quelle."""
    if not engines_1_2_pass:
        return "stop"
    if units < min_units:
        return "pivot (Q4 non mesurable)"
    return "go" if lower_bound > 0 else "pivot"


def group_means(
    sums: np.ndarray, cells: np.ndarray, batches: Sequence[str], perturbations: Sequence[str]
) -> dict[tuple[str, str], np.ndarray]:
    """Moyenne par groupe (lot, perturbation) à partir des sommes et des effectifs."""
    if np.any(np.asarray(cells) <= 0):
        raise InsufficientData("Un groupe n'a aucune cellule.")
    return {
        (batch, perturbation): sums[i] / cells[i]
        for i, (batch, perturbation) in enumerate(zip(batches, perturbations))
    }


def development_reference(
    means: Mapping[tuple[str, str], np.ndarray],
    dev_batches: Sequence[str],
    perturbations: Sequence[str],
) -> np.ndarray:
    """Réponse moyenne des perturbations données, sur les lots de développement."""
    responses = [
        observed_response(means[(batch, p)], means[(batch, CONTROL_LABEL)])
        for batch in dev_batches
        for p in perturbations
    ]
    return mean_reference(responses)


def development_control_mean(
    means: Mapping[tuple[str, str], np.ndarray],
    cells: Mapping[tuple[str, str], int],
    dev_batches: Sequence[str],
) -> np.ndarray:
    """Expression moyenne des témoins de développement, pondérée par le nombre de cellules."""
    weights = np.array([cells[(batch, CONTROL_LABEL)] for batch in dev_batches], dtype=np.float64)
    stacked = np.vstack([means[(batch, CONTROL_LABEL)] for batch in dev_batches])
    return (stacked * weights[:, None]).sum(axis=0) / weights.sum()
