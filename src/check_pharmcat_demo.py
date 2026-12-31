"""Vérifie les résultats du matcher PharmCAT sur les VCF synthétiques."""

import argparse
import json
import re
from hashlib import sha256

from src.prepare_pharmcat_demo import DATA_DIR, SECOND_GENE, TARGET_GENE, VARIANT_LOCUS

CLINPGX_FILENAME = "clinpgx-PA166157267.json"
CLINPGX_SHA256 = "ce22592b8f837c8413964901bf6cf4f6ba1ca74ae847975d5d0d5ad9621bb5a8"
CASES = (
    "appele", "manquant", "variant", "multigene_partiel", "multigene_intermediaire",
    "multigene", "multigene_phase_opposee", "multigene_non_phase",
)


def check_clinpgx_variant(response: dict) -> None:
    """Vérifie le même locus et les mêmes allèles sur l'assemblage du panneau."""
    variant = response["data"]
    chrom, position, rsid, reference, alternate = VARIANT_LOCUS
    if (
        variant.get("id") != "PA166157267"
        or variant.get("version") != 7
        or variant.get("symbol") != rsid
        or not any(gene.get("symbol") == TARGET_GENE for gene in variant.get("relatedGenes", []))
    ):
        raise ValueError("Identité, version ou gène ClinPGx inattendu.")
    if not any(
        location.get("assembly") == "GRCh38"
        and location.get("begin") == location.get("end") == int(position)
        and location.get("sequence", {}).get("name") == f"[GRCh38]{chrom}"
        and location.get("referenceAllele") == reference
        and alternate in location.get("variantAlleles", [])
        for location in variant.get("locations", [])
    ):
        raise ValueError("Allèle ClinPGx GRCh38 incompatible avec le panneau.")


def check_contrast(called: dict, missing: dict, variant: dict) -> None:
    for output, expected in ((called, "*1/*1"), (variant, "*1/*3")):
        require_call(output, TARGET_GENE, expected)

    missing_gene = target_result(missing)
    if missing_gene["diplotypes"] or not missing_gene["matchData"]["missingPositions"]:
        raise ValueError(f"{TARGET_GENE} : abstention non démontrée dans le cas manquant.")


def require_call(output: dict, gene_symbol: str, expected: str) -> None:
    gene = target_result(output, gene_symbol)
    match = gene["matchData"]
    if match["missingPositions"] != [] or match.get("missingRequiredPositions", []) != []:
        raise ValueError(f"{gene_symbol} : positions manquantes pour {expected}.")
    if [call["name"] for call in gene["diplotypes"]] != [expected]:
        raise ValueError(f"{gene_symbol} : diplotype attendu {expected}.")


def check_multigene(partial: dict, intermediate: dict, complete: dict) -> None:
    for output in (partial, intermediate, complete):
        require_call(output, TARGET_GENE, "*1/*3")
    require_call(complete, SECOND_GENE, "*2/*38")
    for output in (partial, intermediate):
        incomplete_gene = target_result(output, SECOND_GENE)
        if incomplete_gene["diplotypes"] or incomplete_gene["matchData"]["missingPositions"]:
            raise ValueError(f"{SECOND_GENE} : contraste partiel ou intermédiaire non démontré.")


def check_phase(opposite: dict, unphased: dict) -> None:
    for output in (opposite, unphased):
        require_call(output, TARGET_GENE, "*1/*3")
    require_call(unphased, SECOND_GENE, "*2/*38")
    opposite_gene = target_result(opposite, SECOND_GENE)
    if (
        opposite_gene["diplotypes"]
        or opposite_gene["matchData"]["missingPositions"]
        or opposite_gene["matchData"]["effectivelyPhased"] is not True
    ):
        raise ValueError(f"{SECOND_GENE} : abstention en phase opposée non démontrée.")
    if target_result(unphased, SECOND_GENE)["matchData"]["effectivelyPhased"] is not False:
        raise ValueError(f"{SECOND_GENE} : le cas non phasé est déclaré phasé.")


def gene_result(output: dict, gene_symbol: str) -> dict:
    """Appel documenté d'un gène, ou « données insuffisantes » avec un motif.

    Le motif reprend ce que PharmCAT signale, sans rien inférer. « Cause non
    fournie » est réservé aux sorties où le matcher ne renvoie ni diplotype,
    ni position manquante, ni position requise manquante, ni haplotype non
    appelable, ni avertissement. Les champs sont exigés : leur absence est un
    résultat incomplet, pas une sortie muette. Aucune sortie n'est une
    recommandation, une dose ou un diagnostic.
    """
    try:
        gene = target_result(output, gene_symbol)
        match = gene["matchData"]
        calls = gene["diplotypes"]
        missing = match["missingPositions"]
        required = match["missingRequiredPositions"]
        uncallable = gene["uncallableHaplotypes"]
        warnings = gene["warnings"]
        if not all(isinstance(v, list) for v in (calls, missing, required, warnings)):
            raise ValueError
        if uncallable is not None and not isinstance(uncallable, list):
            raise ValueError
        phase = match.get("effectivelyPhased")
        if phase is not None and not isinstance(phase, bool):
            raise ValueError
        # Format des deux gènes CYP du panneau synthétique.
        names = [call["name"] for call in calls]
        pattern = r"FICTIF-[0-9]+" if gene_symbol == "DEMO" else r"\*[0-9]+[A-Za-z]*/\*[0-9]+[A-Za-z]*"
        if any(not isinstance(name, str) or not re.fullmatch(pattern, name) for name in names):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        reason = "résultat PharmCAT absent, dupliqué ou incomplet"
    else:
        if missing:
            reason = "positions manquantes dans le VCF"
        elif required:
            reason = "positions requises manquantes signalées par PharmCAT"
        elif not calls:
            if uncallable:
                reason = "aucun appel ; PharmCAT déclare des haplotypes non appelables"
            elif warnings:
                reason = "aucun appel ; PharmCAT a émis un avertissement"
            else:
                reason = "aucun appel renvoyé par PharmCAT, cause non fournie"
        elif len(calls) > 1:
            reason = "plusieurs diplotypes possibles"
        else:
            return {
                "statut": "appel documenté", "gene": gene_symbol, "diplotype": names[0],
                "phase_etablie": phase,
            }
    return {"statut": "données insuffisantes", "gene": gene_symbol, "motif": reason}


def target_result(output: dict, gene_symbol: str = TARGET_GENE) -> dict:
    if not isinstance(output, dict) or not isinstance(output.get("results"), list):
        raise ValueError("Liste de résultats absente.")
    results = [entry for entry in output["results"] if entry["gene"] == gene_symbol]
    if len(results) != 1:
        raise ValueError(f"{gene_symbol} : résultat absent ou dupliqué.")
    return results[0]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clinpgx", action="store_true")
    parser.add_argument("--multigene", action="store_true")
    parser.add_argument("--resultat", choices=CASES, metavar="CAS",
                        help="Restitue les gènes d'un cas synthétique en JSON : " + ", ".join(CASES))
    args = parser.parse_args(argv)
    if args.resultat:
        path = DATA_DIR / f"pharmcat_synthetique_{args.resultat}.match.json"
        genes = [TARGET_GENE] + ([SECOND_GENE] if "multigene" in args.resultat else [])
        try:
            output = json.loads(path.read_bytes())
        except FileNotFoundError:
            print(json.dumps({
                "statut": "données insuffisantes",
                "motif": f"installation incomplète : fichier {path.name} absent de data/.",
            }, ensure_ascii=False))
            return
        except ValueError as error:
            raise SystemExit(f"{path.name} illisible : {error}") from error
        print(json.dumps([gene_result(output, gene) for gene in genes], ensure_ascii=False))
        return
    try:
        called, missing, variant = (
            json.loads(
                (DATA_DIR / f"pharmcat_synthetique_{case}.match.json").read_text(
                    encoding="utf-8"
                )
            )
            for case in ("appele", "manquant", "variant")
        )
        check_contrast(called, missing, variant)
        if args.multigene:
            partial, intermediate, complete, opposite, unphased = (
                json.loads((DATA_DIR / f"pharmcat_synthetique_{case}.match.json").read_bytes())
                for case in (
                    "multigene_partiel", "multigene_intermediaire", "multigene",
                    "multigene_phase_opposee", "multigene_non_phase",
                )
            )
            check_multigene(partial, intermediate, complete)
            check_phase(opposite, unphased)
        if args.clinpgx:
            response = (DATA_DIR / CLINPGX_FILENAME).read_bytes()
            if sha256(response).hexdigest() != CLINPGX_SHA256:
                raise ValueError("Empreinte de la fiche ClinPGx incorrecte.")
            check_clinpgx_variant(json.loads(response))
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Contraste PharmCAT non vérifié : {error}") from error
    print(f"{TARGET_GENE} : référence *1/*1, variant *1/*3 et abstention confirmés.")
    if args.clinpgx:
        print("ClinPGx PA166157267 v7 : même locus rs776746 GRCh38 et mêmes allèles T>C.")
    if args.multigene:
        print("CYP2C19 : aucun appel dans les cas partiel et intermédiaire, *2/*38 avec rs3758581 ajouté.")
        print("CYP3A5 : *1/*3 dans tous les cas multigènes.")
        print("CYP2C19 : aucun appel en phase opposée, *2/*38 proposé sans phase explicite.")


if __name__ == "__main__":
    main()
