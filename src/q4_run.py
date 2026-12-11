"""Pilote l'évaluation Q4 de CellGemma, selon docs/plans/PROTOCOLE-Q4.md.

Étapes :

- `preparer` : à partir des agrégats des lots de développement, fixe les
  échantillons, la liste des gènes évalués et la référence moyenne ;
- `essai` : essai à blanc sur CPU, sur les perturbations de développement du
  lot 1, une requête chacune, décodée par chacun des décodeurs publiés ;
- `requetes` : écrit les requêtes à générer ailleurs (Kaggle), sans aucune
  réponse observée : le contrôle sur deux requêtes de développement, ou les
  80 requêtes du passage unique (option `--passage-unique` obligatoire) ;
- `score` : lit les sorties générées, calcule les écarts par perturbation,
  l'intervalle bootstrap et la décision de la section 9.

Recherche seulement : aucune sortie n'est une prescription, une dose ou un
diagnostic. Les données et les poids restent hors du dépôt.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np

from src import q4_cellgemma as q4

GENETIC_DECODERS = ("k562", "rpe1", "hepg2", "jurkat", "norman", "vcc")
DRY_RUN_BATCH = "batch1"
DRY_RUN_SEED_OFFSET = 2000
TEST_SEED_OFFSET = 1000
CHECK_REQUESTS = 2


def test_requests(sample: list[str]) -> list[tuple[str, str, int]]:
    """Requêtes du passage unique : les deux lots d'une perturbation se suivent.

    Le rang i compte les 80 requêtes dans cet ordre ; la graine est 1000 + i.
    """
    pairs = [(p, batch) for p in sample for batch in q4.TEST_BATCHES]
    return [(p, batch, TEST_SEED_OFFSET + i) for i, (p, batch) in enumerate(pairs)]


def complete_units(records: list[dict], sample: list[str]) -> list[tuple[str, dict[str, str | None]]]:
    """Perturbations dont les deux requêtes sont finies, dans l'ordre du tirage.

    Une requête finie a le statut `ok` (sortie lue) ou `echec` après la relance
    prévue ; un échec vaut None, c'est-à-dire une prédiction égale à la référence.
    Pour une même requête, le dernier enregistrement l'emporte.
    """
    latest: dict[tuple[str, str], dict] = {}
    for record in records:
        latest[(record["perturbation"], record["lot"])] = record
    units = []
    for perturbation in sample:
        outputs: dict[str, str | None] = {}
        for batch in q4.TEST_BATCHES:
            record = latest.get((perturbation, batch))
            if record is None or record.get("statut") not in ("ok", "echec"):
                break
            outputs[batch] = record["sortie"] if record["statut"] == "ok" else None
        else:
            units.append((perturbation, outputs))
    return units


def cell_counts(annotations: Path) -> Counter:
    counts: Counter = Counter()
    with gzip.open(annotations, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            counts[(row["Batch"], row["Perturbation"])] += 1
    return counts


def gene_symbols(gene_annotations: Path) -> list[str]:
    with gzip.open(gene_annotations, "rt", encoding="utf-8", newline="") as handle:
        return [row["gene_symbol"] for row in csv.DictReader(handle)]


def prepare(arguments: argparse.Namespace) -> None:
    sentences = json.loads((arguments.snapshot / "kg_sentences.json").read_text(encoding="utf-8"))
    model_genes = set(sentences)
    counts = cell_counts(arguments.annotations)
    all_batches = q4.DEV_BATCHES + q4.TEST_BATCHES
    eligible = q4.eligible_perturbations(counts, all_batches, model_genes)
    test_sample, dev_sample = q4.protocol_samples(eligible)

    saved = np.load(arguments.dev)
    if set(saved["batches"].tolist()) - set(q4.DEV_BATCHES):
        raise SystemExit("Les agrégats contiennent un lot de test : arrêt.")
    means = q4.group_means(
        saved["sums"], saved["cells"], saved["batches"].tolist(), saved["perturbations"].tolist()
    )
    symbols = gene_symbols(arguments.genes)
    control = q4.development_control_mean(means, counts, q4.DEV_BATCHES)
    evaluated = q4.select_evaluated_genes(control, symbols, model_genes)
    reference_perturbations = [p for p in eligible if p not in set(test_sample)]
    reference = q4.development_reference(means, q4.DEV_BATCHES, reference_perturbations)

    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(arguments.output, reference=reference, evaluated=np.array(evaluated))
    summary = {
        "eligibles": len(eligible),
        "echantillon_test": test_sample,
        "echantillon_developpement": dev_sample,
        "perturbations_de_reference": len(reference_perturbations),
        "genes_evalues": len(evaluated),
    }
    arguments.output.with_suffix(".json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if not isinstance(v, list)}, ensure_ascii=False))


class ExpressionDecoder:
    """Décodeur publié avec CellGemma (fiche du modèle, Apache 2.0), réécrit à l'identique."""

    def __init__(self, directory: Path):
        import torch
        from safetensors.torch import load_file
        from torch import nn

        config = json.loads((directory / "config.json").read_text(encoding="utf-8"))
        layers, width = [nn.BatchNorm1d(config["input_dim"] + 1)], config["input_dim"] + 1
        for hidden in config["hidden_dims"]:
            layers += [nn.Linear(width, hidden), nn.ReLU()]
            width = hidden
        self.mlp = nn.Sequential(*layers, nn.Linear(width, 1))
        state = {k.removeprefix("mlp."): v for k, v in load_file(directory / "model.safetensors").items()}
        if "bn0.weight" in state:
            state = {k: v for k, v in state.items() if not k.startswith("bn0.")}
        self.mlp.load_state_dict(state)
        self.mlp.eval()
        self.torch = torch

    def __call__(self, features: list[list[float]], baseline_values: list[float]) -> np.ndarray:
        torch = self.torch
        with torch.no_grad():
            feats = torch.tensor(features, dtype=torch.float32)
            ctrl = torch.tensor(baseline_values, dtype=torch.float32).view(-1, 1)
            x = self.mlp(torch.cat([feats, ctrl], dim=1))
            eps = 1e-6
            ctrl_safe = ctrl - torch.where(x >= 0, eps, -eps)
            exp_term = (x / ctrl_safe).clamp(max=88.0)
            delta = torch.where(x > 0, x, ctrl_safe * (torch.exp(exp_term) - 1.0)) + eps
        return delta.numpy().ravel()


def residual(text: str, baseline: np.ndarray, symbols: list[str], decoder: ExpressionDecoder) -> np.ndarray:
    """Résidu décodé sur tous les gènes ; nul pour les gènes absents de la sortie."""
    index = {s.upper(): i for i, s in enumerate(symbols)}
    up, down = q4.parse_signed_genes(text, set(index))
    vector = np.zeros_like(baseline)
    rows = q4.decoder_features(up, down)
    if rows:
        positions = [index[gene] for gene, _ in rows]
        vector[positions] = decoder([f for _, f in rows], [float(baseline[i]) for i in positions])
    return vector


def dry_run(arguments: argparse.Namespace) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    sentences = json.loads((arguments.snapshot / "kg_sentences.json").read_text(encoding="utf-8"))
    prepared = np.load(arguments.prepared)
    summary = json.loads(arguments.prepared.with_suffix(".json").read_text(encoding="utf-8"))
    saved = np.load(arguments.dev)
    means = q4.group_means(
        saved["sums"], saved["cells"], saved["batches"].tolist(), saved["perturbations"].tolist()
    )
    symbols = gene_symbols(arguments.genes)
    model_mask = np.array([s.upper() in sentences for s in symbols])
    model_symbols = [s for s, keep in zip(symbols, model_mask) if keep]
    reference = prepared["reference"]
    evaluated = prepared["evaluated"]
    control = means[(DRY_RUN_BATCH, q4.CONTROL_LABEL)]
    baseline = np.maximum(0.0, control + reference)
    decoders = {name: ExpressionDecoder(arguments.snapshot / "decoders" / name) for name in GENETIC_DECODERS}

    tokenizer = AutoTokenizer.from_pretrained(str(arguments.snapshot), local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(arguments.snapshot), local_files_only=True, trust_remote_code=False,
        device_map={"": "cpu"}, dtype=torch.bfloat16,
    ).eval()
    end_ids = [tokenizer.eos_token_id, tokenizer.convert_tokens_to_ids("<turn|>")]

    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    perturbations = summary["echantillon_developpement"][: arguments.limit]
    for rank, perturbation in enumerate(perturbations):
        prompt = q4.build_prompt(
            sentences[perturbation], control[model_mask], reference[model_mask], model_symbols
        )
        inputs = tokenizer(q4.chat_wrap(prompt), return_tensors="pt", add_special_tokens=False)
        seed = DRY_RUN_SEED_OFFSET + rank
        torch.manual_seed(seed)
        start = perf_counter()
        with torch.no_grad():
            output = model.generate(
                **inputs, max_new_tokens=arguments.max_new_tokens, do_sample=True,
                temperature=0.7, pad_token_id=tokenizer.pad_token_id, eos_token_id=end_ids,
            )
        seconds = perf_counter() - start
        generated = output[0, inputs["input_ids"].shape[1]:]
        text = tokenizer.decode(generated, skip_special_tokens=True).strip()
        up, down = q4.parse_signed_genes(text, {s.upper() for s in symbols})
        observed = q4.observed_response(means[(DRY_RUN_BATCH, perturbation)], control)
        record = {
            "perturbation": perturbation, "lot": DRY_RUN_BATCH, "graine": seed,
            "jetons_entree": int(inputs["input_ids"].shape[1]), "jetons_generes": int(generated.numel()),
            "duree_s": round(seconds, 1), "genes_hausse": len(up), "genes_baisse": len(down),
            "r_reference": q4.pearson(reference[evaluated], observed[evaluated]),
            "r_decodeurs": {
                name: q4.pearson(
                    (reference + residual(text, baseline, symbols, decoder))[evaluated], observed[evaluated]
                )
                for name, decoder in decoders.items()
            },
            "sortie": text,
        }
        with arguments.output.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(json.dumps({k: v for k, v in record.items() if k != "sortie"}, ensure_ascii=False), flush=True)


def load_context(snapshot: Path, genes: Path, prepared: Path, aggregates: Path) -> dict:
    """Phrases, symboles, référence, gènes évalués et moyennes par groupe."""
    sentences = json.loads((snapshot / "kg_sentences.json").read_text(encoding="utf-8"))
    saved = np.load(aggregates)
    symbols = gene_symbols(genes)
    model_mask = np.array([s.upper() in sentences for s in symbols])
    prepared_arrays = np.load(prepared)
    return {
        "sentences": sentences,
        "summary": json.loads(prepared.with_suffix(".json").read_text(encoding="utf-8")),
        "batches": set(saved["batches"].tolist()),
        "means": q4.group_means(
            saved["sums"], saved["cells"], saved["batches"].tolist(), saved["perturbations"].tolist()
        ),
        "symbols": symbols,
        "model_mask": model_mask,
        "model_symbols": [s for s, keep in zip(symbols, model_mask) if keep],
        "reference": prepared_arrays["reference"],
        "evaluated": prepared_arrays["evaluated"],
    }


def export_requests(arguments: argparse.Namespace) -> None:
    context = load_context(arguments.snapshot, arguments.genes, arguments.prepared, arguments.aggregats)
    if arguments.mode == "test":
        if not arguments.passage_unique:
            raise SystemExit("Les requêtes de test demandent --passage-unique.")
        if context["batches"] != set(q4.TEST_BATCHES):
            raise SystemExit("Les agrégats ne sont pas ceux des lots de test : arrêt.")
        requests = test_requests(context["summary"]["echantillon_test"])
    else:
        if context["batches"] & set(q4.TEST_BATCHES):
            raise SystemExit("Le contrôle se fait sur le développement seulement : arrêt.")
        sample = context["summary"]["echantillon_developpement"][:CHECK_REQUESTS]
        requests = [(p, DRY_RUN_BATCH, DRY_RUN_SEED_OFFSET + i) for i, p in enumerate(sample)]

    mask = context["model_mask"]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    with arguments.output.open("w", encoding="utf-8") as handle:
        for perturbation, batch, seed in requests:
            control = context["means"][(batch, q4.CONTROL_LABEL)]
            prompt = q4.build_prompt(
                context["sentences"][perturbation], control[mask], context["reference"][mask],
                context["model_symbols"],
            )
            record = {"perturbation": perturbation, "lot": batch, "graine": seed, "invite": q4.chat_wrap(prompt)}
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({"mode": arguments.mode, "requetes": len(requests)}, ensure_ascii=False))


def score(arguments: argparse.Namespace) -> None:
    context = load_context(arguments.snapshot, arguments.genes, arguments.prepared, arguments.aggregats)
    if context["batches"] != set(q4.TEST_BATCHES):
        raise SystemExit("Les agrégats ne sont pas ceux des lots de test : arrêt.")
    records = [json.loads(line) for line in arguments.sorties.read_text(encoding="utf-8").splitlines() if line]
    sample = context["summary"]["echantillon_test"]
    expected = {(p, batch): seed for p, batch, seed in test_requests(sample)}
    if any(expected.get((r["perturbation"], r["lot"])) != r["graine"] for r in records):
        raise SystemExit("Une sortie ne correspond pas aux requêtes du passage unique : arrêt.")
    units = complete_units(records, sample)
    decoder = ExpressionDecoder(arguments.snapshot / "decoders" / arguments.decodeur)
    reference, evaluated, symbols = context["reference"], context["evaluated"], context["symbols"]

    rows = []
    for perturbation, outputs in units:
        observed, predicted, signatures = [], [], []
        for batch in q4.TEST_BATCHES:
            control = context["means"][(batch, q4.CONTROL_LABEL)]
            observed_full = q4.observed_response(context["means"][(batch, perturbation)], control)
            text = outputs[batch]
            if text is None:
                prediction = reference
                signatures.append(0.0)
            else:
                baseline = np.maximum(0.0, control + reference)
                prediction = reference + residual(text, baseline, symbols, decoder)
                known = {s.upper() for s in symbols}
                signature = q4.signature_scores(*q4.parse_signed_genes(text, known), symbols)
                r_signature = q4.pearson(signature[evaluated], (observed_full - reference)[evaluated])
                signatures.append(0.0 if np.isnan(r_signature) else r_signature)
            observed.append(observed_full[evaluated])
            predicted.append(prediction[evaluated])
        gap = q4.perturbation_gap(observed, predicted, reference[evaluated])
        rows.append({
            "perturbation": perturbation,
            "ecart": gap,
            "r_signature": float(np.mean(signatures)),
            "echecs": sum(text is None for text in outputs.values()),
            "r_reference": [q4.pearson(reference[evaluated], o) for o in observed],
        })

    result: dict = {"decodeur": arguments.decodeur, "unites": len(rows), "par_perturbation": rows}
    try:
        mean, low, high = q4.bootstrap_interval([row["ecart"] for row in rows])
        result.update({"ecart_moyen": mean, "ic95": [low, high]})
        signature = q4.bootstrap_interval([row["r_signature"] for row in rows])
        result["secondaire_signature"] = {"r_moyen": signature[0], "ic95": list(signature[1:])}
        result["decision"] = q4.decision(low, arguments.moteurs_1_2 == "oui", len(rows))
    except q4.InsufficientData:
        result["decision"] = q4.decision(float("nan"), arguments.moteurs_1_2 == "oui", 0)
        result["statut"] = "données insuffisantes"
    durations = [r["duree_s"] for r in records if r.get("statut") == "ok"]
    result["durees_s"] = {"n": len(durations), "mediane": float(np.median(durations)) if durations else None}
    lengths = [r["jetons_generes"] for r in records if r.get("statut") == "ok" and "jetons_generes" in r]
    result["jetons_generes"] = {"n": len(lengths), "mediane": float(np.median(lengths)) if lengths else None}
    arguments.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "par_perturbation"}, ensure_ascii=False))


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="etape", required=True)
    for name in ("preparer", "essai"):
        step = sub.add_parser(name)
        step.add_argument("--snapshot", type=Path, required=True)
        step.add_argument("--annotations", type=Path, required=True)
        step.add_argument("--genes", type=Path, required=True)
        step.add_argument("--dev", type=Path, required=True)
        step.add_argument("--output", type=Path, required=True)
    sub.choices["essai"].add_argument("--prepared", type=Path, required=True)
    sub.choices["essai"].add_argument("--limit", type=int, default=q4.DEV_SAMPLE_SIZE)
    sub.choices["essai"].add_argument("--max-new-tokens", type=int, default=2000)

    requests = sub.add_parser("requetes")
    requests.add_argument("--mode", choices=("controle", "test"), required=True)
    requests.add_argument("--passage-unique", action="store_true")
    scoring = sub.add_parser("score")
    scoring.add_argument("--sorties", type=Path, required=True)
    scoring.add_argument("--decodeur", choices=GENETIC_DECODERS, required=True)
    scoring.add_argument("--moteurs-1-2", choices=("oui", "non"), required=True)
    for step in (requests, scoring):
        step.add_argument("--snapshot", type=Path, required=True)
        step.add_argument("--genes", type=Path, required=True)
        step.add_argument("--prepared", type=Path, required=True)
        step.add_argument("--aggregats", type=Path, required=True)
        step.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    steps = {"preparer": prepare, "essai": dry_run, "requetes": export_requests, "score": score}
    steps[arguments.etape](arguments)


if __name__ == "__main__":
    main()
