"""Passage local de l’objectif B. Aucun lancement à l’import ni en ligne de commande.

La réservation précède la lecture des cas. En cas d’interruption le dossier
reste en place pour inspection, sans rejeu automatique de la mesure.
"""

import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from src.collecte_objectif_b import fetch_case
from src.mesure_objectif_b import measure, retrieval_decision

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "objectif-b"
DRAW = "tirage-120-graine-42.json"
DIGEST = "5a0ec78e4542db0ccea8a2a2d2df4d1ab4b49b3405849783555de18b6c3e1c52"
PLAN = ROOT / "docs" / "plans" / "PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md"


def _write(path, item):
    raw = json.dumps(item, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return sha256(raw).hexdigest()


def _hash(path):
    return sha256(path.read_bytes()).hexdigest()


def _capture(folder, transport, sources):
    """Le transport fournit les octets. L’inscription précède leur décodage."""
    counter = 0

    def request(url, body=None):
        nonlocal counter
        source = sources.get(url.split("/")[2])
        if not source or not all(str(source.get(k) or "").strip() for k in ("version", "licence")):
            raise RuntimeError("Source non enregistrée.")
        counter += 1
        stem = folder / f"reponse-{counter:04d}"
        raw = transport(url, body)
        try:
            with stem.with_suffix(".bin").open("xb") as stream:
                stream.write(raw)
            digest = sha256(raw).hexdigest()
            _write(stem.with_suffix(".json"), {
                "url": url, "requete": body, "source": source, "sha256": digest,
                "date": datetime.now(timezone.utc).isoformat(),
            })
            if _hash(stem.with_suffix(".bin")) != digest:
                raise RuntimeError("Archive altérée avant lecture.")
        except OSError as exc:
            raise RuntimeError("Écriture de l’archive impossible.") from exc
        return raw

    return request


def run_once(*, transport, sources, plan_sha256):
    """Le plan approuvé et les licences restent à vérifier par le responsable.

    Le rapport reste descriptif tant que les preuves d’indépendance et les
    contrôles négatifs n’ont pas leur propre validation.
    """
    if _hash(PLAN) != plan_sha256:
        raise ValueError("Protocole modifié.")
    for host in ("rest.ensembl.org", "api.platform.opentargets.org", "eutils.ncbi.nlm.nih.gov"):
        if not all(str(sources.get(host, {}).get(k) or "").strip() for k in ("version", "licence")):
            raise ValueError("Registre incomplet.")
    folder = FOLDER / "passage-unique-objectif-b"
    folder.mkdir(exist_ok=False)
    code = {p.name: _hash(p) for p in sorted((ROOT / "src").glob("*.py"))}
    _write(folder / "debut.json", {
        "plan": plan_sha256, "tirage": DIGEST, "code": code, "sources": sources,
        "date": datetime.now(timezone.utc).isoformat(),
    })
    content = (FOLDER / DRAW).read_bytes()
    if sha256(content).hexdigest() != DIGEST:
        raise ValueError("Tirage altéré.")
    cases = json.loads(content)
    if len(cases) != 120 or len({c["gene"] for c in cases}) != 120:
        raise ValueError("Tirage incomplet ou doublon.")
    request = _capture(folder, transport, sources)
    reports = []
    hashes = []
    for index, case in enumerate(cases):
        # La collecte ne reçoit jamais la vérité ni la liste des maladies.
        inputs = {k: case[k] for k in ("gene", "variant", "change", "dbsnp")}
        report = fetch_case(inputs, request=request)
        hashes.append(_write(folder / f"cas-{index:03d}.json", report))
        reports.append(report)
    failures = sum(bool(r.get("echec_technique")) for r in reports)
    available = sum(not r.get("abstention") for r in reports)
    if failures > 5 or available < 2:
        result = {"decision": "non mesurable", "echecs_recuperation": failures,
                  "cas_tires": len(cases), "cas_mesurables": available,
                  "abstentions": len(cases) - available}
    else:
        result = measure(cases, reports)
        result["decision"] = retrieval_decision(result)
    if _hash(PLAN) != plan_sha256 or code != {p.name: _hash(p) for p in sorted((ROOT / "src").glob("*.py"))}:
        raise RuntimeError("Code ou protocole modifié pendant le passage.")
    result_hash = _write(folder / "resultat.json", result)
    _write(folder / "fin.json", {"resultat": result_hash, "rapports": hashes})
    return result
