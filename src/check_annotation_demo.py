"""Rejoue la jointure et la comparaison HbS sur les réponses archivées."""

import json
from hashlib import sha256
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_verified_response(filename: str, expected_hash: str) -> object:
    content = (DATA_DIR / filename).read_bytes()
    if sha256(content).hexdigest() != expected_hash:
        raise ValueError(f"Empreinte incorrecte : {filename}")
    return json.loads(content)


def compare_hbs_evidence(vep: list[dict], clinvar: dict | None) -> dict:
    """Compare uniquement l'allèle HbS attendu dans ce cas de développement."""
    insufficient = {"statut": "données insuffisantes"}
    if clinvar is None:
        return insufficient

    variant = clinvar.get("result", {}).get("15333", {})
    classification = variant.get("germline_classification", {}).get("description")
    expected_spdi = "NC_000011.10:5227001:T:A"
    if not classification or not any(
        entry.get("canonical_spdi") == expected_spdi
        for entry in variant.get("variation_set", [])
    ):
        return insufficient

    matches = [
        annotation["alphamissense"]
        for record in vep
        if record.get("assembly_name") == "GRCh38"
        and record.get("seq_region_name") == "11"
        and record.get("start") == record.get("end") == 5227002
        and record.get("allele_string", "").split("/")[0] == "T"
        for annotation in record.get("transcript_consequences", [])
        if annotation.get("transcript_id") == "ENST00000335295"
        and annotation.get("variant_allele") == "A"
        and annotation.get("amino_acids") == "E/V"
        and annotation.get("protein_start") == 7
        and annotation.get("alphamissense")
    ]
    if len(matches) != 1:
        return insufficient

    prediction = matches[0]
    if "am_pathogenicity" not in prediction or not prediction.get("am_class"):
        return insufficient
    discordance = (
        prediction.get("am_class") == "likely_benign" and classification == "Pathogenic"
    )
    return {
        "statut": "discordance" if discordance else "preuves à examiner",
        "spdi": expected_spdi,
        "alphamissense": prediction,
        "clinvar": {
            "accession": variant["accession_version"],
            "classification": classification,
        },
    }


def main() -> None:
    try:
        vep = load_verified_response(
            "ensembl116-rs334.json",
            "f40aab25ac6ac2bec47f649a8d77bd219968c4e7f7db5da6c1806c24794d5ab0",
        )
        platform = load_verified_response(
            "opentargets2609-hbb.json",
            "306f8d30fd1705d5413b10a1b70b49589a9bdf06c86c0406ed5d500395a8332e",
        )
        annotations = [
            transcript
            for record in vep
            for transcript in record.get("transcript_consequences", [])
            if transcript.get("alphamissense") is not None
        ]
        target = platform["data"]["target"]
        if {transcript["gene_id"] for transcript in annotations} != {target["id"]}:
            raise ValueError("Les annotations et la cible ne partagent pas un gène unique.")
        associations = target["associatedDiseases"]
        try:
            clinvar = load_verified_response(
                "clinvar-15333.json",
                "9c13cc426d011c201bd63d487b1bb4565dd167782a3902a235fb0a041bc608e0",
            )
        except FileNotFoundError:
            clinvar = None
        hbs_evidence = compare_hbs_evidence(vep, clinvar)
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Jointure non vérifiée : {error}") from error

    print(json.dumps({
        "gene": target["approvedSymbol"],
        "ensembl_id": target["id"],
        "annotations_avec_score": len(annotations),
        "associations_annoncees": associations["count"],
        "associations_dans_la_reponse": len(associations["rows"]),
        "preuves_hbs": hbs_evidence,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
