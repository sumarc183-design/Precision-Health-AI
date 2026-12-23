"""Passage local de l’objectif B. Aucun lancement à l’import ni en ligne de commande.

La réservation précède la lecture des cas. En cas d’interruption le dossier
reste en place pour inspection, sans rejeu automatique de la mesure.
"""

import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from src.collecte_objectif_b import fetch_case
from src.barriere_abstention import check_controls
from src.mesure_objectif_b import MIN_MEASURABLE, measure, retrieval_decision
from src.provenance_objectif_b import check_provenance

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "objectif-b"
DRAW = "tirage-120-graine-42.json"
DIGEST = "5a0ec78e4542db0ccea8a2a2d2df4d1ab4b49b3405849783555de18b6c3e1c52"
PLAN = ROOT / "docs" / "plans" / "PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md"
DRAW_SIZE = 120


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


def _unique_fields(items):
    fields = dict(items)
    if len(fields) != len(items):
        raise ValueError("Champ JSON dupliqué dans un fichier de contrôle ou de provenance.")
    return fields


def _read_evidence(digest):
    """Vérifie les identifiants déclarés sans consulter les cas scellés."""
    raw = (FOLDER / "provenance-objectif-b.json").read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Registre de provenance altéré.")
    rows = json.loads(raw, object_pairs_hook=_unique_fields)
    if not isinstance(rows, list):
        raise ValueError("Liste de provenance attendue.")
    if len(rows) > DRAW_SIZE:
        raise ValueError("Registre de provenance plus grand que le tirage prévu.")
    evidence = {}
    genes = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Entrée de provenance illisible.")
        key = row.get("gene"), row.get("variant")
        if any(not isinstance(value, str) or not value or value.strip() != value for value in key):
            raise ValueError("Identifiant de provenance absent ou ambigu.")
        if key in evidence:
            raise ValueError("Provenance dupliquée.")
        gene = key[0].casefold()
        if gene in genes:
            raise ValueError("Un seul variant par gène est permis dans le registre de provenance.")
        genes.add(gene)
        evidence[key] = row
    return evidence


def inspect_evidence(digest):
    """Résumé des déclarations seules. Aucun accès aux vérités ni au tirage."""
    return _summarize_evidence(_read_evidence(digest))


def ready_for_review(summary):
    return (summary.get("statut") == "revue manuelle requise"
            and summary.get("couples_declares", 0) >= MIN_MEASURABLE)


def _summarize_evidence(evidence):
    pairs = [({"gene": gene, "variant": variant}, {}) for gene, variant in evidence]
    audit = check_provenance(pairs, evidence.values())
    return {
        "statut": ("données insuffisantes" if not pairs or audit["lacunes"]
                   or audit["recouvrements"] else "revue manuelle requise"),
        "couples_declares": audit["effectif"],
        "couples_incomplets": len(audit["lacunes"]),
        "couples_avec_recouvrement": len({
            (row["gene"], row["variant"]) for row in audit["recouvrements"]
        }),
    }


def run_once(*, transport, sources, plan_sha256, evidence_sha256=None,
             panel_sha256=None, outputs_sha256=None):
    """Le plan approuvé et les licences restent à vérifier par le responsable.

    Le rapport reste descriptif tant que les preuves d’indépendance et les
    contrôles négatifs n’ont pas leur propre validation.
    """
    if _hash(PLAN) != plan_sha256:
        raise ValueError("Protocole modifié.")
    if not panel_sha256 or not outputs_sha256:
        raise ValueError("Deux empreintes de contrôle requises.")
    panel = (FOLDER / "panel-abstention.json").read_bytes()
    outputs = (FOLDER / "sorties-abstention.json").read_bytes()
    if sha256(panel).hexdigest() != panel_sha256 or sha256(outputs).hexdigest() != outputs_sha256:
        raise ValueError("Fichier de contrôle altéré.")
    controls = {
        "references": json.loads(panel, object_pairs_hook=_unique_fields),
        "rows": json.loads(outputs, object_pairs_hook=_unique_fields),
    }
    barrier = check_controls(**controls)
    if not barrier["valide"]:
        return {
            "decision": ("échec de la barrière d’abstention"
                         if barrier["fausses_pistes"] else "non mesurable"),
            "barriere": barrier,
            "passage_lance": False,
        }
    try:
        evidence = _read_evidence(evidence_sha256) if evidence_sha256 else {}
    except FileNotFoundError:
        evidence = {}
    summary = _summarize_evidence(evidence)
    if not ready_for_review(summary):
        return {"decision": "non mesurable", "statut": "données insuffisantes",
                "passage_lance": False, "barriere": barrier, "provenance": summary}
    for host in ("rest.ensembl.org", "api.platform.opentargets.org", "eutils.ncbi.nlm.nih.gov"):
        if not all(str(sources.get(host, {}).get(k) or "").strip() for k in ("version", "licence")):
            raise ValueError("Registre incomplet.")
    folder = FOLDER / "passage-unique-objectif-b"
    folder.mkdir(exist_ok=False)
    code = {p.name: _hash(p) for p in sorted((ROOT / "src").glob("*.py"))}
    _write(folder / "debut.json", {
        "plan": plan_sha256, "tirage": DIGEST, "code": code, "sources": sources,
        "provenance_sha256": evidence_sha256,
        "panel_sha256": panel_sha256, "sorties_sha256": outputs_sha256,
        "date": datetime.now(timezone.utc).isoformat(),
    })
    content = (FOLDER / DRAW).read_bytes()
    if sha256(content).hexdigest() != DIGEST:
        raise ValueError("Tirage altéré.")
    cases = json.loads(content)
    if len(cases) != DRAW_SIZE or len({c["gene"].casefold() for c in cases}) != DRAW_SIZE:
        raise ValueError("Tirage incomplet ou doublon.")
    if not set(controls["references"]) <= {c["variant"] for c in cases}:
        raise ValueError("Référence d'abstention absente du tirage.")
    if evidence_sha256 is not None:
        if _hash(FOLDER / "provenance-objectif-b.json") != evidence_sha256:
            raise ValueError("Registre de provenance modifié après réservation.")
        expected = {(c["gene"], c["variant"]) for c in cases}
        if not evidence.keys() <= expected:
            raise ValueError("Provenance étrangère au tirage.")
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
        retained = {(r["gene"], r["variant"]) for r in reports if not r.get("abstention")}
        result = measure(cases, reports, evidence=[
            row for key, row in evidence.items() if key in retained
        ])
        result["decision"] = retrieval_decision(result, controls=controls)
    result["barriere"] = barrier
    if _hash(PLAN) != plan_sha256 or code != {p.name: _hash(p) for p in sorted((ROOT / "src").glob("*.py"))}:
        raise RuntimeError("Code ou protocole modifié pendant le passage.")
    result_hash = _write(folder / "resultat.json", result)
    _write(folder / "fin.json", {"resultat": result_hash, "rapports": hashes})
    return result
