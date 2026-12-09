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
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    if arguments.prompt_tokens < 1 or arguments.new_tokens < 2:
        raise SystemExit("Il faut au moins un jeton d'entrée et deux jetons générés.")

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

    def run(new_tokens: int) -> float:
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

    prefill_seconds = run(1)
    total_seconds = run(arguments.new_tokens)
    decode_seconds = (total_seconds - prefill_seconds) / (arguments.new_tokens - 1)

    memory = psutil.Process().memory_info()
    print(json.dumps({
        "classe": type(model).__name__,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "threads": torch.get_num_threads(),
        "dtype": str(model.dtype),
        "jetons_entree": arguments.prompt_tokens,
        "jetons_generes": arguments.new_tokens,
        "graine": arguments.seed,
        "chargement_s": round(load_seconds, 2),
        "prefill_s": round(prefill_seconds, 2),
        "decodage_s_par_jeton": round(decode_seconds, 2),
        "total_s": round(total_seconds, 2),
        "pic_memoire_mio": round(memory.peak_wset / 2**20, 1),
        "memoire_mio": round(memory.rss / 2**20, 1),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
