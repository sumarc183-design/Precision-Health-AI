# Jeux de données exclus du test

Règle du projet : le jeu de test ne doit pas avoir servi au développement des modèles
que nous évaluons. Ce fichier liste ce qui est exclu, et pourquoi.

Vérifié le 8 décembre 2026 sur la fiche officielle du modèle.

## CellGemma — jeux utilisés pendant son entraînement

Ces jeux ont servi au réglage fin de CellGemma. Ils sont **interdits comme jeu de test**
dans ce projet. Les utiliser mesurerait la mémoire du modèle, pas sa capacité à
généraliser.

### Molécules

| Jeu | Nature |
| --- | --- |
| Tahoe-100M | criblage chimique sur lignées cellulaires |
| SciPlex 3 | criblage chimique, trois lignées |
| EmeraldBay | pharmacologie, lignées cancéreuses |
| LINCS L1000 | criblage chimique, mesure en masse |

### Perturbations génétiques

| Jeu | Nature |
| --- | --- |
| Norman | activation combinatoire |
| Nadig & Replogle | interférence, quatre lignées |
| Virtual Cell Challenge | extinction de gènes |

### Cytokines et cohortes

| Jeu | Nature |
| --- | --- |
| Parse 10M PBMC | cytokines, plusieurs donneurs |
| Dong PBMC | cytokines, sous-populations |
| TISCH2 | cohortes cliniques |

## Jeux utilisés avant le réglage fin

CellGemma a d'abord été entraîné sur des profils non perturbés issus de **CZ CELLxGENE**,
du **Human Cell Atlas** et de **scBaseCount**, ainsi que sur des résumés de fonction de
gènes issus de la littérature (**WikiCrow**).

Conséquence : un jeu de test tiré de ces atlas est également écarté pour toute mesure
portant sur l'expression de base.

## Ce que cela implique pour le sprint

Les 32 découpages de généralisation publiés par les auteurs sont des **découpages
internes** à ces mêmes jeux : perturbation inédite, mécanisme inédit, lignée inédite,
donneur inédit. Ils mesurent la généralisation à l'intérieur d'un jeu connu, pas vers un
jeu inconnu.

Notre question est différente, et c'est celle du sprint : le modèle tient-il sur un jeu
qu'il n'a jamais vu du tout ?

Deux conséquences pratiques :

1. Il faut un jeu de test **hors de toutes les listes ci-dessus**. Sa recherche est une
   tâche du sprint, et son absence est en soi un résultat à écrire.
2. Les décodeurs disponibles sont propres aux jeux d'entraînement. Sur un jeu nouveau
   mesuré autrement, il faudrait réentraîner un décodeur — ce qui consomme des données
   du jeu nouveau et réduit d'autant ce qui reste pour tester.

## Référence à battre

Les auteurs publient pour chaque découpage un modèle de référence très simple, fondé sur
la réponse moyenne. Toute mesure que nous produisons est accompagnée de cette référence.
Un résultat qui ne la dépasse pas est écrit tel quel.

## Présélection scPerturb pour Q4 — 8 décembre 2026

scPerturb harmonise des études existantes. L'unité de vérification est le jeu
source, identifié par son accession et, si nécessaire, ses sous-séries et
échantillons. Le nom du fichier harmonisé ne suffit pas pour établir son
indépendance.

| Entrée examinée | Provenance | Statut |
| --- | --- | --- |
| NormanWeissman2019, y compris les versions filtrées | GEO GSE133344 | **Exclue.** La fiche CellGemma cite l'étude Norman pour le réglage fin. |
| ReplogleWeissman2022, notamment K562 et RPE1 | Données Replogle, catalogue scPerturb | **Exclue.** La fiche CellGemma cite les écrans Nadig & Replogle, dont K562 et RPE1. |
| SrivatsanTrapnell2020, sci-Plex 3 | GEO GSE139944 | **Exclue.** Sci-Plex 3 est cité pour le réglage fin. Les autres sous-séries de la même étude nécessitent une vérification par identifiant avant toute admission. |
| AissaBenevolenskaya2021, lignée PC9 | GEO GSE149383, BioProject PRJNA628589 | **Candidate à vérifier.** L'étude n'est pas nommée dans la liste publique de réglage fin. La correspondance avec les corpus de pré-entraînement, les sous-séries admissibles et les unités expérimentales indépendantes restent à vérifier. |

**État de Q4.** Aucun jeu n'est admissible à ce stade. Pour la candidate PC9,
l'examen reste limité aux métadonnées tant que sa provenance, ses conditions
de réutilisation et ses unités indépendantes ne sont pas établies. La liste
publique des noms de jeux ne suffit pas comme preuve d'indépendance.

Sources de cette vérification :

- [Article scPerturb et accessions d'origine](https://www.nature.com/articles/s41592-023-02144-y)
- [BioProject PRJNA628589](https://www.ncbi.nlm.nih.gov/bioproject/628589)
- [Fiche CellGemma, données d'entraînement](https://huggingface.co/google/cellgemma-e4b#training-dataset)

## Recherche GEO après la publication de CellGemma — 8 décembre 2026

Révision de référence : `6212145e0131d3744171739ea5232afc6aaa7c76`, datée du
1ᵉʳ décembre 2026 à 13 h 21 UTC par l'API Hugging Face. Le criblage GEO a
renvoyé 36 séries publiées du 2 au 8 décembre avec des termes de recherche
relatifs au séquençage unicellulaire, aux lignées cellulaires et aux traitements.
Les titres ont été examinés puis les plans de certaines séries ont été vérifiés
sur leur fiche source.

| Série | Vérification | Décision pour Q4 |
| --- | --- | --- |
| [GSE357947](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE357947) | Publiée le 5 décembre. Une seule bibliothèque groupée pour le témoin et une seule pour le traitement. | Non retenue. La condition et la bibliothèque sont confondues, et les cellules d'une même bibliothèque ne sont pas des répétitions indépendantes. |
| [GSE303284](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE303284) et [GSE349951](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE349951) | Article en ligne le 4 décembre, séries publiques le 30 octobre et le 11 octobre, respectivement. | Le critère de publication des mesures après la révision échoue. Leur indépendance reste à établir par une autre voie. |
| [GSE354912](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE354912) | Publiée le 7 décembre. Comparaison de lignées et de profils génome–transcriptome sans contraste traitement–témoin. | Non retenue pour la question de réponse à une perturbation. |
| [GSE333921](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE333921) et [GSE304858](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE304858) | Publiées les 4 et 3 décembre. Les expériences couvrent des modèles murins. | Hors du périmètre des lignées humaines retenu pour cette recherche. |

Aucune série examinée n'a franchi les critères de ce criblage. Q4 reste
non mesurable à cette date. Aucun fichier de mesures n'a été récupéré.

## Mise à jour du 9 décembre 2026

La recherche NCBI ESearch dans GEO DataSets ne renvoyait aucune série indexée
pour le 9 décembre avec les termes de séquençage unicellulaire. Le criblage ciblé
élargi du 2 au 9 décembre a renvoyé **38 séries**. Le résultat dépend de
l'indexation au moment de la consultation.

```text
("single cell" OR "single-cell" OR "scRNA-seq")
AND ("cell line" OR "cell lines" OR "human cancer cells")
AND (drug OR treatment OR perturbed OR perturbation)
AND ("2026/12/02"[PDAT] : "2026/12/09"[PDAT])
AND gse[ETYP]
```

Le relevé des plans et titres d'échantillons a permis de préciser quatre pistes.
Les trois sous-séries PC9 ci-dessous viennent du suivi de la candidate
AissaBenevolenskaya2021 dans scPerturb. Elles sont distinctes du criblage GEO
du 2 au 9 décembre.

| Série | Observation sur les métadonnées | Conséquence |
| --- | --- | --- |
| [GSE308687](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE308687) | Publiée le 6 décembre. Cinq échantillons déclarés, chacun pour une condition différente. Les métadonnées indiquent RNA-seq. | Les répétitions par condition ne sont pas établies. La technologie unicellulaire n'est pas confirmée par la fiche. |
| [GSE149214](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149214) | Sous-série PC9 avec un échantillon non traité à J0 et deux échantillons traités à J11. | La comparaison proposée confond traitement et temps. Aucun témoin apparié à J11 n'est déclaré dans cette sous-série. |
| [GSE149215](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149215) | Sous-série PC9 avec deux répétitions déclarées dans deux conditions traitées à J3 et une troisième condition traitée. | Aucun échantillon non traité n'est déclaré dans cette sous-série. |
| [GSE134839](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE134839) | Sous-série PC9 avec six échantillons déclarés, un par temps de prélèvement. | Les temps d'une même trajectoire ne constituent pas des répétitions indépendantes. |

Les trois sous-séries PC9 ont été rendues publiques en 2020. Leur examen
ne résout pas la question de l'indépendance vis-à-vis du pré-entraînement.
**Q4 reste non mesurable au 9 décembre.** Seules les métadonnées ont été
consultées.

### Deux autres pistes publiques examinées sur métadonnées

- GSE306429 (PRJNA1304523, public le 23 octobre 2025) déclare des plaques
  répétées et des témoins appariés par bibliothèque. Seules les lignées
  immortalisées entrent dans le périmètre. La citation de la série est
  distincte de celle d’EmeraldBay dans le rapport CellGemma. Le recoupement
  par accession avec les corpus de pré-entraînement reste à établir.
  [Notice GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE306429) ·
  [Rapport CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)
- GSE339463 (PRJNA1498886, public le 27 juillet 2026) déclare trois fichiers
  d’échantillons pour trois modalités de K562. Ces entrées n’établissent
  pas des répétitions indépendantes. Les recoupements restent à vérifier.
  [Notice GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE339463)

Les deux pistes restent hors du jeu de test. Leurs droits de réutilisation
et empreintes de fichiers restent à vérifier avant toute admission.

### Second passage du criblage des notices GEO — 9 décembre 2026

La requête ciblée du 2 au 9 décembre renvoie toujours les mêmes 38 titres
au second relevé. La requête sur le seul 9 décembre renvoie toujours zéro
série indexée avec les termes de séquençage unicellulaire. Deux titres de la
liste ont été vérifiés plus en détail.

| Série | Motif d’exclusion |
| --- | --- |
| [GSE319182](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE319182) | Le plan décrit un modèle murin, hors du périmètre des lignées humaines. |
| [GSE347880](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE347880) | La culture se fait en gouttelettes unicellulaires, mais l’expression est mesurée par RNA-seq en masse. [Méthodes de l’étude](https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2026.1966188/full) |

Ce relevé porte uniquement sur les notices. Aucun jeu de test n’a été admis.

### Recherche complémentaire par termes de perturbation — 9 décembre 2026

Sur la même fenêtre, une [requête complémentaire GEO](https://www.ncbi.nlm.nih.gov/gds/)
a recherché des noms de technologies et des termes de comparaison
expérimentale, sans exiger « cell line ».

```text
("2026/12/02"[PDAT] : "2026/12/09"[PDAT]) AND gse[ETYP]
AND (Perturb-seq OR CROP-seq OR CRISPRi OR scRNAseq OR "single nucleus" OR "single-nucleus")
AND (dose OR vehicle OR DMSO OR knockdown OR knockout OR treated OR stimulation)
```

Le relevé renvoie neuf notices, dont huit absentes de la première liste.
Six concernent des modèles murins. Les trois notices humaines correspondent
à deux études. [GSE357974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE357974)
inclut des cellules issues de patients et est exclue. Les deux notices de
l’autre étude ne documentent pas, au niveau des métadonnées consultées,
de contraste admissible sur lignées avec des répétitions indépendantes.
Q4 reste non mesurable. Aucun fichier de mesures n’a été téléchargé.

### Vérification d’un atlas A549 hors de la fenêtre de décembre — 9 décembre 2026

[GSE345058](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE345058)
(PRJNA1483600, public le 26 août 2026) déclare quatre lots biologiques
traités à des moments distincts et des témoins non ciblants sur la lignée
A549. Les 32 entrées correspondent aux voies de séquençage de ces quatre
lots. Le lot est l’unité indépendante à vérifier pour le découpage.

Le [dépôt Zenodo v2](https://zenodo.org/records/21970895) est sous CC BY 4.0
et couvre des tables préparées pour reproduire les figures. Les droits de
réutilisation des matrices de comptage GEO restent à établir séparément.
La publication avant la révision CellGemma et l’absence de preuve
d’indépendance vis-à-vis des corpus d’entraînement empêchent l’admission.
Les matrices et leurs empreintes restent à vérifier si ces points sont
résolus. Aucun fichier de mesures n’a été téléchargé.

### Recoupement avec le rapport d’entraînement — 9 décembre 2026

La recherche des identifiants PRJNA1483600 (GSE345058) et PRJNA1304523
(GSE306429) dans le texte indexé du rapport CellGemma ne renvoie aucune
occurrence. La figure A.1 présente des volumes agrégés par corpus. Les
versions exactes des corpus et un manifeste des accessions effectivement
retenues pour le pré-entraînement n’ont pas été identifiés dans ce rapport.
[Rapport CellGemma, figure A.1](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf#page=48)

scBaseCount est mis à jour en continu. Son catalogue documente les
métadonnées d’accession, mais un relevé de son état courant ne suffit pas
pour reconstituer la sélection utilisée par CellGemma. Le recoupement des
deux candidates reste indéterminé et leur statut ne change pas.
[Documentation scBaseCount](https://github.com/ArcInstitute/arc-virtual-cell-atlas/blob/main/scBaseCount/README.md)

### Criblage ArrayExpress hors GEO — 9 décembre 2026

L’API de la collection ArrayExpress a été interrogée par date de publication,
du 2 au 9 décembre inclus, sans filtre de mots-clés
(`/biostudies/api/v1/ArrayExpress/search?release_date=AAAA-MM-JJ`).
Elle a fourni 24 notices, réparties par jour en 6, 2, 3, 1, 0, 3, 6 et 3
résultats. Les titres ont été examinés et les métadonnées des deux études
de réponse transcriptionnelle les plus proches ont été contrôlées.
[Collection ArrayExpress](https://www.ebi.ac.uk/biostudies/arrayexpress)

- E-MTAB-15424 déclare du RNA-seq en masse.
  [Notice ArrayExpress](https://www.ebi.ac.uk/biostudies/ArrayExpress/studies/E-MTAB-15424)
- E-MTAB-15088 déclare du RNA-seq à lectures longues. La notice ne
  documente pas de mesure d’expression à l’échelle de la cellule.
  [Notice ArrayExpress](https://www.ebi.ac.uk/biostudies/ArrayExpress/studies/E-MTAB-15088)

Aucune nouvelle piste admissible n’a été identifiée dans cette fenêtre.
Seules les métadonnées publiques ont été consultées.

### Criblage Zenodo hors GEO — 9 décembre 2026

L’API publique Zenodo a été interrogée sur les jeux publiés du 2 au 9 décembre
avec les termes `Perturb-seq`, `CROP-seq`, `single-cell perturbation`
ou `scRNA-seq` associé à `cell line` ou `drug treatment`. La requête
renvoie quatre notices.

| Notice | Conclusion du criblage |
| --- | --- |
| [24800660](https://zenodo.org/records/24800660) | Mesures sur organoïdes épidermiques, hors du périmètre des lignées retenu. |
| [24780440](https://zenodo.org/records/24780440) | Archive de résultats CellDatum avec des témoins provenant du jeu d’entraînement Virtual Cell Challenge 2025, déjà exclu. |
| [24950230](https://zenodo.org/records/24950230) | Audit secondaire fondé sur Tahoe-100M et des contrastes GEO préexistants. La date de publication de l’audit n’établit pas l’indépendance des mesures sources. |
| [24874726](https://zenodo.org/records/24874726) | Archive de code et de résultats de modélisation. La notice ne documente pas de contraste admissible sur lignée. |

Aucun jeu admis. Aucun fichier de mesures téléchargé.

### Criblage Figshare hors GEO — 9 décembre 2026

L’API publique Figshare a été interrogée pour les notices publiées du 2 au
9 décembre avec trois recherches. Les résultats triés par date étaient
limités à 30 par recherche. `Perturb-seq` a renvoyé 5 notices,
`single-cell perturbation` a atteint la limite de 30, et
`single-cell drug response` en a renvoyé 13. Les listes se recoupent.
[Documentation de l’API Figshare](https://docs.figshare.com/v2/)

| Notice | Conclusion du criblage |
| --- | --- |
| [32743536 v4](https://doi.org/10.6084/m9.figshare.32743536.v4) | La version de décembre publie des résultats sélectionnés d’une étude parue en juillet. La provenance et l’indépendance des mesures sources restent à établir. [Article](https://doi.org/10.12688/wellcomeopenres.26913.1) |
| [35217133 v1](https://doi.org/10.6084/m9.figshare.35217133.v1) | Tables supplémentaires HiGPA. La notice ne suffit pas à identifier les mesures sources et leurs répétitions. |
| [35249596 v1](https://doi.org/10.6084/m9.figshare.35249596.v1) | Compilation comprenant des données cliniques et des séries préexistantes, exclue du test. |

Aucune de ces notices n’établit l’admissibilité d’un jeu. Seules les
métadonnées publiques ont été consultées.

La requête `single-cell perturbation` a ensuite été paginée. Elle renvoie
37 notices distinctes dans la fenêtre, dont sept en deuxième page. Leurs
titres n’ont révélé aucune série de mesures répondant aux critères du test.

Le relevé des versions confirme que le dépôt Figshare 32743536 était déjà
public le 19 juin 2026. La version 4 de décembre liste trois fichiers
complémentaires et aucune matrice d’expression par cellule. La notice 35217133
liste un seul classeur de tables supplémentaires, sans accession source dans
ses références. La publication en décembre de ces compléments n’établit
pas l’indépendance des mesures. Aucun fichier n’a été téléchargé.
[Figshare 32743536 v1](https://api.figshare.com/v2/articles/32743536/versions/1) ·
[Figshare 35217133 v1](https://doi.org/10.6084/m9.figshare.35217133.v1)

Le [préprint HiGPA du 8 décembre](https://doi.org/10.64898/2026.12.07.771289)
confirme une mesure d’expression ciblée en masse. Cette ressource reste hors
du criblage unicellulaire retenu pour Q4. Sa date récente ne résout pas
cette différence de mesure.

### GSE345058 : absence vérifiée des corpus d’entraînement — 10 décembre 2026

Le recoupement du 9 décembre restait indéterminé faute de manifeste. Il est
repris ici par la voie inverse : vérifier que le jeu est absent de chaque
corpus déclaré, plutôt que reconstituer la sélection de CellGemma.

| Corpus | Vérification | Résultat |
| --- | --- | --- |
| Date de publication | Les 64 runs SRA de PRJNA1483600 (SRP713562) sont publics depuis le 1er juillet 2026, la série GEO depuis le 26 août 2026. | Postérieure à la dernière version publique de scBaseCount. |
| scBaseCount | Deux versions publiées : 2025-02-25 et 2026-01-12. Catalogue humain de la version 2026-01-12, modifié le 26 juin 2026, 35 259 échantillons. | Aucune des 64 expériences SRX, ni le projet, ni la série. |
| CZ CELLxGENE | Les 414 collections publiques de l’API de curation. | Aucune occurrence de l’accession ni du projet, aucune collection A549. |
| Human Cell Atlas | Portail de données, recherche par accession GEO et par titre. | Aucun projet. |
| Réglage fin | Les dix jeux nommés par le rapport CellGemma. | GSE345058 n’en fait pas partie. |

La fiche du modèle décrit le pré-entraînement comme portant sur des profils
non perturbés. Cette affirmation n’est pas retenue comme preuve : le rapport
ne décrit aucun filtrage de scBaseCount, et le catalogue de scBaseCount
renseigne le champ `perturbation` pour 32 271 échantillons humains, dont des
cribles CRISPR. La conclusion repose donc sur l’absence vérifiée, pas sur
cette description.

**Risque résiduel** : CellGemma pourrait avoir utilisé une copie interne de
scBaseCount plus récente que la version publique. Le rapport cite la
ressource publique et ne mentionne pas de copie interne. Ce risque ne peut
pas être exclu et sera rappelé avec tout résultat Q4.

**Statut de GSE345058 : admissible sous réserve.** L’indépendance vis-à-vis
du développement de CellGemma est documentée. L’usage pour Q4 dépend encore
de la licence des matrices GEO, du nombre de lots et de témoins, et de la
lecture de la sortie du modèle, à vérifier avant le protocole.

Empreintes SHA-256 des fichiers consultés, conservés hors du dépôt :
- rapport CellGemma (PDF du 1er décembre 2026) :
  `2f2e085527f7a0a925aa0cc0222b9aecd1cfa3628cf0afda2b332fe3b2c801ff`
- catalogue humain scBaseCount 2026-01-12 (`sample_metadata.parquet`) :
  `0f2531e3243d5b31d00b6b8138164cffc8ce3eba63799dcdaee33a3d032991e4`
- liste des runs SRA de PRJNA1483600 :
  `f59e5620d7a4550f700242120166fe0192dd8c02e1b3fdb88bd4b47174a2cb82`
- liste des collections CZ CELLxGENE :
  `ca68527332e21628ac5d2fa4814b7c7250929f7bb42f1f0bce0ded5f3ca29ff1`

[Catalogue scBaseCount](https://storage.googleapis.com/storage/v1/b/arc-institute-virtual-cell-atlas/o?prefix=scbasecount/&delimiter=/) ·
[Runs SRA](https://www.ncbi.nlm.nih.gov/sra?term=PRJNA1483600) ·
[API CZ CELLxGENE](https://api.cellxgene.cziscience.com/curation/v1/collections) ·
[Rapport CellGemma, section M.2.1](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)
