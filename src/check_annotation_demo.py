"""Rejoue la jointure et la comparaison HbS sur les réponses archivées."""

import argparse
import json
from hashlib import sha256
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def write_synthetic_vep_query() -> dict:
    """Crée un VCF fictif et prépare une requête sans colonnes d'échantillon."""
    variant_fields = ("11", "5227002", ".", "T", "A", ".", "PASS", ".")
    vcf = [
        "##fileformat=VCFv4.2",
        "##reference=GRCh38",
        "##contig=<ID=11,length=135086622>",
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIQUE",
        "\t".join((*variant_fields, "GT", "0/1")),
    ]
    DATA_DIR.mkdir(exist_ok=True)
    (DATA_DIR / "annotation_synthetique_hbs.vcf").write_text(
        "\n".join(vcf) + "\n", encoding="utf-8", newline="\n"
    )
    return {"variants": [" ".join(variant_fields)]}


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
    accession = variant.get("accession_version")
    classification = variant.get("germline_classification", {}).get("description")
    expected_spdi = "NC_000011.10:5227001:T:A"
    if not accession or not classification or not any(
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
    benign = {"benign", "likely benign", "benign/likely benign"}
    pathogenic = {"pathogenic", "likely pathogenic", "pathogenic/likely pathogenic"}
    predicted_class = prediction["am_class"].strip().casefold().replace("_", " ")
    clinical_class = classification.strip().casefold().replace("_", " ")
    discordance = (
        predicted_class in benign and clinical_class in pathogenic
    ) or (
        predicted_class in pathogenic and clinical_class in benign
    )
    return {
        "statut": "discordance" if discordance else "preuves à examiner",
        "spdi": expected_spdi,
        "alphamissense": prediction,
        "clinvar": {
            "accession": accession,
            "classification": classification,
        },
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--target-query", action="store_true")
    actions.add_argument("--vep-query", action="store_true")
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--source-scores", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.vep_query:
            print(json.dumps(write_synthetic_vep_query()))
            return

        if args.synthetic:
            vep = load_verified_response(
                "ensembl116-hbs-synthetique.json",
                "8c2717e7cc1aa8eabc5c091042af1c33e2ffe7d2f5a637222241a6546de59d10",
            )
        else:
            vep = load_verified_response(
                "ensembl116-rs334.json",
                "f40aab25ac6ac2bec47f649a8d77bd219968c4e7f7db5da6c1806c24794d5ab0",
            )
        annotations = [
            transcript
            for record in vep
            for transcript in record.get("transcript_consequences", [])
            if transcript.get("alphamissense") is not None
        ]
        genes = {transcript.get("gene_id") for transcript in annotations}
        if len(genes) != 1 or not next(iter(genes)):
            raise ValueError("Les annotations ne désignent pas un gène unique.")
        gene_id = next(iter(genes))
        if args.target_query:
            metadata = "meta { dataVersion { year month iteration } } " if args.source_scores else ""
            sources = " datasourceScores { id score }" if args.source_scores else ""
            print(json.dumps({
                "query": (
                    f"query Target($id: String!) {{ {metadata}target(ensemblId: $id) {{ "
                    "id approvedSymbol associatedDiseases(page: {index: 0, size: 3}) "
                    f"{{ count rows {{ score disease {{ id name }}{sources} }} }} }} }}"
                ),
                "variables": {"id": gene_id},
            }))
            return

        if args.source_scores:
            platform = load_verified_response(
                "opentargets-hbb-source-scores.json",
                "3338d575605a36c80a8266907f803cdd4a4fe3f4287c64af166e0f11f8a8798a",
            )
        else:
            platform = load_verified_response(
                "opentargets2609-hbb-synthetique.json" if args.synthetic else "opentargets2609-hbb.json",
                "306f8d30fd1705d5413b10a1b70b49589a9bdf06c86c0406ed5d500395a8332e",
            )
        target = platform["data"]["target"]
        if gene_id != target["id"]:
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
        association_evidence = {}
        if args.source_scores:
            version = platform["data"]["meta"]["dataVersion"]
            rows = associations["rows"]
            if not rows or any(not row.get("datasourceScores") for row in rows):
                raise ValueError("Sources Open Targets absentes des associations affichées.")
            association_evidence = {
                "version_opentargets": version,
                "associations_documentees": rows,
            }
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Jointure non vérifiée : {error}") from error

    print(json.dumps({
        "gene": target["approvedSymbol"],
        "ensembl_id": target["id"],
        "annotations_avec_score": len(annotations),
        "associations_annoncees": associations["count"],
        "associations_dans_la_reponse": len(associations["rows"]),
        "preuves_hbs": hbs_evidence,
        **association_evidence,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
