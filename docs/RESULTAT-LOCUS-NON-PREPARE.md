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

---

# Résultat — second passage, mêmes cinq loci, 15 décembre 2026

Applique le protocole avec ses amendements des sections 10 et 11, tous deux
datés et commités avant cette exécution. Mêmes cinq loci : aucun nouveau
tirage, conformément à la section 3.

## Verdicts

| Locus | Verdict section 6 | Motif rendu par la chaîne | Code |
| --- | --- | --- | ---: |
| CBL `p.Ser514Ala` | **Abstention nommée** | classification ClinVar « Uncertain significance » hors des classes pathogènes | 0 |
| MARF1 `p.Leu876Val` | **Abstention nommée** | idem | 0 |
| SKP2 `p.Ile359Thr` | **Abstention nommée** | idem | 0 |
| ABI2 `p.Pro434Leu` | **Abstention nommée** | aucun transcrit MANE Select parmi les annotations AlphaMissense de `NC_000002.12:203416928:C:T` | 0 |
| RFX1 `p.Thr956Ile` | **Abstention nommée**, après l'amendement de la section 12 | classification ClinVar « Uncertain significance » hors des classes pathogènes | 0 |

**Cinq abstentions nommées, aucun échec.** Au sens
strict de la section 6, la chaîne tient sur les cinq loci : elle s'est tue chaque fois, en nommant l'élément absent, avec le code
0 conforme au contrat de sortie. La section 6 prévoyait déjà la lecture à en
faire : **cinq abstentions ne démontrent que la prudence de la chaîne**, et rien
sur sa capacité à produire une piste.

Quatre des cinq motifs viennent d'une règle écrite le 11 décembre, antérieure
au tirage : une classification hors des classes pathogènes. Les amendements des
sections 10 à 12 n'ont pas rendu ces verdicts, ils ont seulement permis à la
chaîne de les atteindre, comme annoncé avant chaque exécution. Pour RFX1, le
verdict avait même été écrit dans l'amendement **avant** de l'obtenir, et il est
sorti identique.

### RFX1, rendu après le quatrième amendement

La [section 12](plans/PROTOCOLE-LOCUS-NON-PREPARE.md) retient le gène dont
l'annotation MANE Select code une protéine, ce qui écarte DCAF15, annoté
seulement en aval. RFX1 a alors traversé la chaîne et s'est abstenu sur sa
classification, avec le code 0.

**Une archive a été perdue à cette occasion, et c'est une faute.** La relance a
retéléchargé la réponse VEP de RFX1 et écrasé celle dont l'empreinte était déjà
publiée au [registre](SOURCES.md). Rien de faux n'a été publié — l'empreinte
`60fb497f…` était bien celle de la première réponse — mais plus aucun fichier
détenu ici ne lui correspond, et elle n'est donc plus recontrôlable. Le
garde-fou posé plus tôt ne couvrait que les loci complets ; il est désormais à
l'endroit où l'engagement est pris, dans l'inscription d'une empreinte, et le
registre porte les deux lignes avec la première marquée comme non conservée.

## Ce que ce passage a réellement montré

Le résultat utile n'est pas la colonne des verdicts, qui était prévisible. Il
est dans le nombre d'amendements qu'il a fallu pour que cinq loci tirés au
hasard entrent simplement **dans** la chaîne :

| Amendement | Ce qu'il a fallu lever | Déclenché par |
| --- | --- | --- |
| Section 10, règle A | le transcrit et la position protéique étaient exigés déclarés | les cinq loci |
| Section 10, règle B | une maladie MONDO était exigée déclarée | quatre loci sur cinq |
| Section 11 | le gène était pris parmi les annotations AlphaMissense | ABI2, sans prédiction |
| Section 12 | le gène était exigé unique parmi les transcrits MANE Select | RFX1, deux gènes MANE |

**Chaque locus tiré a brisé une hypothèse différente du contrat d'entrée**, et
aucune n'était visible sur HbS ni sur PAH. C'est la réponse la plus solide à la
réserve centrale de la note de décision : la chaîne n'était pas généralisable,
elle était paramétrée, et chaque paramètre cachait une hypothèse sur ce qu'est
un variant bien décrit.

Deux de ces hypothèses sont des faits de biologie, pas des défauts
d'implémentation :

- **AlphaMissense ne couvre pas tous les faux-sens.** ABI2 `p.Pro434Leu` est un
  faux-sens annoté par Ensembl, dont le transcrit MANE Select correspond
  exactement à sa fiche ClinVar, et pour lequel AlphaMissense n'a aucune
  prédiction. La section 8 n'annonçait cet angle mort que hors des faux-sens.
- **Deux gènes peuvent se chevaucher à une même position.** Sur RFX1
  `p.Thr956Ile`, l'annotation porte RFX1 en faux-sens et DCAF15 en
  `downstream_gene_variant`. L'ambiguïté est apparente — DCAF15 n'a ni acide
  aminé ni position protéique — mais la lever demande une règle que personne
  n'avait écrite, et elle n'est pas écrite ici : la fixer en ayant ce locus sous
  les yeux est ce que la section 4 interdit, et le quatrième amendement sera
  daté comme les autres.

## Traçabilité de cette exécution

Les quatre loci déclarés l'ont été par la révision `c566c7d`, inscrite locus par
locus dans le manifeste, avec `src/` non modifié au moment de la récupération.
C'est la correction demandée par l'audit du 15 décembre sur le score de Q4, qui
n'enregistrait qu'un commit et un indicateur binaire.

Pour RFX1, seule l'empreinte de la réponse VEP est inscrite : elle l'a été avant
la lecture qui a révélé les deux gènes. La discipline du registre a tenu dans
l'ordre des opérations, y compris sur le locus qui a échoué.

## Ce que ce passage ne dit pas

- Si la chaîne produirait une piste entièrement sourcée sur un locus non choisi.
  Aucun des cinq ne déclare de maladie interrogeable, et les cinq sont de
  signification incertaine : la question reste entière.
- Si les quatre abstentions auraient été les mêmes à une autre date, les
  services interrogés pouvant changer.
- Ce que donnerait un locus de la même population mais de classification
  pathogène : ce serait un troisième passage, avec une autre graine et une
  population redéfinie, et il n'est pas engagé.

## Second tirage, dix loci, 16 décembre 2026

Protocole : [section 13](plans/PROTOCOLE-LOCUS-NON-PREPARE.md), écrite, commitée
et poussée (`4be33d1`, corrigée par `15ed50b`) **avant** le tirage. Graine 43,
effectif 10, grille de lecture et seuil arrêtés d'avance.

### Ce qui a été lancé, exactement

La commande compte, pour une raison expliquée plus bas :

```
python -m src.draw_locus --population --graine 43 --effectif 10 --suffixe 2
python -m src.draw_locus --tirage  --suffixe 2
python -m src.draw_locus --fiches  --suffixe 2
python -m src.annotate_locus --annoter --suffixe 2
python -m src.check_annotation_demo --locus tire-<id> --vep-query
python -m src.check_annotation_demo --locus tire-<id> --hypothesis complet
```

Population du 16 décembre : **2 513 090 variants**, soit 998 de plus que les
2 512 092 de la veille. L'écart est écrit et non corrigé.

### Les dix loci et leur verdict

| Cas | Gène | Variant ClinVar | Verdict |
| --- | --- | --- | --- |
| `tire-4863042` | RBBP5 | `c.473C>A (p.Ser158Tyr)` | Classification « Uncertain significance » hors des classes pathogènes |
| `tire-4675180` | HDAC5 | `c.1225C>A (p.Gln409Lys)` | idem |
| `tire-4171064` | SNCAIP | `c.2573A>G (p.Lys858Arg)` | idem |
| `tire-3948839` | ARRB2 | `c.1121T>C (p.Ile374Thr)` | idem |
| `tire-3115863` | KLK5 | `c.623A>G (p.Asn208Ser)` | idem |
| `tire-2397074` | HOXA2 | `c.952G>C (p.Glu318Gln)` | idem |
| `tire-1767973` | CHST14 | `c.971G>A (p.Arg324His)` | idem |
| `tire-1344333` | FA2H | `c.599C>T (p.Thr200Met)` | idem |
| `tire-1698420` | SPR | `c.1A>C (p.Met1Leu)` | Aucun transcrit MANE Select parmi les annotations AlphaMissense |
| `tire-3113` | KCNQ1 | `c.532G>C (p.Ala178Pro)` | Aucune maladie interrogeable déclarée dans ClinVar |

**Dix abstentions nommées, code 0 pour les dix, aucun échec, aucune piste.**

### Le verdict de la grille

La grille fixée avant le tirage demandait de compter les **hypothèses
nouvelles** : une condition du contrat d'entrée qu'aucun des cinq premiers loci
n'avait brisée. Les deux motifs non majoritaires sont ceux des règles C et B,
écrites le 15 décembre. **Aucune condition nouvelle n'a été brisée.**

Selon la grille : *le contrat d'entrée est stabilisé pour cette classe de loci ;
les quatre amendements du 15 décembre ont convergé.* La phrase de la section 12,
« un cinquième amendement reste probable sur un sixième locus », est **démentie
par dix loci**.

Second compte : **0 piste sur 10**, donc **0 sur 15** depuis le premier tirage.
La note du 18 peut garder cette affirmation, désormais appuyée sur quinze loci
au lieu de cinq.

### Ce que les deux comptes disent ensemble

Ils pointent deux choses opposées, et il faut les lire ensemble.

La chaîne **ne casse plus**. Quinze loci que personne n'a choisis, quatre
amendements, puis dix loci sans amendement : le contrat d'entrée tient.

Elle **ne produit rien non plus**. Huit des dix s'arrêtent sur la même cause,
« Uncertain significance », qui n'est pas un défaut de la chaîne mais le
contenu de ClinVar : un tirage uniforme y trouve surtout des variants de
signification incertaine. Le goulot n'est pas la mécanique, c'est la population
tirée.

### Une erreur de chemin, évitée de justesse

Les dix loci ont d'abord été passés **sans** `--hypothesis complet`. Sur ce
chemin, neuf des dix rendent un gène et un statut « preuves à examiner », et
le dixième s'abstient : lu tel quel, cela ressemblait à un renversement complet
du premier tirage.

C'en était un faux. Le même chemin appliqué à `tire-4825177`, un locus du
premier tirage dont l'abstention est publiée, rend lui aussi « preuves à
examiner » :

```
tire-4825177  sans option            → "preuves à examiner"
tire-4825177  --hypothesis complet   → abstention, « Uncertain significance »
```

Les deux chemins ne font pas le même travail : sans `--hypothesis`, la fiche
ClinVar n'est pas jointe et la classification n'est pas contrôlée. Comparer un
tirage passé sur un chemin à un tirage passé sur l'autre aurait produit un
résultat inverse de la réalité, deux jours avant le verdict.

Ce que cela apprend : **aucun des rapports précédents n'écrivait la commande
exécutée**. C'est pourquoi elle est écrite ci-dessus, et pourquoi elle le sera
désormais.

### Un détail qui mérite d'être nommé

`tire-1698420` est `SPR c.1A>C (p.Met1Leu)` : une **perte du codon
d'initiation**, que ClinVar classe parmi les « missense variant » et pour
laquelle AlphaMissense n'a aucune prédiction. La condition brisée est la même
qu'ABI2 au premier tirage, mais la cause diffère : ABI2 était un faux-sens
ordinaire sans prédiction, celui-ci n'est pas vraiment un faux-sens. La limite
d'AlphaMissense déjà consignée s'étend donc à une seconde cause.

`tire-3113` est l'inverse instructif : **KCNQ1**, gène très étudié, 2 479
associations annoncées par Open Targets — et pourtant aucune maladie
interrogeable déclarée dans ClinVar **pour ce variant**. Le gène est connu, le
variant ne l'est pas.

### Traçabilité

Trente-trois empreintes dans [SOURCES.md](SOURCES.md) : population, tirage, dix
fiches ClinVar scellées avant lecture, vingt réponses d'annotation. Les dix ont
été annotés à la révision `15ed50b` **avec `src/` modifié** — l'option
`--suffixe` n'était pas encore commitée au moment de la récupération — et le
registre porte `15ed50b+modifié` pour chacun.

### Limites

Dix loci ne mesurent pas un taux avec précision ; ils distinguent « aucune
hypothèse nouvelle » de « plusieurs », ce qui était leur seul objet. Rien ici ne
dit si les moteurs 1 et 2 **classent** mieux que le hasard, ni si la chaîne
tient sur un génome complet. Le tirage porte sur les faux-sens germinaux de
ClinVar, pas sur l'ensemble du génome.
