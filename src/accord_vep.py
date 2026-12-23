"""Comparer les réponses VEP par identifiant et par région en développement."""
import json

from src.check_annotation_demo import (
    HBS, PAH, VEP_SOURCES, abstention, load_verified_response, valid_score, vcf_variant_fields,
)

ARCHIVES = tuple((case, *sources) for case, sources in VEP_SOURCES.items())


def index(response, case, rs=None):
    if not isinstance(response, list) or len(response) != 1 or not isinstance(response[0], dict):
        return None
    record = response[0]
    chrom, pos, _, ref, alt = vcf_variant_fields(case)[:5]
    if (record.get("assembly_name") != "GRCh38" or record.get("seq_region_name") != chrom
            or record.get("start") != int(pos) or record.get("end") != int(pos)
            or record.get("strand") != 1 or not isinstance(record.get("allele_string"), str)):
        return None
    reference, *alternates = record["allele_string"].split("/")
    if (reference != ref or alt not in alternates or ref in alternates
            or len(set(alternates)) != len(alternates) or set(alternates) - set("ACGT")
            or (rs is not None and record.get("id") != rs)
            or (rs is None and alternates != [alt])):
        return None
    rows = record.get("transcript_consequences")
    if not isinstance(rows, list):
        return None
    result = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("variant_allele") not in alternates:
            return None
        if row["variant_allele"] != alt:
            continue
        tx, terms = row.get("transcript_id"), row.get("consequence_terms")
        if (not isinstance(tx, str) or not tx.strip() or tx in result
                or not isinstance(terms, list) or not terms
                or not all(isinstance(t, str) and t.strip() for t in terms)):
            return None
        prediction = None
        if "alphamissense" in row:
            am = row["alphamissense"]
            if (not isinstance(am, dict) or not valid_score(am.get("am_pathogenicity"))
                    or not isinstance(am.get("am_class"), str) or not am["am_class"].strip()):
                return None
            prediction = (am["am_class"], am["am_pathogenicity"])
        result[tx] = (row.get("gene_id"), tuple(sorted(terms)), prediction)
        if not isinstance(result[tx][0], str) or not result[tx][0].strip():
            return None
    if case.transcript not in result or result[case.transcript][2] is None:
        return None
    return result


def compare(case, rs, by_id, by_region):
    left, right = index(by_id, case, rs), index(by_region, case)
    if left is None or right is None:
        return abstention("identité, transcrit attendu ou annotation non vérifiable")
    common = left.keys() & right.keys()
    differences = sorted(tx for tx in common if left[tx] != right[tx])
    return {"statut": "accord" if left == right else "écart", "communs": len(common),
            "scores_communs": sum(left[k][2] is not None and right[k][2] is not None
                                  for k in common),
            "identifiant_seul": sorted(left.keys() - common),
            "region_seule": sorted(right.keys() - common), "divergences": differences}


def replay(case, rs, id_hashes, region_hashes):
    try:
        by_id = load_verified_response(f"ensembl116-{rs}.json", *id_hashes)
        region = load_verified_response(f"ensembl116-{case.case_id}-synthetique.json",
                                        *region_hashes)
    except FileNotFoundError:
        return abstention("archive de développement absente")
    return compare(case, rs, by_id, region)


if __name__ == "__main__":
    print(json.dumps({entry[1]: replay(*entry) for entry in ARCHIVES}, ensure_ascii=False))
