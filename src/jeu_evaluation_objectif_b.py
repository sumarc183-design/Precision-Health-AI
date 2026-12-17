"""Construction du jeu d'évaluation de l'objectif B, à partir de sources libres.

Applique la section 4 de docs/plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md et son
amendement de la section 13. La vérité vient de deux fichiers qu'aucun moteur du
projet ne lit :

- `humsavar.txt` d'UniProt, qui nomme la maladie **par variant** avec un
  identifiant OMIM ;
- `mondo.sssom.tsv` de MONDO, qui convertit ces numéros MIM en identifiants
  MONDO, les seuls que le moteur 2 sache apparier.

Trois règles du protocole sont appliquées ici, et elles sont appliquées dans cet
ordre pour que l'exclusion ne puisse pas être contournée par la restriction :

1. seuls les variants classés `LP/P` sont retenus — une vérité incertaine n'est
   pas une vérité ;
2. les gènes déjà lus sont exclus : les quinze loci tirés et les deux variants
   préparés d'avance ;
3. le jeu ne garde que les gènes porteurs d'**au moins deux maladies MONDO
   distinctes**, sans quoi tout classement, plancher compris, met la bonne
   réponse en tête et la mesure est vide.

Seules les correspondances `skos:exactMatch` sont retenues : une correspondance
approchante déplacerait la vérité, et le protocole interdit d'assouplir
l'appariement sans amendement daté.

Les fonctions de ce module sont pures : elles reçoivent des lignes déjà lues et
ne touchent ni au réseau ni au disque. Seule l'interface en ligne de commande
lit des fichiers, tous conservés hors du dépôt, et elle n'écrit rien.

Recherche seulement : aucune sortie de ce module n'est une prescription, une dose
ou un diagnostic.
"""

from __future__ import annotations

import random
import re
from collections.abc import Iterable, Mapping, Sequence

from src.classement_moteurs_1_2 import SEED, InsufficientData

#: Seule classification retenue comme vérité, selon la section 4 du protocole.
PATHOGENIC = "LP/P"

#: Effectif minimal sous lequel le résultat reste descriptif, sans conclusion.
MIN_CASES = 30

#: Nombre minimal de maladies distinctes par gène pour que la mesure ait un sens.
MIN_DISEASES_PER_GENE = 2

#: Prédicat d'appariement retenu dans le fichier de correspondances de MONDO.
EXACT_MATCH = "skos:exactMatch"

#: Nombre de gènes tirés, fixé par l'amendement de la section 14 avant mesure.
GENES_DRAWN = 120

#: Gènes des deux variants préparés d'avance, exclus comme déjà lus.
PREPARED_GENES = ("HBB", "PAH")

_MIM = re.compile(r"\[MIM:(\d+)\]")
_LOCUS_GENE = re.compile(r"\(([A-Za-z0-9_.-]+)\)")


def parse_humsavar(lines: Iterable[str]) -> list[dict[str, object]]:
    """Variants pathogènes de `humsavar.txt`, avec leurs maladies OMIM.

    Le fichier mêle un en-tête en prose, une légende et le tableau lui-même ; les
    lignes retenues sont celles dont la cinquième colonne porte exactement la
    classification `LP/P`. Une ligne peut nommer plusieurs maladies, donc tous
    les numéros MIM qu'elle porte sont gardés, sans en privilégier un.
    """
    records: list[dict[str, object]] = []
    for line in lines:
        fields = line.split()
        if len(fields) < 5 or fields[4] != PATHOGENIC:
            continue
        if not fields[2].startswith("VAR_"):
            continue
        mims = tuple(dict.fromkeys(_MIM.findall(line)))
        if not mims:
            continue
        dbsnp = fields[5] if len(fields) > 5 else "-"
        records.append(
            {
                "gene": fields[0],
                "accession": fields[1],
                "variant": fields[2],
                "change": fields[3],
                # UniProt écrit « - » quand il n'y a pas d'identifiant dbSNP. On le
                # garde tel quel plutôt que de mettre None : le motif d'abstention
                # doit pouvoir dire que la source elle-même n'en donne pas.
                "dbsnp": dbsnp if dbsnp.startswith("rs") else "-",
                "mims": mims,
            }
        )
    return records


def parse_mondo_mappings(lines: Iterable[str]) -> dict[str, frozenset[str]]:
    """Correspondances MIM → MONDO, restreintes à l'appariement exact.

    Un même numéro MIM peut correspondre à plusieurs identifiants MONDO ; ils
    sont tous conservés, car en écarter un serait un choix arbitraire sur la
    vérité elle-même.
    """
    mapping: dict[str, set[str]] = {}
    for line in lines:
        if line.startswith("#"):
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 4 or fields[2] != EXACT_MATCH:
            continue
        subject, obj = fields[0], fields[3]
        if not subject.startswith("MONDO:") or not obj.startswith("OMIM:"):
            continue
        mim = obj.split(":", 1)[1]
        if not mim.isdigit():
            continue
        mapping.setdefault(mim, set()).add(subject)
    return {mim: frozenset(ids) for mim, ids in mapping.items()}


def excluded_genes(manifest: Mapping[str, object]) -> frozenset[str]:
    """Symboles des gènes déjà lus : les loci tirés, plus les variants préparés.

    Le manifeste des loci ne porte pas le symbole en propre ; il porte le nom de
    variation de ClinVar, de la forme `NM_005188.4(CBL):c.1540T>G`, dont le
    symbole est la seule parenthèse. Le lire là évite d'ajouter une table de
    correspondance que personne ne vérifierait.
    """
    symbols = set(PREPARED_GENES)
    loci = manifest.get("loci") or {}
    if not isinstance(loci, Mapping):
        raise InsufficientData("Le manifeste des loci ne porte pas de section « loci ».")
    for entry in loci.values():
        if not isinstance(entry, Mapping):
            continue
        found = _LOCUS_GENE.search(str(entry.get("variation_clinvar") or ""))
        if found:
            symbols.add(found.group(1).upper())
    return frozenset(symbols)


def diseases_by_gene(
    records: Sequence[Mapping[str, object]], mapping: Mapping[str, frozenset[str]]
) -> dict[str, frozenset[str]]:
    """Maladies MONDO distinctes par gène, après conversion des numéros MIM.

    Un numéro sans correspondance exacte est écarté, non compté comme une maladie
    inconnue : le compter gonflerait artificiellement le nombre de maladies par
    gène, donc l'effectif du jeu.
    """
    genes: dict[str, set[str]] = {}
    for record in records:
        gene = str(record.get("gene") or "").upper()
        if not gene:
            continue
        for mim in record.get("mims") or ():
            genes.setdefault(gene, set()).update(mapping.get(str(mim), ()))
    return {gene: frozenset(ids) for gene, ids in genes.items() if ids}


def build_cases(
    records: Sequence[Mapping[str, object]],
    mapping: Mapping[str, frozenset[str]],
    excluded: Iterable[str] = (),
) -> list[dict[str, object]]:
    """Cas retenus : un variant, son gène, et la maladie de référence.

    Un cas n'est gardé que si son gène satisfait la restriction du protocole et
    si le variant lui-même désigne une maladie convertie. Les cas sont rendus
    dans un ordre déterminé par le gène puis l'identifiant du variant, pour que
    deux exécutions donnent le même jeu sans dépendre d'une graine.
    """
    forbidden = {str(gene).upper() for gene in excluded}
    by_gene = diseases_by_gene(records, mapping)
    cases: list[dict[str, object]] = []
    for record in records:
        gene = str(record.get("gene") or "").upper()
        if gene in forbidden:
            continue
        if len(by_gene.get(gene, ())) < MIN_DISEASES_PER_GENE:
            continue
        truth: set[str] = set()
        for mim in record.get("mims") or ():
            truth.update(mapping.get(str(mim), ()))
        if not truth:
            continue
        cases.append(
            {
                "gene": gene,
                "variant": record.get("variant"),
                "change": record.get("change"),
                "dbsnp": record.get("dbsnp", "-"),
                "accession": record.get("accession"),
                "verite": tuple(sorted(truth)),
                "maladies_du_gene": tuple(sorted(by_gene[gene])),
            }
        )
    cases.sort(key=lambda case: (str(case["gene"]), str(case["variant"])))
    return cases


def draw_cases(
    cases: Sequence[Mapping[str, object]],
    genes: int = GENES_DRAWN,
    seed: int = SEED,
) -> list[dict[str, object]]:
    """Tirage de la section 14 : un cas par gène, puis un nombre fixé de gènes.

    Le tirage est fait en deux temps et dans cet ordre. D'abord un variant par
    gène, pour qu'un gène portant trois cents variants pathogènes ne pèse pas
    trois cents fois celui qui n'en porte qu'un. Ensuite les gènes eux-mêmes.
    L'inverse — tirer des cas puis dédoublonner — rendrait moins de gènes que
    demandé, et un effectif qui dépend du hasard n'est pas un effectif fixé.

    Le tri précède chaque tirage : sans lui, l'ordre d'arrivée des lignes
    déciderait du résultat et la graine ne garantirait plus rien.

    Les deux temps puisent dans la même suite tirée de la graine : changer le
    nombre de gènes change donc aussi le variant retenu dans chacun. Ce n'est pas
    gênant puisque le nombre est fixé avant la mesure, mais c'est écrit ici pour
    qu'un tirage refait avec un autre effectif ne soit pas pris pour le même.
    """
    if genes < 1:
        raise InsufficientData("Un tirage demande au moins un gène.")
    by_gene: dict[str, list[Mapping[str, object]]] = {}
    for case in cases:
        by_gene.setdefault(str(case["gene"]), []).append(case)
    available = sorted(by_gene)
    if len(available) < genes:
        raise InsufficientData(
            f"Le tirage demande {genes} gènes, le jeu n'en offre que {len(available)}."
        )
    draw = random.Random(seed)
    chosen = sorted(draw.sample(available, genes))
    drawn: list[dict[str, object]] = []
    for gene in chosen:
        candidates = sorted(by_gene[gene], key=lambda case: str(case["variant"]))
        drawn.append(dict(draw.choice(candidates)))
    return drawn


def describe(cases: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """État du jeu, y compris lorsqu'il est trop petit pour conclure.

    L'effectif insuffisant n'est pas une erreur : le protocole prévoit de publier
    le résultat comme descriptif. C'est donc un champ, pas une exception.
    """
    genes = {str(case["gene"]) for case in cases}
    return {
        "cas": len(cases),
        "genes": len(genes),
        "effectif_suffisant": len(cases) >= MIN_CASES,
        "minimum_requis": MIN_CASES,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Affiche l'état du jeu d'évaluation. N'écrit aucun fichier."""
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--humsavar", required=True, type=Path)
    parser.add_argument("--mondo", required=True, type=Path)
    parser.add_argument("--manifeste", required=True, type=Path)
    parser.add_argument(
        "--cas",
        action="store_true",
        help="Affiche les cas tirés eux-mêmes, pour être scellés hors du dépôt.",
    )
    args = parser.parse_args(argv)

    records = parse_humsavar(args.humsavar.read_text(encoding="utf-8").splitlines())
    mapping = parse_mondo_mappings(args.mondo.read_text(encoding="utf-8").splitlines())
    manifest = json.loads(args.manifeste.read_text(encoding="utf-8"))
    cases = build_cases(records, mapping, excluded_genes(manifest))
    if args.cas:
        # Le module n'écrit rien : la sortie est redirigée par l'appelant vers un
        # fichier conservé hors du dépôt, puis scellée par son empreinte.
        print(json.dumps(draw_cases(cases), ensure_ascii=False, indent=1, sort_keys=True))
        return 0
    state = describe(cases)
    try:
        state["tirage"] = describe(draw_cases(cases))
    except InsufficientData as refus:
        state["tirage"] = str(refus)
    state["variants_pathogenes_lus"] = len(records)
    state["correspondances_exactes"] = len(mapping)
    state["genes_exclus"] = len(excluded_genes(manifest))
    print(json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
