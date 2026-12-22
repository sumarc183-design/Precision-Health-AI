# Registre complémentaire — candidates Open Targets du 22 décembre 2026

Deux cas de développement exclus du tirage. Réponses GraphQL brutes,
page zéro de 20 associations, avec `datasourceScores { id score }`.
Les fichiers locaux restent sous `data/controle-sources-ot/`.

| Cible | Version | Licence | Date | SHA-256 |
|---|---|---|---|---|
| HBB, ENSG00000244734, hbb.json | 26.09 | CC0 1.0, conditions par source | 2026-12-22 | `18cf461c43387e156097d1c33577de034d18e66f8eb210a74b11fe5d4a6c0465` |
| PAH, ENSG00000171759, pah.json | 26.09 | CC0 1.0, conditions par source | 2026-12-22 | `44856f8dc6f1e363cae282d16e1ca037aae2fcba8f75f79e4aacae183669bf38` |

[Open Targets Platform](https://platform-docs.opentargets.org/citation)
indique dans son [catalogue](https://platform-docs.opentargets.org/licence)
les conditions des sources, dont UniProt (CC BY 4.0) et ClinVar via EVA
(conditions EMBL-EBI). Les deux réponses initiales de trois associations
sont inscrites dans le [registre général](SOURCES.md).

## Résultat de développement

Le [relevé hors ligne](../src/sources_candidats_ot.py) conserve le rang
renvoyé par l’API. Il compte chaque association une fois par colonne.
UniProt regroupe les scores strictement positifs de `uniprot_variants`
et `uniprot_literature`. La colonne EVA concerne seulement `eva`,
sans `eva_somatic`. Les colonnes UniProt et EVA se recoupent.

| Cible | Associations | UniProt | EVA | Les deux | Aucune des deux |
|---|---:|---:|---:|---:|---:|
| HBB | 20 | 4 | 15 | 3 | 4 |
| PAH | 20 | 1 | 11 | 1 | 9 |
| Total | 40 | 5 | 26 | 4 | 13 |

PAH–MONDO:0009861, première de sa liste, comporte les deux contributions.
HBB–MONDO:0011382, deuxième de sa liste, comporte une contribution UniProt
sans score EVA positif. Une source commune ne démontre ni l’identité du
variant ni celle des publications. Les treize associations restantes ne
sont pas pour autant indépendantes. Les deux gènes ont été choisis à
l’avance pour le développement et ne représentent pas le tirage scellé.

Reproduction avec `python -B -m src.sources_candidats_ot`. L’exécution
vérifie les deux empreintes et affiche les rangs et indicateurs par
association. Aucune candidate n’est filtrée. Le pilote du classement
reste séparé de ce relevé et le registre de provenance du test reste vide.
