"""Lecture hors ligne de conséquences déjà annotées, sur exemples synthétiques."""
from src.check_annotation_demo import abstention

TERMS = {
    "stop_gained": "stop prématuré",
    "frameshift_variant": "décalage du cadre",
    "splice_donor_variant": "site donneur",
    "splice_acceptor_variant": "site accepteur",
    "inframe_insertion": "insertion en phase",
    "inframe_deletion": "délétion en phase",
}


def describe(record, *, chromosome, start, end, ref, alt, transcript):
    """Coordonnées et allèles déjà normalisés dans la convention du rapport."""
    if (not isinstance(record, dict)
            or not all(isinstance(s, str) and s.strip() for s in (chromosome, transcript))
            or type(start) is not int or type(end) is not int or start < 1
            or not all(isinstance(s, str) and s and (s == "-" or set(s) <= set("ACGT"))
                       for s in (ref, alt)) or ref == alt):
        return abstention("identité incomplète")
    ref_length = 0 if ref == "-" else len(ref)
    if (end != start + ref_length - 1 or record.get("assembly_name") != "GRCh38"
            or record.get("seq_region_name") != chromosome
            or type(record.get("start")) is not int or record["start"] != start
            or type(record.get("end")) is not int or record["end"] != end
            or record.get("allele_string") != ref + "/" + alt):
        return abstention("locus ou allèle incompatible")
    rows = record.get("transcript_consequences")
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        return abstention("annotations absentes")
    matches = [r for r in rows if r.get("transcript_id") == transcript
               and r.get("variant_allele") == alt]
    if len(matches) != 1:
        return abstention("annotation absente ou ambiguë")
    terms = matches[0].get("consequence_terms")
    if not isinstance(terms, list) or not terms or not all(isinstance(t, str) and t.strip()
                                                          for t in terms):
        return abstention("conséquences absentes")
    known = sorted(set(terms) & TERMS.keys())
    if not known:
        return abstention("aucune conséquence prise en charge")
    return {"statut": "annotation descriptive", "transcrit": transcript,
            "locus": {k: record[k] for k in ("assembly_name", "seq_region_name",
                                             "start", "end", "allele_string")},
            "termes": sorted(set(terms)), "categories": [TERMS[t] for t in known]}
