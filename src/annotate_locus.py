"""Récupère les annotations publiques des loci tirés, et les enregistre avant usage.

Troisième étape du protocole du locus non préparé, après `--population` et
`--tirage` de `src.draw_locus`. Pour chaque locus tiré, ce module demande la
longueur du chromosome à Ensembl, l'annotation VEP de l'allèle avec
AlphaMissense et MANE, puis les associations Open Targets du gène annoté.

La discipline du registre est tenue dans l'ordre des opérations, pas seulement
dans le résultat : chaque empreinte est inscrite dans le manifeste,
la réponse est écrite sous `data/` **puis** seulement son contenu est lu. La seule
lecture faite avant inscription est celle qui détermine la requête suivante, et
elle porte sur une réponse déjà inscrite.

Aucun choix n'est fait sur un locus : le transcrit vient de la règle MANE
Select appliquée par la chaîne, et aucune maladie n'est inventée quand ClinVar
n'en déclare pas. Les loci dont la fiche ne nomme pas de maladie sont déclarés
sans `disease_id`, ce que la règle B du protocole autorise.

Aucune donnée personnelle n'accompagne les requêtes : seul un nom d'outil
générique est transmis, sans adresse de contact.
"""

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
MANIFEST = ROOT / "docs" / "sources" / "locus-non-prepare.json"
DRAW_FILE = "clinvar-tirage-locus.json"
TOOL = "precision-health-ai"
ENSEMBL = "https://rest.ensembl.org"
VEP_PARAMS = "AlphaMissense=1&mane=1"
OPENTARGETS = "https://api.platform.opentargets.org/api/v4/graphql"
PAUSE_SECONDS = 1.0
RETRIES = 5
# Refus passagers d'un service public : ils se réessaient, contrairement à un
# 404 ou un 400, qui disent que la requête elle-même est mauvaise.
TRANSIENT = (429, 500, 502, 503, 504)
ACCESSION = re.compile(r"^NC_0*(\d+)\.\d+$")

TARGET_QUERY = (
    "query Target($id: String!) { meta { dataVersion { year month iteration } } "
    "target(ensemblId: $id) { id approvedSymbol "
    "associatedDiseases(page: {index: 0, size: 3}) "
    "{ count rows { score disease { id name } datasourceScores { id score } } } } }"
)

_last_request = 0.0


class Refused(RuntimeError):
    """Une source publique a refusé la requête, ou a répondu l'inattendu."""


def request_json(url: str, body: dict | None = None) -> bytes:
    """Appelle une source publique en tenant le débit, et réessaie un refus 429."""
    global _last_request
    payload = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Accept": "application/json", "User-Agent": TOOL}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(RETRIES):
        waited = time.monotonic() - _last_request
        if waited < PAUSE_SECONDS:
            time.sleep(PAUSE_SECONDS - waited)
        request = urllib.request.Request(url, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except urllib.error.HTTPError as refusal:
            if refusal.code not in TRANSIENT or attempt == RETRIES - 1:
                raise Refused(
                    f"{url} : HTTP {refusal.code}"
                    + (f", après {RETRIES} essais." if refusal.code in TRANSIENT else ".")
                ) from refusal
            time.sleep(PAUSE_SECONDS * 4 * (attempt + 1))
        finally:
            _last_request = time.monotonic()
    raise Refused(f"{url} : débit non résolu après {RETRIES} essais.")


def chromosome_of(spdi: str) -> str:
    """Numéro de chromosome porté par l'accession d'un SPDI canonique."""
    accession = spdi.split(":")[0]
    match = ACCESSION.match(accession)
    if not match:
        raise Refused(f"accession non reconnue dans le SPDI : {accession}.")
    number = int(match.group(1))
    if number == 23:
        return "X"
    if number == 24:
        return "Y"
    if not 1 <= number <= 22:
        raise Refused(f"chromosome hors de l'assemblage nucléaire : {accession}.")
    return str(number)


def tool_revision() -> str:
    """Révision du dépôt au moment de la récupération, et son état.

    Le score de Q4 n'avait enregistré qu'un commit et un indicateur binaire, ce
    qui ne permet pas de dire quel code a tourné. Ici la révision est inscrite
    locus par locus, avec la mention « modifié » si `src/` ne l'était pas.
    """
    try:
        revision = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, timeout=30,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain", "src"],
            capture_output=True, text=True, check=True, timeout=30,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "révision indéterminée"
    return f"{revision}+modifié" if dirty else revision


def read_record(path: Path) -> dict:
    """Champs utiles d'une fiche ClinVar déjà scellée au registre."""
    content = json.loads(path.read_bytes())
    result = content["result"]
    entry = result[result["uids"][0]]
    variants = entry.get("variation_set") or []
    if not variants:
        raise Refused(f"{path.name} : aucun variant décrit.")
    variant = variants[0]
    spdi = variant.get("canonical_spdi")
    if not spdi:
        raise Refused(f"{path.name} : pas de SPDI canonique.")
    return {
        "spdi": spdi,
        "nom": variant.get("variation_name") or "",
        "gene": next(
            (gene.get("symbol") for gene in entry.get("genes") or [] if gene.get("symbol")),
            "",
        ),
    }


def record_fingerprint(case_id: str, key: str, name: str, content: bytes,
                       manifest: Path | None = None) -> str:
    """Inscrit l'empreinte d'une réponse dans le manifeste, avant toute lecture."""
    path = manifest or MANIFEST
    declared = json.loads(path.read_bytes())
    fingerprint = sha256(content).hexdigest()
    entry = declared.setdefault("loci", {}).setdefault(case_id, {})
    responses = entry.setdefault("reponses", {})
    already = responses.get(key)
    if already and already[1] != fingerprint:
        raise Refused(
            f"{case_id} : l'empreinte {key} est déjà inscrite "
            f"({already[1][:12]}…) et la réponse récupérée en porte une autre "
            f"({fingerprint[:12]}…). Une empreinte inscrite ne se remplace pas."
        )
    responses[key] = [name, fingerprint]
    path.write_text(
        json.dumps(declared, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    return fingerprint


def archive_response(case_id: str, key: str, name: str, content: bytes,
                     manifest: Path | None = None) -> str:
    """Refuse toute divergence avant écriture et ne remplace jamais une archive."""
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / name
    if path.exists() and path.read_bytes() != content:
        raise Refused(f"{case_id} : archive {key} différente, original préservé.")
    fingerprint = record_fingerprint(case_id, key, name, content, manifest)
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(content)
    return fingerprint


def contig_length(chromosome: str) -> int:
    """Longueur du chromosome dans GRCh38, demandée à Ensembl plutôt qu'écrite."""
    content = request_json(f"{ENSEMBL}/info/assembly/homo_sapiens/{chromosome}")
    length = json.loads(content).get("length")
    if not length:
        raise Refused(f"longueur du chromosome {chromosome} absente de la réponse.")
    return int(length)


def annotate(case_id: str, record: Path, manifest: Path | None = None) -> dict:
    """Récupère et enregistre les trois réponses d'un locus, puis le déclare.

    L'ordre compte : la réponse VEP est écrite et son empreinte inscrite avant
    d'en lire le gène, qui détermine la requête Open Targets.
    """
    fiche = read_record(record)
    spdi = fiche["spdi"]
    chromosome = chromosome_of(spdi)
    _, interbase, reference, alternate = spdi.split(":")
    position = int(interbase) + 1
    variant = f"{chromosome} {position} . {reference} {alternate} . PASS ."

    vep_content = request_json(
        f"{ENSEMBL}/vep/human/region?{VEP_PARAMS}", {"variants": [variant]},
    )
    vep_name = f"ensembl-locus-{case_id}.json"
    vep_fingerprint = archive_response(case_id, "vep", vep_name, vep_content, manifest)

    annotations = [
        annotation
        for entry in json.loads(vep_content)
        for annotation in entry.get("transcript_consequences") or []
    ]
    scored = [a for a in annotations if a.get("alphamissense")]
    mane = [
        annotation for annotation in annotations
        if annotation.get("mane_select") and annotation.get("gene_id")
        and annotation.get("amino_acids") and annotation.get("protein_start")
    ]
    genes = {annotation["gene_id"] for annotation in mane}
    if len(genes) != 1:
        raise Refused(
            f"{case_id} : {len(genes)} gènes portent une annotation MANE Select "
            "avec conséquence protéique, la chaîne en exige un seul."
        )
    gene_id = genes.pop()

    platform_content = request_json(
        OPENTARGETS, {"query": TARGET_QUERY, "variables": {"id": gene_id}},
    )
    platform_name = f"opentargets-locus-{case_id}.json"
    platform_fingerprint = archive_response(
        case_id, "opentargets", platform_name, platform_content, manifest,
    )

    clinvar_name = record.name
    clinvar_fingerprint = record_fingerprint(
        case_id, "clinvar", clinvar_name, record.read_bytes(), manifest,
    )

    path = manifest or MANIFEST
    declared = json.loads(path.read_bytes())
    entry = declared["loci"][case_id]
    entry.update({
        "clinvar_id": record.stem.split("-")[-1],
        "spdi": spdi,
        "chromosome": chromosome,
        "contig_length": contig_length(chromosome),
        "gene_ensembl": gene_id,
        "outil_commit": tool_revision(),
        "variation_clinvar": fiche["nom"],
        "hypothese": f"Examiner le locus tiré {fiche['nom'] or case_id}.",
    })
    declared["etat"] = "annoté, avant exécution de la chaîne"
    path.write_text(
        json.dumps(declared, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    return {
        "cas": case_id,
        "spdi": spdi,
        "gene": gene_id,
        "annotations": len(annotations),
        "annotations_alphamissense": len(scored),
        "sha256": {
            "vep": vep_fingerprint,
            "opentargets": platform_fingerprint,
            "clinvar": clinvar_fingerprint,
        },
    }


def already_declared(case_id: str, manifest: Path | None = None) -> bool:
    """Un locus déjà complet ne doit pas être réenregistré.

    Une empreinte inscrite est un engagement : la remplacer par celle d'une
    récupération ultérieure effacerait l'enregistrement qu'elle constituait.
    Une reprise après interruption passe donc les loci déjà déclarés.
    """
    path = manifest or MANIFEST
    entry = (json.loads(path.read_bytes()).get("loci") or {}).get(case_id)
    if not entry:
        return False
    responses = entry.get("reponses") or {}
    return (
        all(key in responses for key in ("vep", "clinvar", "opentargets"))
        and bool(entry.get("spdi"))
        and bool(entry.get("contig_length"))
    )


def annotate_all(destination: Path | None = None, manifest: Path | None = None,
                 draw_file: str = DRAW_FILE) -> list[dict]:
    folder = destination or DATA_DIR
    drawn = json.loads((folder / draw_file).read_bytes())
    results = []
    for locus in drawn["loci"]:
        identifier = locus["clinvar_id"]
        record = folder / f"clinvar-{identifier}.json"
        if not record.is_file():
            raise Refused(f"fiche {record.name} absente : lancer --fiches d'abord.")
        case_id = f"tire-{identifier}"
        if already_declared(case_id, manifest):
            results.append({"cas": case_id, "deja_declare": True})
            continue
        try:
            results.append(annotate(case_id, record, manifest))
        except Refused as refusal:
            results.append({"cas": case_id, "annotation_impossible": str(refusal)})
    return results


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annoter", action="store_true", required=True,
                        help="Récupère et enregistre les annotations des loci tirés.")
    parser.add_argument("--suffixe", default="",
                        help="Suffixe du fichier de tirage, pour annoter un"
                             " tirage distinct du premier (exemple : 2).")
    args = parser.parse_args(argv)
    mark = f"-{args.suffixe}" if args.suffixe else ""
    draw_file = DRAW_FILE.replace(".json", f"{mark}.json")
    try:
        print(json.dumps(annotate_all(draw_file=draw_file),
                         ensure_ascii=False, indent=2))
    except Refused as refusal:
        print(f"Annotation interrompue : {refusal}", file=sys.stderr)
        raise SystemExit(2) from refusal


if __name__ == "__main__":
    main()
