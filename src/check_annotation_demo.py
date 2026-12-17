"""Rejoue la jointure et la comparaison HbS sur les réponses archivées.

Les parcours synthétiques HbS et PAH partent tous deux d'une requête VEP
par région construite sur les coordonnées de leur VCF. Les requêtes par
identifiant rs334 et rs5030858 restent utilisées hors parcours synthétique.
"""

import argparse
import json
import sys
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path

if __package__:
    from .classement_moteurs_1_2 import InsufficientData as MissingCondition
    from .classement_moteurs_1_2 import clinvar_conditions
else:
    from classement_moteurs_1_2 import InsufficientData as MissingCondition
    from classement_moteurs_1_2 import clinvar_conditions

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
LOCUS_MANIFEST = (
    Path(__file__).resolve().parents[1] / "docs" / "sources" / "locus-non-prepare.json"
)


@dataclass(frozen=True)
class ReferenceAllele:
    case_id: str
    clinvar_id: str
    spdi: str
    chromosome: str
    transcript: str
    amino_acids: str
    protein_position: int
    contig_length: int
    disease_id: str
    hypothesis: str


HBS = ReferenceAllele(
    "hbs", "15333", "NC_000011.10:5227001:T:A", "11", "ENST00000335295", "E/V", 7,
    135086622, "MONDO_0011382",
    "Examiner le mécanisme reliant l'allèle HbS à la drépanocytose.",
)
PAH = ReferenceAllele(
    "pah", "577", "NC_000012.12:102840492:G:A", "12", "ENST00000553106", "R/W", 408,
    133275309, "MONDO_0009861",
    "Examiner les preuves reliant le variant PAH p.Arg408Trp à la phénylcétonurie.",
)
HBS_CLINVAR_SOURCE = (
    "clinvar-15333.json",
    "9c13cc426d011c201bd63d487b1bb4565dd167782a3902a235fb0a041bc608e0",
)
PAH_CLINVAR_SOURCE = (
    "clinvar-577.json",
    "a187393397c39801201711907dfad36744645bebe274712b22eb0253aa0f22ab",
)
SYNTHETIC_LAB_FILE = "annotation_synthetique_hbs_bio.json"
SYNTHETIC_VCF_HEADER = (
    "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIQUE"
)
BENIGN_CLASSES = {"benign", "likely benign", "benign/likely benign"}
PATHOGENIC_CLASSES = {"pathogenic", "likely pathogenic", "pathogenic/likely pathogenic"}


class InsufficientData(ValueError):
    """Une preuve ou une entrée requise manque. Réponse légitime, code 0."""


class UnknownCase(ValueError):
    """La demande nomme un cas qui n'existe pas. Erreur d'usage, code 2."""


class BrokenInstall(ValueError):
    """Une archive ou une déclaration nécessaire est absente. Code 1.

    Distinguée d'une lacune de preuve : une chaîne qui n'a pas pu lire ses
    sources ne sait pas qu'elle manque de preuves, elle ne sait rien. Rendre le
    code 0 laisserait un appelant traiter une installation cassée comme une
    réponse.
    """


def abstention(reason: str) -> dict[str, str]:
    """Abstention avec son motif : donnée manquante ou installation incomplète."""
    return {"statut": "données insuffisantes", "motif": reason}


def normalize_classification(label: str) -> str:
    return label.strip().casefold().replace("_", " ")


def valid_score(value: object) -> bool:
    """Score JSON dans [0, 1]. Les booléens ne sont pas des mesures."""
    return type(value) in (int, float) and 0 <= value <= 1


def has_prediction_score(prediction: object) -> bool:
    return isinstance(prediction, dict) and valid_score(prediction.get("am_pathogenicity"))


def vcf_variant_fields(allele: ReferenceAllele) -> tuple[str, ...]:
    _, interbase_position, reference, alternate = allele.spdi.split(":")
    return (allele.chromosome, str(int(interbase_position) + 1), ".", reference, alternate,
            ".", "PASS", ".")


def write_synthetic_vep_query(allele: ReferenceAllele = HBS) -> dict:
    """Crée les entrées fictives et prépare la requête VEP sans échantillon."""
    header = [
        "##fileformat=VCFv4.2",
        "##reference=GRCh38",
        f"##contig=<ID={allele.chromosome},length={allele.contig_length}>",
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
        SYNTHETIC_VCF_HEADER,
    ]
    DATA_DIR.mkdir(exist_ok=True)
    fields = vcf_variant_fields(allele)
    for suffix, genotype in (("", "0/1"), ("_incomplet", "./.")):
        record = "\t".join((*fields, "GT", genotype))
        (DATA_DIR / f"annotation_synthetique_{allele.case_id}{suffix}.vcf").write_text(
            "\n".join([*header, record]) + "\n", encoding="utf-8", newline="\n"
        )
    if allele == HBS:
        write_synthetic_lab()
    return {"variants": [" ".join(fields)]}


def write_synthetic_lab() -> None:
    lab = {
        "echantillon": "SYNTHETIQUE",
        "synthetique": True,
        "observation": "fraction HbS",
        "valeur": 40.0,
        "unite": "%",
        "version": "1",
    }
    (DATA_DIR / SYNTHETIC_LAB_FILE).write_text(
        json.dumps(lab, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )


def has_synthetic_call(vcf: Path, allele: ReferenceAllele) -> bool:
    if not vcf.is_file():
        return False
    lines = vcf.read_text(encoding="utf-8").splitlines()
    records = [tuple(line.split("\t")) for line in lines if not line.startswith("#")]
    return (
        "##reference=GRCh38" in lines
        and SYNTHETIC_VCF_HEADER in lines
        and records == [(*vcf_variant_fields(allele), "GT", "0/1")]
    )


def load_synthetic_lab(sample_id: str) -> dict | None:
    try:
        lab = json.loads((DATA_DIR / SYNTHETIC_LAB_FILE).read_bytes())
    except (FileNotFoundError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(lab, dict):
        return None
    value = lab.get("valeur")
    if (
        lab.get("echantillon") != sample_id
        or lab.get("synthetique") is not True
        or lab.get("observation") != "fraction HbS"
        or lab.get("unite") != "%"
        or lab.get("version") != "1"
        or type(value) not in (int, float)
        or not 0 <= value <= 100
    ):
        return None
    return lab


def load_verified_response(
    filename: str, expected_hash: str, canonical_hash: str | None = None
) -> object:
    content = (DATA_DIR / filename).read_bytes()
    observed_hash = sha256(content).hexdigest()
    if observed_hash == expected_hash:
        response = json.loads(content)
        if canonical_hash is not None:
            print(f"{filename} : empreinte brute SHA-256 vérifiée ({observed_hash}).", file=sys.stderr)
        return response
    if canonical_hash is not None:
        response = json.loads(content)
        canonical = json.dumps(
            response, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        if sha256(canonical).hexdigest() == canonical_hash:
            print(
                f"{filename} : empreinte normalisée SHA-256 vérifiée ({canonical_hash}), "
                f"empreinte brute différente ({observed_hash}).",
                file=sys.stderr,
            )
            return response
    raise ValueError(f"Empreinte incorrecte : {filename}")


def compare_variant_evidence(
    vep: list[dict], clinvar: dict | None, allele: ReferenceAllele
) -> dict:
    """Compare les sources pour un allèle et un transcrit de référence explicites."""
    insufficient = {"statut": "données insuffisantes"}
    if clinvar is None:
        return insufficient

    variant = clinvar.get("result", {}).get(allele.clinvar_id, {})
    accession = variant.get("accession_version")
    germline = variant.get("germline_classification", {})
    classification = germline.get("description")
    if not accession or not classification or not any(
        entry.get("canonical_spdi") == allele.spdi
        for entry in variant.get("variation_set", [])
    ):
        return insufficient

    _, interbase_position, reference, alternate = allele.spdi.split(":")
    position = int(interbase_position) + 1
    matches = [
        annotation["alphamissense"]
        for record in vep
        if record.get("assembly_name") == "GRCh38"
        and record.get("seq_region_name") == allele.chromosome
        and record.get("start") == record.get("end") == position
        and record.get("allele_string", "").split("/")[0] == reference
        for annotation in record.get("transcript_consequences", [])
        if annotation.get("transcript_id") == allele.transcript
        and annotation.get("variant_allele") == alternate
        and annotation.get("amino_acids") == allele.amino_acids
        and annotation.get("protein_start") == allele.protein_position
        and annotation.get("alphamissense")
    ]
    if len(matches) != 1:
        return insufficient

    prediction = matches[0]
    if not has_prediction_score(prediction) or not prediction.get("am_class"):
        return insufficient
    predicted_class = normalize_classification(prediction["am_class"])
    clinical_class = normalize_classification(classification)
    discordance = (
        predicted_class in BENIGN_CLASSES and clinical_class in PATHOGENIC_CLASSES
    ) or (
        predicted_class in PATHOGENIC_CLASSES and clinical_class in BENIGN_CLASSES
    )
    concordance = (
        predicted_class in BENIGN_CLASSES and clinical_class in BENIGN_CLASSES
    ) or (
        predicted_class in PATHOGENIC_CLASSES and clinical_class in PATHOGENIC_CLASSES
    )
    status = "preuves à examiner"
    if discordance:
        status = "discordance"
    elif concordance:
        status = "concordance de catégorie"
    try:
        conditions = clinvar_conditions(variant)
    except MissingCondition:
        conditions = []
    return {
        "statut": status,
        "spdi": allele.spdi,
        "alphamissense": prediction,
        "clinvar": {
            "accession": accession,
            "classification": classification,
            "statut_de_revue": germline.get("review_status"),
            "conditions": conditions,
        },
    }


def compare_hbs_evidence(vep: list[dict], clinvar: dict | None) -> dict:
    return compare_variant_evidence(vep, clinvar, HBS)


def document_associations(platform: dict) -> dict:
    """Vérifie les champs requis pour restituer des associations traçables."""
    data = platform.get("data") or {}
    version = (data.get("meta") or {}).get("dataVersion") or {}
    if not version.get("year") or not version.get("month"):
        raise InsufficientData("version Open Targets manquante.")

    associations = (data.get("target") or {}).get("associatedDiseases") or {}
    rows = associations.get("rows")
    if not rows:
        raise InsufficientData("aucune association à documenter.")
    for row in rows:
        disease = row.get("disease") or {}
        if not disease.get("id") or not disease.get("name") or not valid_score(row.get("score")):
            raise InsufficientData("association Open Targets incomplète.")
        sources = row.get("datasourceScores") or []
        if not sources or any(not item.get("id") or not valid_score(item.get("score")) for item in sources):
            raise InsufficientData("sources Open Targets incomplètes.")

    return {"version_opentargets": version, "associations_documentees": rows}


def build_hypothesis(variant: dict, associations: dict, allele: ReferenceAllele) -> dict:
    clinvar = variant.get("clinvar", {})
    association = next(
        (row for row in associations["associations_documentees"]
         if row["disease"]["id"] == allele.disease_id),
        None,
    )
    classification = normalize_classification(clinvar.get("classification") or "")
    if variant.get("spdi") != allele.spdi:
        return abstention("aucune preuve ClinVar pour l'allèle attendu.")
    if not clinvar.get("statut_de_revue"):
        return abstention("statut de revue ClinVar absent.")
    if classification not in PATHOGENIC_CLASSES:
        return abstention(
            f"classification ClinVar « {clinvar.get('classification')} » "
            "hors des classes pathogènes."
        )
    if not allele.disease_id:
        return abstention(
            "aucune maladie interrogeable déclarée dans ClinVar pour ce locus."
        )
    if association is None:
        return abstention(
            f"aucune association Open Targets pour {allele.disease_id}."
        )
    if allele.disease_id.replace("_", ":").upper() not in (clinvar.get("conditions") or []):
        return abstention(f"condition ClinVar non confirmée pour {allele.disease_id}.")

    return {
        "statut": "piste de recherche",
        "piste": allele.hypothesis,
        "allele": allele.spdi,
        "niveau_de_preuve": {
            "source": "ClinVar",
            "version": clinvar["accession"],
            "classification": clinvar["classification"],
            "statut_de_revue": clinvar["statut_de_revue"],
            "condition": allele.disease_id.replace("_", ":").upper(),
        },
        "prediction_alphamissense": {
            "source": "Ensembl VEP + AlphaMissense",
            "version_ensembl": "116",
            **variant["alphamissense"],
        },
        "comparaison_des_sources": variant["statut"],
        "contexte_gene_maladie": {
            "source": "Open Targets",
            "version": associations["version_opentargets"],
            **association,
        },
    }


ALLELE_FIELDS = ("clinvar_id", "spdi", "chromosome", "contig_length", "hypothese")
OPTIONAL_ALLELE_FIELDS = (
    "transcript", "amino_acids", "protein_position", "disease_id",
)
RESPONSE_KEYS = ("vep", "clinvar", "opentargets")


def load_locus(case_id: str, manifest: Path | None = None) -> tuple[ReferenceAllele, dict]:
    """Allèle et empreintes attendues d'un locus déclaré dans le manifeste.

    Le manifeste est versionné dans le dépôt : les empreintes des réponses
    restent vérifiables dans l'historique, alors que les réponses elles-mêmes
    restent sous `data/`, hors du dépôt. Un champ absent arrête le parcours
    avant tout appel, plutôt que de laisser passer un locus mal déclaré.
    """
    path = manifest or LOCUS_MANIFEST
    declared = json.loads(path.read_bytes())
    entry = (declared.get("loci") or {}).get(case_id)
    if entry is None:
        raise UnknownCase(f"locus {case_id} absent de {path.name}.")
    missing = [field for field in ALLELE_FIELDS if entry.get(field) in (None, "")]
    if missing:
        raise BrokenInstall(
            f"locus {case_id} : champs manquants dans {path.name} : {', '.join(missing)}."
        )
    responses = entry.get("reponses") or {}
    sources = {}
    for key in RESPONSE_KEYS:
        spec = responses.get(key)
        if not spec or not isinstance(spec, list) or len(spec) < 2:
            raise BrokenInstall(
                f"locus {case_id} : empreinte {key} absente de {path.name}."
            )
        sources[key] = tuple(spec)
    position = entry.get("protein_position") or 0
    allele = ReferenceAllele(
        case_id, entry["clinvar_id"], entry["spdi"], entry["chromosome"],
        entry.get("transcript") or "", entry.get("amino_acids") or "", int(position),
        int(entry["contig_length"]), entry.get("disease_id") or "", entry["hypothese"],
    )
    return allele, sources


def allele_annotations(vep: list[dict], allele: ReferenceAllele) -> list[dict]:
    """Annotations portant une prédiction AlphaMissense aux coordonnées de l'allèle."""
    _, interbase_position, reference, alternate = allele.spdi.split(":")
    position = int(interbase_position) + 1
    return [
        annotation
        for record in vep
        if record.get("assembly_name") == "GRCh38"
        and record.get("seq_region_name") == allele.chromosome
        and record.get("start") == record.get("end") == position
        and record.get("allele_string", "").split("/")[0] == reference
        for annotation in record.get("transcript_consequences", [])
        if annotation.get("variant_allele") == alternate
        and annotation.get("alphamissense")
    ]


def resolve_transcript(vep: list[dict], allele: ReferenceAllele) -> ReferenceAllele:
    """Complète un allèle sans transcrit déclaré par son annotation MANE Select.

    Règle A de la section 10 du protocole du locus non préparé. Un allèle dont
    le transcrit est déjà déclaré, comme HbS et PAH, est rendu inchangé : la
    règle ne s'applique qu'aux loci qu'on n'a pas préparés. MANE Select est une
    convention publique Ensembl/RefSeq, et non un choix fait sur ce locus.
    """
    if allele.transcript:
        return allele
    candidates = [
        annotation for annotation in allele_annotations(vep, allele)
        if annotation.get("mane_select")
    ]
    if not candidates:
        raise InsufficientData(
            "aucun transcrit MANE Select parmi les annotations AlphaMissense "
            f"de {allele.spdi}."
        )
    if len(candidates) > 1:
        raise InsufficientData(
            f"{len(candidates)} transcrits MANE Select concurrents pour "
            f"{allele.spdi} : aucun ne peut être retenu sans choisir."
        )
    annotation = candidates[0]
    missing = [
        field for field in ("transcript_id", "amino_acids", "protein_start")
        if annotation.get(field) in (None, "")
    ]
    if missing:
        raise InsufficientData(
            f"annotation MANE Select incomplète pour {allele.spdi} : "
            f"{', '.join(missing)}."
        )
    return replace(
        allele,
        transcript=annotation["transcript_id"],
        amino_acids=annotation["amino_acids"],
        protein_position=int(annotation["protein_start"]),
    )


def scored_annotations(vep: list[dict]) -> list[dict]:
    """Conséquences portant une prédiction AlphaMissense."""
    annotations = [
        transcript
        for record in vep
        for transcript in record.get("transcript_consequences", [])
        if transcript.get("alphamissense") is not None
    ]
    # Ne pas masquer un second gène en filtrant une prédiction mal formée.
    if any(not has_prediction_score(item["alphamissense"]) for item in annotations):
        raise InsufficientData("score AlphaMissense absent ou invalide.")
    return annotations


def unique_gene(annotations: list[dict]) -> str:
    """Identifiant du gène unique désigné par ces annotations."""
    if not annotations:
        raise InsufficientData(
            "aucune annotation ne porte de prédiction AlphaMissense pour cet allèle."
        )
    genes = {transcript.get("gene_id") for transcript in annotations}
    if len(genes) != 1 or not next(iter(genes)):
        raise InsufficientData(
            f"les annotations avec score désignent {len(genes)} gènes, "
            "la chaîne en exige un seul."
        )
    return next(iter(genes))


def verify_target(gene_id: str, platform: dict) -> tuple[dict, dict]:
    """Cible Open Targets et ses associations, après contrôle des champs."""
    target = (platform.get("data") or {}).get("target") or {}
    if not target.get("id") or not target.get("approvedSymbol"):
        raise InsufficientData("cible Open Targets incomplète.")
    if gene_id != target["id"]:
        raise ValueError("Les annotations et la cible ne partagent pas un gène unique.")
    associations = target.get("associatedDiseases") or {}
    if associations.get("count") is None or associations.get("rows") is None:
        raise InsufficientData("liste des associations Open Targets incomplète.")
    return target, associations


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--target-query", action="store_true")
    actions.add_argument("--vep-query", action="store_true")
    actions.add_argument("--pah-evidence", action="store_true")
    actions.add_argument("--hypothesis", choices=("complet", "incomplet"))
    cases = parser.add_mutually_exclusive_group()
    cases.add_argument("--synthetic", action="store_true")
    cases.add_argument("--pah", action="store_true")
    cases.add_argument("--locus", metavar="CAS",
                       help="Un locus déclaré dans docs/sources/locus-non-prepare.json.")
    parser.add_argument("--source-scores", action="store_true")
    parser.add_argument("--include-synthetic-lab", action="store_true")
    args = parser.parse_args(argv)
    sources: dict = {}
    try:
        allele, sources = (
            load_locus(args.locus) if args.locus else (PAH if args.pah else HBS, {})
        )
    except UnknownCase as error:
        print(f"Cas inconnu : {error}", file=sys.stderr)
        raise SystemExit(2) from error
    except BrokenInstall as error:
        raise SystemExit(f"Installation incomplète : {error}") from error
    except InsufficientData as error:
        print(json.dumps(abstention(str(error)), ensure_ascii=False))
        return
    except FileNotFoundError as error:
        raise SystemExit(
            f"Installation incomplète : manifeste {LOCUS_MANIFEST.name} absent."
        ) from error
    if args.include_synthetic_lab and not args.hypothesis:
        parser.error("--include-synthetic-lab exige --hypothesis")
    if args.include_synthetic_lab and allele != HBS:
        parser.error("--include-synthetic-lab utilise uniquement le cas synthétique HbS")
    source_scores = (
        args.source_scores or args.pah or bool(args.hypothesis) or bool(args.locus)
    )
    try:
        if args.vep_query:
            print(json.dumps(write_synthetic_vep_query(allele)))
            return
        if args.hypothesis:
            suffix = "_incomplet" if args.hypothesis == "incomplet" else ""
            vcf = DATA_DIR / f"annotation_synthetique_{allele.case_id}{suffix}.vcf"
            if not vcf.is_file():
                raise FileNotFoundError(2, "VCF synthétique absent", vcf.name)
            if not has_synthetic_call(vcf, allele):
                raise InsufficientData("génotype synthétique manquant ou non reconnu.")
            lab = None
            if args.include_synthetic_lab:
                lab = load_synthetic_lab(SYNTHETIC_VCF_HEADER.split("\t")[-1])
                if lab is None:
                    raise InsufficientData("observation biologique synthétique manquante ou non appariée.")
        if args.locus:
            vep = load_verified_response(*sources["vep"])
            allele = resolve_transcript(vep, allele)
        elif args.pah and args.hypothesis:
            vep = load_verified_response(
                "ensembl116-pah-synthetique.json",
                "3ee6658751cc46b7e0862e3a1fe4661f5d3cca4904ac2b6adaa87c2337604740",
                "2118bf30036a8e01b2557722dc490fe1e48d6f612de2382f83c3d35169d09347",
            )
        elif args.pah_evidence or args.pah:
            vep = load_verified_response(
                "ensembl116-rs5030858.json",
                "cbd3d1d26e893028c1b3f882eb57585f480114ea52353b3eb8f0a0b6638078ae",
                "69c0439c1662b75c6683cc15700e99e5e2e4b8327f8a99d46a4f99f0c23fd95e",
            )
        elif args.synthetic or args.hypothesis:
            vep = load_verified_response(
                "ensembl116-hbs-synthetique.json",
                "8c2717e7cc1aa8eabc5c091042af1c33e2ffe7d2f5a637222241a6546de59d10",
                "7ff04b2e043baef3f90cba122653561aa2943602b3cb27bdc18c2028a7d1e1f8",
            )
        else:
            vep = load_verified_response(
                "ensembl116-rs334.json",
                "f40aab25ac6ac2bec47f649a8d77bd219968c4e7f7db5da6c1806c24794d5ab0",
                "eca5fad061aa38e280f2733472f7bbbff707515c761b888ecc8dca846437ae67",
            )
        if args.pah_evidence:
            clinvar = load_verified_response(*PAH_CLINVAR_SOURCE)
            print(json.dumps(compare_variant_evidence(vep, clinvar, PAH), ensure_ascii=False))
            return
        annotations = scored_annotations(vep)
        gene_id = unique_gene(annotations)
        if args.target_query:
            metadata = "meta { dataVersion { year month iteration } } " if source_scores else ""
            sources = " datasourceScores { id score }" if source_scores else ""
            print(json.dumps({
                "query": (
                    f"query Target($id: String!) {{ {metadata}target(ensemblId: $id) {{ "
                    "id approvedSymbol associatedDiseases(page: {index: 0, size: 3}) "
                    f"{{ count rows {{ score disease {{ id name }}{sources} }} }} }} }}"
                ),
                "variables": {"id": gene_id},
            }))
            return

        if args.locus:
            platform = load_verified_response(*sources["opentargets"])
        elif args.pah:
            platform = load_verified_response(
                "opentargets-pah-source-scores.json",
                "afadf0d69644f4a266b454115459e40e01657ccfdc205d1e34d5bc44466c433a",
            )
        elif source_scores:
            platform = load_verified_response(
                "opentargets-hbb-source-scores.json",
                "3338d575605a36c80a8266907f803cdd4a4fe3f4287c64af166e0f11f8a8798a",
            )
        else:
            platform = load_verified_response(
                "opentargets2609-hbb.json",
                "306f8d30fd1705d5413b10a1b70b49589a9bdf06c86c0406ed5d500395a8332e",
            )
        target, associations = verify_target(gene_id, platform)
        clinvar_source = sources["clinvar"] if args.locus else (
            PAH_CLINVAR_SOURCE if args.pah else HBS_CLINVAR_SOURCE
        )
        try:
            clinvar = load_verified_response(*clinvar_source)
        except FileNotFoundError:
            if args.hypothesis:
                raise
            clinvar = None
        variant_evidence = compare_variant_evidence(vep, clinvar, allele)
        association_evidence = document_associations(platform) if source_scores else {}
        if args.hypothesis:
            hypothesis = build_hypothesis(variant_evidence, association_evidence, allele)
            if lab is not None and hypothesis["statut"] == "piste de recherche":
                hypothesis["contexte_biologique_synthetique"] = lab
            if hypothesis["statut"] == "données insuffisantes":
                raise InsufficientData(hypothesis["motif"])
            print(json.dumps(hypothesis, ensure_ascii=False))
            return
    except InsufficientData as error:
        print(json.dumps(abstention(str(error)), ensure_ascii=False))
        return
    except FileNotFoundError as error:
        name = Path(error.filename).name if error.filename else "inconnu"
        raise SystemExit(
            f"Installation incomplète : fichier {name} absent de data/."
        ) from error
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Jointure non vérifiée : {error}") from error

    print(json.dumps({
        "gene": target["approvedSymbol"],
        "ensembl_id": target["id"],
        "annotations_avec_score": len(annotations),
        "associations_annoncees": associations["count"],
        "associations_dans_la_reponse": len(associations["rows"]),
        f"preuves_{allele.case_id}": variant_evidence,
        **association_evidence,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
