"""Comparateur de développement sans entrée ClinVar ni cible attendue."""
import json
import re
from hashlib import sha256
from pathlib import Path

from src.check_annotation_demo import abstention
from src.classement_moteurs_1_2 import InsufficientData, normalise_identifier, rank_engine_2
from src.sources_candidats_ot import audit

FOLDER = Path(__file__).resolve().parents[1] / "data/controle-gwas"


ARCHIVES = {
    "HBB": ("rs334", "A", (
        "105785ba16518311ed4a703619d7e9a1b555d8c3cf044c31419c15919547654e",
        "79ddf8e834355ea18ba47525039c1b1dd24b3f9b7c16d9cbf5c6a3a5bd100ed7")),
    "PAH": ("rs5030858", "A", (
        "6f0500d7e7e736512faf877885359823598839abbfaddf0d463578205cc9a654",)),
}


def combine(pages):
    rows = []
    identifiers = set()
    total = None
    for i, response in enumerate(pages):
        if not isinstance(response, dict) or not isinstance(response.get("page"), dict):
            return []
        page = response["page"]
        embedded = response.get("_embedded")
        items = embedded.get("associations") if isinstance(embedded, dict) else None
        if not i:
            total = page.get("totalElements")
        if (not isinstance(items, list) or not items or page.get("number") != i
                or page.get("totalPages") != len(pages) or page.get("totalElements") != total):
            return []
        for item in items:
            key = item.get("association_id") if isinstance(item, dict) else None
            if type(key) not in (int, str) or not str(key).strip() or str(key) in identifiers:
                return []
            identifiers.add(str(key))
            rows.append(item)
    return rows if len(rows) == total else []


def rank(candidates, pages, rs, alt):
    """Le rsID et l’allèle viennent de l’entrée. Aucun libellé de maladie."""
    rows = combine(pages)
    if not rows:
        return abstention("réponse absente, dupliquée ou incomplète")
    if (alt not in ("A", "C", "T", "G") or not isinstance(rs, str)
            or not re.fullmatch(r"rs[1-9][0-9]*", rs)):
        return abstention("variant ou allèle ambigu")
    if not isinstance(candidates, list) or not candidates:
        return abstention("candidates absentes")
    try:
        candidates = [normalise_identifier(c) for c in candidates]
    except InsufficientData:
        return abstention("identifiant de candidate invalide")
    if len(candidates) != len(set(candidates)):
        return abstention("candidates absentes ou dupliquées")
    traits = set()
    retained = 0
    for row in rows:
        alleles = row.get("snp_allele")
        if (row.get("multi_snp_haplotype") is not False or row.get("snp_interaction") is not False
                or not isinstance(alleles, list) or len(alleles) != 1
                or not isinstance(alleles[0], dict) or alleles[0].get("rs_id") != rs
                or alleles[0].get("effect_allele") != alt
                or not re.fullmatch(r"[1-9][0-9]*", str(row.get("pubmed_id")))):
            continue
        terms = row.get("efo_traits")
        if not isinstance(terms, list) or not terms:
            return abstention("traits absents")
        for term in terms:
            if not isinstance(term, dict):
                return abstention("trait illisible")
            try:
                traits.add(normalise_identifier(term.get("efo_id")))
            except InsufficientData:
                return abstention("identifiant de trait absent")
        retained += 1
    common = traits.intersection(candidates)
    counts = dict(associations=len(rows), retenues=retained, traits=len(traits),
                  correspondances=len(common))
    if not common:
        return {**abstention("aucune correspondance exploitable"), **counts}
    return {"statut": "classement de développement", **counts,
            "ordre": sorted(candidates, key=lambda item: item not in common)}


def replay():
    reports = audit()
    results = {}
    for symbol, (rs, alt, digests) in ARCHIVES.items():
        candidates = rank_engine_2([row["id"] for row in reports[symbol]["candidates"]])
        pages = []
        for number, digest in enumerate(digests):
            name = f"{rs}-{number}.json" if number else f"{rs}.json"
            try:
                raw = (FOLDER / name).read_bytes()
            except FileNotFoundError:
                break
            if sha256(raw).hexdigest() != digest:
                raise ValueError(f"Archive modifiée pour {rs}")
            pages.append(json.loads(raw))
        result = rank(candidates, pages, rs, alt)
        results[symbol] = (candidates, result)
    return results


def evaluate(results):
    # Les identifiants attendus n’interviennent qu’une fois les ordres établis.
    targets = {"HBB": "MONDO:0011382", "PAH": "MONDO:0009861"}
    summary = {}
    for symbol, (base, result) in results.items():
        target = targets[symbol]
        if target not in base:
            summary[symbol] = abstention("cible hors des candidates")
            continue
        row = {k: v for k, v in result.items() if k != "ordre"}
        row["rang_initial"] = base.index(target) + 1
        if "ordre" in result:
            row["rang_final"] = result["ordre"].index(target) + 1
            row["gain"] = row["rang_initial"] - row["rang_final"]
        summary[symbol] = row
    return summary


if __name__ == "__main__":
    try:
        report = evaluate(replay())
    except (FileNotFoundError, InsufficientData):
        report = abstention("archives de développement indisponibles")
    print(json.dumps(report, ensure_ascii=False, indent=2))
