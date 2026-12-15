# Résultat — premier passage, graine 42, 15 décembre 2026

Applique le [protocole](plans/PROTOCOLE-LOCUS-NON-PREPARE.md) dans sa version
du 15 décembre 2026, sections 1 à 9. Écrit avant tout amendement, pour que le
premier passage reste lisible tel qu'il s'est produit.

## Ce qui a été tiré

Population fixée à 12 h 08 : 2 512 092 variants, requête et empreinte au
[registre](SOURCES.md). Cinq rangs tirés avec la graine 42, puis un
identifiant demandé à chaque rang. Les cinq fiches ont été enregistrées avec
leur empreinte **avant que leur contenu soit lu**.

| Rang | ClinVar | Variant | Classification germinale | Maladie déclarée |
| ---: | ---: | --- | --- | --- |
| 104 902 | 4825177 | `NM_005188.4(CBL):c.1540T>G (p.Ser514Ala)` | Uncertain significance | « Cardiovascular phenotype » |
| 466 956 | 4104092 | `NM_014647.4(MARF1):c.2626C>G (p.Leu876Val)` | Uncertain significance | « not specified » |
| 936 213 | 3432147 | `NM_001375670.1(ABI2):c.1301C>T (p.Pro434Leu)` | Uncertain significance | « not specified » |
| 1 027 150 | 3313916 | `NM_002918.5(RFX1):c.2867C>T (p.Thr956Ile)` | Uncertain significance | « not specified » |
| 1 153 556 | 3162691 | `NM_005983.4(SKP2):c.1076T>C (p.Ile359Thr)` | Uncertain significance | « not specified » |

Les cinq portent un SPDI canonique et une classification non vide : les deux
conditions retirées de la définition de la population à la section 9 sont
satisfaites par le hasard, et n'ont pas eu à jouer.

Les cinq sont des variants de signification incertaine à un seul déposant.
Ce n'est pas une anomalie du tirage, c'est ce que contient ClinVar : les
variants bien documentés y sont une petite minorité, et un tirage uniforme le
montre. Le protocole avait refusé de filtrer sur le statut de revue pour cette
raison même.

## Verdict du premier passage : aucun des trois verdicts n'a pu être rendu

**La chaîne n'a pas été exercée sur ces cinq loci.** Elle n'a pas abouti, elle
n'a pas abouti à une abstention non plus : elle n'a pas démarré.

La section 4 a bien été appliquée avant le tirage — le code accepte depuis le
15 décembre un allèle quelconque décrit dans
[`docs/sources/locus-non-prepare.json`](sources/locus-non-prepare.json), et
l'équivalence sur HbS et PAH a été vérifiée. Mais le contrat d'entrée que ce
code exige réclame neuf champs déclarés, dont trois ne sont pas dérivables des
fiches tirées :

| Champ exigé | Disponible dans la fiche ClinVar ? |
| --- | --- |
| `clinvar_id`, `spdi`, `chromosome`, `contig_length` | oui |
| `transcript`, `amino_acids`, `protein_position` | non : la fiche donne un transcrit RefSeq, la chaîne interroge Ensembl et attend un `ENST` |
| `disease_id` | non : quatre fiches déclarent « not specified », la cinquième « Cardiovascular phenotype », qui n'est pas un identifiant MONDO |

Autrement dit, la généralisation écrite avant le tirage a rendu la chaîne
paramétrable, pas autonome : elle accepte n'importe quel allèle **à condition
qu'un humain ait déjà choisi son transcrit et nommé sa maladie**. Sur un locus
qu'on n'a pas préparé, personne ne l'a fait.

**C'est la réserve du sprint confirmée, pas levée.** La question de la
section 1 — la chaîne produit-elle une piste sourcée ou une abstention
nommée ? — reste sans réponse après ce passage.

## Pourquoi le passage s'arrête ici

Fixer maintenant une règle de choix du transcrit et une règle d'abstention en
l'absence de maladie, avec les cinq loci sous les yeux, est exactement
l'ajustement que la section 4 interdit. Ces règles sont écrites et datées à la
[section 10 du protocole](plans/PROTOCOLE-LOCUS-NON-PREPARE.md), et le second
passage est rapporté séparément, sans remplacer celui-ci.

## Ce que ce passage a quand même établi

- Le tirage est reproductible : les rangs ne dépendent que de la graine et de
  l'effectif, et l'outil s'arrête si l'effectif a changé.
- Les empreintes ont été enregistrées avant lecture, comme le protocole
  l'exige : la discipline de source tient.
- Le contrat d'entrée de la chaîne est le point de rupture, et il est nommé.
  Ce n'est pas une panne, c'est une limite de conception, visible seulement
  parce qu'on a tiré au hasard plutôt que choisi.
