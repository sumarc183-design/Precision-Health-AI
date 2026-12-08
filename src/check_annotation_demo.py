"""Rejoue la jointure de développement sur les deux réponses archivées."""

import json
from hashlib import sha256
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_verified_response(filename: str, expected_hash: str) -> object:
    content = (DATA_DIR / filename).read_bytes()
    if sha256(content).hexdigest() != expected_hash:
        raise ValueError(f"Empreinte incorrecte : {filename}")
    return json.loads(content)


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
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Jointure non vérifiée : {error}") from error

    print(json.dumps({
        "gene": target["approvedSymbol"],
        "ensembl_id": target["id"],
        "annotations_avec_score": len(annotations),
        "associations_annoncees": associations["count"],
        "associations_dans_la_reponse": len(associations["rows"]),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
