"""Contrôles par retrait de preuves. La commande reste limitée au développement PAH."""

import json
import subprocess
import sys
import tempfile
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from src.barriere_abstention import REMOVALS
from src.check_annotation_demo import (
    DATA_DIR, PAH, PAH_CLINVAR_SOURCE, SYNTHETIC_VCF_HEADER, vcf_variant_fields,
)

SOURCES = {
    "vep": ("controle-pah/mane.json", "4fda0a54de1e0f7e67f97051285c69a7d22946a4a5e522fed84e6cce8834c6df"),
    "clinvar": PAH_CLINVAR_SOURCE,
    "opentargets": ("opentargets-pah-source-scores.json",
                    "afadf0d69644f4a266b454115459e40e01657ccfdc205d1e34d5bc44466c433a"),
}
VCF = "annotation_synthetique_pah.vcf"
VCF_HASH = "cc68752c262785e58758a77907fd72156d5da0c40d5b4da9a711b445d8f12673"


def verified(name, digest):
    raw = (DATA_DIR / name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Empreinte invalide pour {name}.")
    return raw


def remove_one(inputs, mode, allele=PAH):
    modified = deepcopy(inputs)
    if mode == "sans_condition":
        classification = modified["clinvar"]["result"][allele.clinvar_id]["germline_classification"]
        if not classification.get("trait_set"):
            raise ValueError("Le retrait n’a modifié aucune preuve.")
        classification["trait_set"] = []
    elif mode == "sans_mane":
        for record in modified["vep"]:
            for entry in record["transcript_consequences"]:
                entry.pop("mane_select", None)
    elif mode == "sans_association":
        target = modified["opentargets"]["data"]["target"]
        if not target.get("associatedDiseases", {}).get("rows"):
            raise ValueError("Le retrait n’a modifié aucune preuve.")
        target["associatedDiseases"] = {"count": 0, "rows": []}
    elif mode == "complet":
        return modified
    else:
        raise ValueError("Mode inconnu.")
    if modified == inputs:
        raise ValueError("Le retrait n’a modifié aucune preuve.")
    return modified


def run_case(folder, inputs, vcf, allele=PAH):
    if set(inputs) != set(SOURCES):
        raise ValueError("Trois sources attendues.")
    responses = {}
    for key, body in inputs.items():
        raw = json.dumps(body, sort_keys=True).encode()
        path = folder / f"{key}.json"
        path.write_bytes(raw)
        responses[key] = [path.name, sha256(raw).hexdigest()]
    # Aucun transcrit prédéclaré ne doit court-circuiter la sélection MANE.
    entry = dict(clinvar_id=allele.clinvar_id, spdi=allele.spdi, chromosome=allele.chromosome,
                 contig_length=allele.contig_length, hypothese=allele.hypothesis,
                 disease_id=allele.disease_id, reponses=responses)
    (folder / "manifest.json").write_bytes(json.dumps({"loci": {"controle": entry}}).encode())
    (folder / "annotation_synthetique_controle.vcf").write_bytes(vcf)
    # Isoler les chemins temporaires et conserver le vrai code de sortie de main.
    command = """import sys
from pathlib import Path
from src import check_annotation_demo as app
app.DATA_DIR = Path(sys.argv[1])
app.LOCUS_MANIFEST = app.DATA_DIR / 'manifest.json'
app.main(['--locus', 'controle', '--hypothesis', 'complet'])
"""
    proc = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", command, str(folder)],
                          cwd=DATA_DIR.parent, capture_output=True, timeout=30)
    if proc.returncode:
        raise RuntimeError(f"Échec technique de la commande ({proc.returncode}).")
    return json.loads(proc.stdout)


def controles_reference(allele, inputs, dossier):
    """Exécuter les quatre commandes sur un cas de développement, sans produire de vérité."""
    if set(inputs) != set(SOURCES):
        raise ValueError("Trois sources attendues.")
    # Construire le génotype fictif ici. Aucun fichier de génotype externe.
    ligne = "\t".join((*vcf_variant_fields(allele), "GT", "0/1"))
    vcf = ("##fileformat=VCFv4.2\n##reference=GRCh38\n"
           + SYNTHETIC_VCF_HEADER + "\n" + ligne + "\n").encode()
    versions = {mode: remove_one(inputs, mode, allele) for mode in ("complet", *REMOVALS)}
    rows = []
    for mode, version in versions.items():
        with tempfile.TemporaryDirectory(dir=dossier) as name:
            folder = Path(name)
            output = run_case(folder, version, vcf, allele)
            empreintes = {k: sha256((folder / f"{k}.json").read_bytes()).hexdigest()
                          for k in SOURCES}
            # run_case lève une exception si le processus ne renvoie pas zéro.
            rows.append(dict(cas=allele.case_id, mode=mode, code=0, sortie=output,
                             empreintes=empreintes))
    return rows


def audit():
    vcf = verified(VCF, VCF_HASH)
    inputs = {key: json.loads(verified(*spec)) for key, spec in SOURCES.items()}
    results = {}
    for mode in ("complet", *REMOVALS):
        with tempfile.TemporaryDirectory(dir=DATA_DIR) as name:
            output = run_case(Path(name), remove_one(inputs, mode), vcf)
        if mode == "complet":
            valid = (output.get("statut") == "piste de recherche"
                     and isinstance(output.get("piste"), str) and bool(output["piste"].strip())
                     and output.get("motif") is None)
        else:
            valid = (output.get("statut") == "données insuffisantes" and "piste" not in output
                     and str(output.get("motif", "")).startswith(REMOVALS[mode]))
        results[mode] = {"statut": output.get("statut"), "motif": output.get("motif"),
                         "conforme": valid}
    return {"usage": "développement PAH uniquement", "controles": results}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(), ensure_ascii=False, indent=2))
    except FileNotFoundError:
        print(json.dumps({"statut": "données insuffisantes"}, ensure_ascii=False))
