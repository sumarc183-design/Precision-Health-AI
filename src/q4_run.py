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
import subprocess
from collections import Counter
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import numpy as np

from src import q4_cellgemma as q4

GENETIC_DECODERS = ("k562", "rpe1", "hepg2", "jurkat", "norman", "vcc")
DRY_RUN_BATCH = "batch1"
DRY_RUN_SEED_OFFSET = 2000
TEST_SEED_OFFSET = 1000
CHECK_REQUESTS = 2
MAX_NEW_TOKENS = 2000

# Fixés et commités avant de recevoir une sortie de test (protocole, section 12).
RETAINED_DECODER = "vcc"
ENGINES_1_2_PASS = True
TEST_REQUESTS_SHA256 = "f087402843e91b1eea435001c86df4be95c405d9faf506fbee16b96286e8e764"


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
    Une requête finie deux fois arrête le calcul : il ne faut pas pouvoir choisir.
    """
    latest: dict[tuple[str, str], dict] = {}
    for record in records:
        if record.get("statut") not in ("ok", "echec"):
            continue
        key = (record["perturbation"], record["lot"])
        if key in latest:
            raise SystemExit(f"Deux sorties finies pour {key[0]} dans {key[1]} : arrêt.")
        latest[key] = record
    units = []
    for perturbation in sample:
        outputs: dict[str, str | None] = {}
        for batch in q4.TEST_BATCHES:
            record = latest.get((perturbation, batch))
            if record is None:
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


def file_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 24):
            digest.update(block)
    return digest.hexdigest()


def read_outputs(path: Path, sample: list[str]) -> list[dict]:
    """Sorties du passage unique ; arrêt si une ligne est illisible ou étrangère."""
    try:
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    except json.JSONDecodeError as error:
        raise SystemExit(f"Ligne illisible dans {path.name} : arrêt.") from error
    expected = {(p, batch): seed for p, batch, seed in test_requests(sample)}
    if any(expected.get((r.get("perturbation"), r.get("lot"))) != r.get("graine") for r in records):
        raise SystemExit("Une sortie ne correspond pas aux requêtes du passage unique : arrêt.")
    return records


def evaluate_units(
    units: list[tuple[str, dict[str, str | None]]],
    context: dict,
    decode: Callable[[str, np.ndarray], np.ndarray],
) -> list[dict]:
    """Écart principal et signature secondaire de chaque perturbation complète."""
    reference, evaluated, symbols = context["reference"], context["evaluated"], context["symbols"]
    known = {s.upper() for s in symbols}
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
                prediction = reference + decode(text, np.maximum(0.0, control + reference))
                signature = q4.signature_scores(*q4.parse_signed_genes(text, known), symbols)
                r_signature = q4.pearson(signature[evaluated], (observed_full - reference)[evaluated])
                signatures.append(0.0 if np.isnan(r_signature) else r_signature)
            observed.append(observed_full[evaluated])
            predicted.append(prediction[evaluated])
        rows.append({
            "perturbation": perturbation,
            "ecart": q4.perturbation_gap(observed, predicted, reference[evaluated]),
            "r_signature": float(np.mean(signatures)),
            "echecs": sum(text is None for text in outputs.values()),
            "r_reference": [q4.pearson(reference[evaluated], o) for o in observed],
        })
    return rows


def summarize(rows: list[dict]) -> dict:
    """Statut de Q4, mesures et décision. Aucune mesure n'est publiée sous le seuil d'unités."""
    result: dict = {"unites": len(rows)}
    if len(rows) < q4.MIN_UNITS:
        result["statut_q4"] = "non mesurable"
        result["motif"] = f"données insuffisantes : {len(rows)} unités pour {q4.MIN_UNITS} requises"
    elif any(np.isnan(row["ecart"]) for row in rows):
        result["statut_q4"] = "non mesurable"
        result["motif"] = "données insuffisantes : corrélation non définie pour au moins une unité"
    else:
        mean, low, high = q4.bootstrap_interval([row["ecart"] for row in rows])
        signature = q4.bootstrap_interval([row["r_signature"] for row in rows])
        result |= {
            "statut_q4": "mesuré",
            "ecart_moyen": mean,
            "ic95": [low, high],
            "secondaire_signature": {"r_moyen": signature[0], "ic95": list(signature[1:])},
            "decision": q4.decision(low, ENGINES_1_2_PASS, len(rows)),
        }
        return result
    result["decision"] = q4.decision(float("nan"), ENGINES_1_2_PASS, 0)
    return result


def without_nan(value):
    """Remplace NaN par null : le JSON publié reste strict."""
    if isinstance(value, dict):
        return {k: without_nan(v) for k, v in value.items()}
    if isinstance(value, list):
        return [without_nan(v) for v in value]
    return None if isinstance(value, float) and np.isnan(value) else value


def git_state() -> dict:
    def run(*command: str) -> str:
        return subprocess.run(
            ["git", *command], cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, check=False,
        ).stdout.strip()

    return {"commit": run("rev-parse", "HEAD"), "src_modifie": bool(run("status", "--porcelain", "src"))}


def score(arguments: argparse.Namespace) -> None:
    if arguments.output.exists():
        raise SystemExit(f"{arguments.output.name} existe déjà : le score ne se calcule qu'une fois.")
    if file_sha256(arguments.requetes) != TEST_REQUESTS_SHA256:
        raise SystemExit("Les requêtes ne sont pas celles du passage unique : arrêt.")
    context = load_context(arguments.snapshot, arguments.genes, arguments.prepared, arguments.aggregats)
    if context["batches"] != set(q4.TEST_BATCHES):
        raise SystemExit("Les agrégats ne sont pas ceux des lots de test : arrêt.")
    sample = context["summary"]["echantillon_test"]
    records = read_outputs(arguments.sorties, sample)
    units = complete_units(records, sample)
    if len(units) < len(sample) and not arguments.arret_17_decembre:
        raise SystemExit(
            f"{len(units)} perturbations complètes sur {len(sample)} : finir la génération, "
            "ou --arret-17-decembre à l'échéance de la section 10."
        )

    decoder_dir = arguments.snapshot / "decoders" / RETAINED_DECODER
    decoder = ExpressionDecoder(decoder_dir)
    symbols = context["symbols"]
    rows = evaluate_units(units, context, lambda text, base: residual(text, base, symbols, decoder))

    result = summarize(rows)
    finished = [r for r in records if r.get("statut") == "ok"]
    durations = [r["duree_s"] for r in finished]
    lengths = [r["jetons_generes"] for r in finished]
    result |= {
        "durees_s": {"n": len(durations), "mediane": float(np.median(durations)) if durations else None},
        "jetons_generes": {
            "n": len(lengths), "mediane": float(np.median(lengths)) if lengths else None,
            "coupees_a_la_limite": sum(n >= MAX_NEW_TOKENS for n in lengths),
        },
        "reference_aucun_effet": "corrélation non définie (réponse constante)",
        "provenance": {
            "decodeur": RETAINED_DECODER,
            "moteurs_1_2_passent": ENGINES_1_2_PASS,
            "arret_17_decembre": arguments.arret_17_decembre,
            "git": git_state(),
            "machines": sorted({json.dumps(r.get("machine"), sort_keys=True) for r in finished}),
            "sha256": {
                "sorties": file_sha256(arguments.sorties),
                "requetes": TEST_REQUESTS_SHA256,
                "agregats_test": file_sha256(arguments.aggregats),
                "preparation": file_sha256(arguments.prepared),
                "echantillon": file_sha256(arguments.prepared.with_suffix(".json")),
                "decodeur": file_sha256(decoder_dir / "model.safetensors"),
            },
        },
        "par_perturbation": rows,
    }
    text = json.dumps(without_nan(result), ensure_ascii=False, indent=2, allow_nan=False)
    with arguments.output.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    print(json.dumps(
        without_nan({k: v for k, v in result.items() if k != "par_perturbation"}), ensure_ascii=False
    ))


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
    sub.choices["essai"].add_argument("--max-new-tokens", type=int, default=MAX_NEW_TOKENS)

    requests = sub.add_parser("requetes")
    requests.add_argument("--mode", choices=("controle", "test"), required=True)
    requests.add_argument("--passage-unique", action="store_true")
    scoring = sub.add_parser("score")
    scoring.add_argument("--sorties", type=Path, required=True)
    scoring.add_argument("--requetes", type=Path, required=True)
    scoring.add_argument("--arret-17-decembre", action="store_true",
                         help="Échéance de la section 10 : accepte une génération incomplète.")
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
