"""Audit hors ligne du cas de développement PAH. Ne lit aucun tirage."""

import json
from hashlib import sha256
from pathlib import Path

from src.provenance_objectif_b import check_provenance

DATA = Path(__file__).resolve().parents[1] / "data"
FILES = {
    "controle-pah/P00439.json": "943f76fbbfc16605106ff873b344c3b51d90842e735950a5b8d828eb3317c8fb",
    "clinvar-577.json": "a187393397c39801201711907dfad36744645bebe274712b22eb0253aa0f22ab",
    "controle-pah/elink-577.json": "f705ddf8927c81ed601cce0f3309092943f011da723dc253dd03bbcd8b7afc07",
    "opentargets-pah-source-scores.json": "afadf0d69644f4a266b454115459e40e01657ccfdc205d1e34d5bc44466c433a",
}


def verified(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Empreinte invalide pour {path.name}.")
    return json.loads(raw)


def publications(uniprot, clinvar, links):
    """Relie la substitution exacte aux publications, sans mélanger les allèles."""
    record = clinvar["result"]["577"]
    if record["accession_version"] != "VCV000000577.156":
        raise ValueError("Version ClinVar inattendue.")
    variant, = record["variation_set"]
    refs = {(r["db_source"], r["db_id"]) for r in variant["variation_xrefs"]}
    if not {("UniProtKB", "P00439#VAR_001035"), ("dbSNP", "5030858")} <= refs:
        raise ValueError("Références ClinVar incompatibles.")
    feature, = [f for f in uniprot["features"] if f.get("featureId") == "VAR_001035"]
    if (uniprot["primaryAccession"] != "P00439" or feature["type"] != "Natural variant"
            or any(feature["location"][end]["value"] != 408 for end in ("start", "end"))
            or feature["alternativeSequence"]["originalSequence"] != "R"
            or feature["alternativeSequence"]["alternativeSequences"] != ["W"]):
        raise ValueError("Substitution PAH inattendue.")
    group, = links["linksets"]
    if group["dbfrom"] != "clinvar" or group["ids"] != ["577"]:
        raise ValueError("ELink ne désigne pas le variant attendu.")
    citations, = [d for d in group["linksetdbs"]
                  if d["dbto"] == "pubmed" and d["linkname"] == "clinvar_pubmed"]
    u = {e["id"] for e in feature["evidences"] if e.get("source") == "PubMed"}
    c = set(citations["links"])
    return u, c


def extract(uniprot, clinvar, links, targets):
    u, c = publications(uniprot, clinvar, links)
    target = targets["data"]["target"]
    if target["approvedSymbol"] != "PAH" or target["id"] != "ENSG00000171759":
        raise ValueError("Cible inattendue.")
    association, = [r for r in target["associatedDiseases"]["rows"]
                    if r["disease"]["id"] == "MONDO_0009861"]
    sources = sorted(r["id"] for r in association["datasourceScores"]
                     if r["id"].startswith("uniprot_") and r["score"] > 0)
    if not u or not c or any(not p.isascii() or not p.isdigit() or p.startswith("0") for p in u | c):
        return {"statut": "données insuffisantes"}
    case = {"gene": "PAH", "variant": "VAR_001035"}
    # Les identifiants de plateformes ne sont pas des organismes contributeurs.
    row = dict(case, uniprot={"pmids": sorted(u)}, clinvar={"pmids": sorted(c)})
    audit = check_provenance([(case, {})], [row])
    return {"statut": "recouvrement détecté" if audit["recouvrements"] else "données insuffisantes",
            "pmids_uniprot": len(u), "pmids_clinvar": len(c), "communs": sorted(u & c),
            "sources_uniprot_dans_association": sources, "lacunes": audit["lacunes"],
            "independance_etablie": False}


def main():
    try:
        report = extract(*(verified(DATA / name, digest) for name, digest in FILES.items()))
    except FileNotFoundError:
        report = {"statut": "données insuffisantes"}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
