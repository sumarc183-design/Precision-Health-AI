"""Mesure les ressources d'une inférence CellGemma sur CPU.

Cette mesure répond à Q6 : combien coûte une inférence sur ce poste. Elle ne
mesure aucune capacité prédictive. Les identifiants de jetons sont tirés au
hasard avec une graine fixée, car le snapshot vérifié ne contient pas de
tokenizer. Le coût d'un passage avant dépend de la longueur de séquence et non
du contenu, donc la mesure reste valable, mais la sortie du modèle n'a aucun
sens biologique et ne doit pas être interprétée.

Les poids ne sont pas dans le dépôt. Le chemin du snapshot est passé en
argument et ses empreintes doivent être vérifiées avant l'appel.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import perf_counter

RESERVED_TOKEN_IDS = 3


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--prompt-tokens", type=int, default=64)
    parser.add_argument("--new-tokens", type=int, default=4)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def median(values: list[float]) -> float:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def derive_timings(
    single_times: list[float],
    full_times: list[float],
    decode_steps: list[float],
    new_tokens: int,
) -> dict[str, float]:
    """Déduit les durées publiées des relevés bruts, en secondes.

    Le décodage est la médiane des pas mesurés avec le cache. Le passage avant
    utile est le premier jeton moins un pas de décodage. Le décodage déduit de
    generate n'est qu'un point de comparaison.
    """
    if new_tokens < 2:
        raise ValueError("Il faut au moins deux jetons générés.")
    if not single_times or not full_times or not decode_steps:
        raise ValueError("Chaque série de relevés doit contenir au moins une valeur.")
    decode_seconds = median(decode_steps)
    return {
        "premier_jeton_s": median(single_times),
        "decodage_s_par_jeton": decode_seconds,
        "passage_avant_s": median(single_times) - decode_seconds,
        "decodage_par_generate_s_par_jeton": (median(full_times) - median(single_times))
        / (new_tokens - 1),
    }


def main() -> None:
    arguments = parse_arguments()
    if arguments.prompt_tokens < 1 or arguments.new_tokens < 2:
        raise SystemExit("Il faut au moins un jeton d'entrée et deux jetons générés.")
    if arguments.repeats < 1:
        raise SystemExit("Il faut au moins une répétition.")

    import psutil
    import torch
    import transformers
    from transformers import AutoModelForCausalLM

    start = perf_counter()
    model, loading_info = AutoModelForCausalLM.from_pretrained(
        str(arguments.snapshot),
        local_files_only=True,
        trust_remote_code=False,
        device_map={"": "cpu"},
        dtype=torch.bfloat16,
        output_loading_info=True,
    )
    model.eval()
    load_seconds = perf_counter() - start
    if any(loading_info.get(key) for key in ("missing_keys", "mismatched_keys", "error_msgs")):
        raise RuntimeError(str(loading_info))

    generator = torch.Generator().manual_seed(arguments.seed)

    input_ids = torch.randint(
        RESERVED_TOKEN_IDS,
        model.config.vocab_size,
        (1, arguments.prompt_tokens),
        generator=generator,
    )
    attention_mask = torch.ones_like(input_ids)

    def forward_pass(ids: "torch.Tensor") -> float:
        start_run = perf_counter()
        with torch.inference_mode():
            model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False)
        return perf_counter() - start_run

    def cached_decode(steps: int) -> list[float]:
        """Décode pas à pas avec le cache, en chronométrant chaque pas."""
        durations = []
        with torch.inference_mode():
            output = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                use_cache=True,
            )
            past = output.past_key_values
            token = output.logits[:, -1:].argmax(-1)
            length = input_ids.shape[1]
            for _ in range(steps):
                length += 1
                start_step = perf_counter()
                output = model(
                    input_ids=token,
                    attention_mask=torch.ones((1, length), dtype=torch.long),
                    past_key_values=past,
                    use_cache=True,
                )
                durations.append(perf_counter() - start_step)
                past = output.past_key_values
                token = output.logits[:, -1:].argmax(-1)
        return durations

    def generate_run(new_tokens: int) -> float:
        start_run = perf_counter()
        with torch.inference_mode():
            model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                min_new_tokens=new_tokens,
                max_new_tokens=new_tokens,
                do_sample=False,
                use_cache=True,
            )
        return perf_counter() - start_run

    # Chauffe, jamais chronométrée. Elle se fait à la longueur réelle du
    # prompt : le premier passage de cette taille paie l'initialisation
    # paresseuse, l'allocation et la mise en place des threads.
    cached_decode(2)
    generate_run(2)

    # Le premier jeton est dominé par le passage avant. C'est la grandeur la
    # plus stable et celle qui décide du délai perçu.
    single_times = [generate_run(1) for _ in range(arguments.repeats)]

    # Décodage mesuré pas à pas avec le cache. Chaque pas est chronométré, donc
    # une dérive éventuelle resterait visible au lieu d'être moyennée.
    decode_steps = cached_decode(arguments.new_tokens)

    # Point de comparaison : le même décodage piloté par generate.
    full_times = [generate_run(arguments.new_tokens) for _ in range(arguments.repeats)]

    # Le passage avant direct calcule les logits sur toutes les positions, ce
    # dont une inférence n'a pas besoin. Relevé à part, jamais confondu avec
    # le coût d'une inférence.
    all_logits_times = [forward_pass(input_ids) for _ in range(arguments.repeats)]

    timings = derive_timings(single_times, full_times, decode_steps, arguments.new_tokens)
    decode_seconds = timings["decodage_s_par_jeton"]
    prefill_seconds = timings["passage_avant_s"]
    decode_by_generate = timings["decodage_par_generate_s_par_jeton"]

    memory = psutil.Process().memory_info()
    print(json.dumps({
        "classe": type(model).__name__,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "threads": torch.get_num_threads(),
        "dtype": str(model.dtype),
        "jetons_entree": arguments.prompt_tokens,
        "jetons_generes": arguments.new_tokens,
        "repetitions": arguments.repeats,
        "graine": arguments.seed,
        "chargement_s": round(load_seconds, 2),
        "premier_jeton_s": round(median(single_times), 2),
        "premier_jeton_mesures_s": [round(value, 2) for value in single_times],
        "passage_avant_s": round(prefill_seconds, 2),
        "decodage_s_par_jeton": round(decode_seconds, 2),
        "decodage_pas_s": [round(value, 3) for value in decode_steps],
        "decodage_par_generate_s_par_jeton": round(decode_by_generate, 2),
        "generation_n_jetons_mesures_s": [round(value, 2) for value in full_times],
        "logits_toutes_positions_mesures_s": [round(value, 2) for value in all_logits_times],
        "pic_memoire_mio": round(memory.peak_wset / 2**20, 1),
        "memoire_mio": round(memory.rss / 2**20, 1),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
