"""Tire des loci ClinVar sans les choisir, selon le protocole du locus non préparé.

Le tirage se fait en deux temps, pour qu'il soit vérifiable. `--population`
interroge ClinVar, enregistre le texte exact de la requête, la date, le nombre
d'entrées et l'empreinte du fichier produit. `--tirage` tire ensuite les rangs
dans cette population et récupère les identifiants correspondants. Séparer les
deux empêche de relancer une requête jusqu'à ce que le tirage plaise.

La population n'est pas téléchargée : ClinVar en compte trop. Les rangs sont
tirés dans l'intervalle complet, puis chaque identifiant est demandé à son
rang. Le tirage est donc uniforme sur toute la population, et non sur ses
premiers résultats. Sa reproductibilité tient à la stabilité de l'ordre renvoyé
par ClinVar, qui n'est pas garantie dans le temps : la date est enregistrée.

Aucune donnée personnelle n'accompagne les requêtes : seul un nom d'outil
générique est transmis, sans adresse de contact.
"""

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from hashlib import sha256
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
TOOL = "precision-health-ai"
POPULATION_FILE = "clinvar-population-locus.json"
DRAW_FILE = "clinvar-tirage-locus.json"

# Texte figé par le protocole, consigné avec le résultat.
POPULATION_QUERY = (
    '"single nucleotide variant"[Type of variation] '
    'AND "missense variant"[Molecular consequence] '
    'AND "germline"[Allele origin]'
)
SEED = 42
DRAW_SIZE = 5
# NCBI accepte trois requêtes par seconde sans clé d'accès. Une demie-seconde
# entre deux requêtes laisse de la marge ; un refus 429 est réessayé en
# attendant plus longtemps, plutôt que d'abandonner un tirage en cours.
PAUSE_SECONDS = 0.5
RETRIES = 4
_last_request = 0.0


def request_bytes(url: str) -> bytes:
    """Appelle NCBI en tenant le débit, et réessaie un refus pour débit excessif.

    Abandonner au milieu d'un tirage obligerait à le refaire, ce que le
    protocole interdit.
    """
    global _last_request
    for attempt in range(RETRIES):
        waited = time.monotonic() - _last_request
        if waited < PAUSE_SECONDS:
            time.sleep(PAUSE_SECONDS - waited)
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as refusal:
            if refusal.code != 429 or attempt == RETRIES - 1:
                raise
            time.sleep(PAUSE_SECONDS * 4 * (attempt + 1))
        finally:
            _last_request = time.monotonic()
    raise RuntimeError("débit NCBI non résolu après plusieurs essais.")


def request_ids(retstart: int, retmax: int) -> dict:
    """Interroge ClinVar et rend le nombre total et les identifiants demandés.

    Le débit est tenu en deçà de ce que NCBI accepte sans clé d'accès, et un
    refus pour débit excessif est réessayé : abandonner au milieu d'un tirage
    obligerait à le refaire, ce que le protocole interdit.
    """
    query = urllib.parse.urlencode({
        "db": "clinvar", "term": POPULATION_QUERY, "retmode": "json",
        "retstart": retstart, "retmax": retmax, "tool": TOOL,
    })
    payload = json.loads(request_bytes(f"{EUTILS}?{query}"))
    result = payload.get("esearchresult") or {}
    if "count" not in result:
        raise ValueError(f"réponse ClinVar inattendue : {sorted(payload)}")
    return {"count": int(result["count"]), "idlist": result.get("idlist") or []}


def record_population(path: Path | None = None) -> dict:
    """Fixe la population : requête, date et effectif, avant tout tirage."""
    from datetime import date

    answer = request_ids(0, 1)
    population = {
        "requete": POPULATION_QUERY,
        "base": "clinvar",
        "date": date.today().isoformat(),
        "effectif": answer["count"],
        "graine": SEED,
        "tirage_prevu": DRAW_SIZE,
        "note": "Effectif renvoye par ClinVar a cette date. L'ordre des resultats"
                " n'est pas garanti stable dans le temps.",
    }
    destination = path or DATA_DIR / POPULATION_FILE
    destination.parent.mkdir(exist_ok=True)
    content = json.dumps(population, ensure_ascii=False, indent=2) + "\n"
    destination.write_text(content, encoding="utf-8", newline="\n")
    population["sha256"] = sha256(content.encode("utf-8")).hexdigest()
    return population


def drawn_ranks(effectif: int, seed: int = SEED, count: int = DRAW_SIZE) -> list[int]:
    """Rangs tirés sans remise, reproductibles à partir de la graine."""
    if effectif < count:
        raise ValueError(f"population trop petite : {effectif} pour {count} loci.")
    return sorted(random.Random(seed).sample(range(effectif), count))


def draw(population_path: Path | None = None, destination: Path | None = None) -> dict:
    """Tire les loci et écrit la liste, avant tout appel aux sources d'annotation."""
    source = population_path or DATA_DIR / POPULATION_FILE
    population = json.loads(source.read_bytes())
    ranks = drawn_ranks(population["effectif"], population["graine"],
                        population.get("tirage_prevu", DRAW_SIZE))
    loci = []
    for rank in ranks:
        answer = request_ids(rank, 1)
        if answer["count"] != population["effectif"]:
            raise ValueError(
                f"effectif changé depuis la population : {answer['count']} "
                f"au lieu de {population['effectif']}."
            )
        if len(answer["idlist"]) != 1:
            raise ValueError(f"aucun identifiant au rang {rank}.")
        loci.append({"rang": rank, "clinvar_id": answer["idlist"][0]})
    result = {
        "population": population,
        "graine": population["graine"],
        "rangs": ranks,
        "loci": loci,
    }
    target = destination or DATA_DIR / DRAW_FILE
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    target.write_text(content, encoding="utf-8", newline="\n")
    result["sha256"] = sha256(content.encode("utf-8")).hexdigest()
    return result


def fetch_records(destination: Path | None = None) -> list[dict]:
    """Récupère la fiche ClinVar de chaque locus tiré et rend leurs empreintes.

    Seules les empreintes sont rendues, pas le contenu : le registre doit être
    rempli avant que la fiche serve à quoi que ce soit.
    """
    folder = destination or DATA_DIR
    drawn = json.loads((folder / DRAW_FILE).read_bytes())
    records = []
    for locus in drawn["loci"]:
        identifier = locus["clinvar_id"]
        query = urllib.parse.urlencode({
            "db": "clinvar", "id": identifier, "retmode": "json", "tool": TOOL,
        })
        content = request_bytes(f"{ESUMMARY}?{query}")
        name = f"clinvar-{identifier}.json"
        (folder / name).write_bytes(content)
        records.append({
            "clinvar_id": identifier, "rang": locus["rang"],
            "fichier": name, "sha256": sha256(content).hexdigest(),
            "octets": len(content),
        })
    return records


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--population", action="store_true",
                         help="Fixe la population et l'enregistre, sans tirer.")
    actions.add_argument("--tirage", action="store_true",
                         help="Tire les loci dans la population déjà fixée.")
    actions.add_argument("--fiches", action="store_true",
                         help="Récupère la fiche ClinVar de chaque locus tiré.")
    args = parser.parse_args(argv)
    if args.population:
        population = record_population()
        print(json.dumps(population, ensure_ascii=False))
        return
    if args.fiches:
        print(json.dumps(fetch_records(), ensure_ascii=False, indent=2))
        return
    source = DATA_DIR / POPULATION_FILE
    if not source.is_file():
        print(f"Population absente : lancer --population d'abord ({source.name}).",
              file=sys.stderr)
        raise SystemExit(2)
    result = draw()
    print(json.dumps({
        "graine": result["graine"], "rangs": result["rangs"],
        "loci": result["loci"], "sha256": result["sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
