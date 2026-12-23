# Revue des technologies candidates

Les six technologies nommées le 4 décembre 2026 et pas encore couvertes par le registre
des sources. Objet : savoir ce que chacune prend en entrée, ce qu'elle produit, sous
quelle licence, et si elle s'enchaîne avec les autres.

Vérifié le 8 décembre 2026 aux sources officielles. Ensembl VEP avec
AlphaMissense et Open Targets ont été interrogés via leurs interfaces
distantes. L'essai et ses limites sont documentés ci-dessous pour Q1 et Q5.

## Tableau de synthèse

| Technologie | Licence | Entrée | Sortie | Moteur | Maintenue |
| --- | --- | --- | --- | --- | --- |
| AlphaGenome 2 | API hébergée, recherche non commerciale | séquence ADN, type cellulaire | effets régulateurs par type cellulaire | 1 | oui, nov. 2026 |
| AlphaMissense | code Apache-2.0, prédictions CC BY 4.0 | substitution d'acide aminé | score de pathogénicité | 1 | dépôt figé depuis mars 2024 |
| Exomiser | **AGPL-3.0** | VCF + termes phénotypiques | gènes classés par vraisemblance | 1 | oui, v15.1.0 |
| DeepRare | CC BY-NC 4.0 | phénotypes, variants | hypothèses avec raisonnement traçable | 1 | oui, avr. 2026 |
| Open Targets | Apache-2.0 | gène, maladie, médicament | associations cible–maladie–médicament | 2 | oui |
| GenoSiS | **aucune licence déclarée** | génotypes à l'échelle d'une biobanque | cohortes de patients similaires | comparaison de cohortes, complément du moteur 1 | dernier dépôt avr. 2024 |

> **Version commerciale (note du 23 décembre 2026).** AlphaGenome 2 et DeepRare ne sont appelés
> nulle part dans le code et n'entrent pas dans le produit. La version commerciale ne repose que sur
> des briques sous licence permissive : AlphaMissense (prédictions CC BY 4.0), Open Targets
> (Apache-2.0). Si l'une des deux devient utile au produit, il faudra d'abord l'accès commercial
> d'AlphaGenome ou l'accord des auteurs de DeepRare.

## Trois obstacles à traiter avant tout usage

### 1. Exomiser est sous AGPL-3.0, et ce dépôt est sous tous droits réservés

C'est le point le plus lourd de cette revue.

L'AGPL prévoit des obligations de mise à disposition du code source correspondant
pour une version modifiée utilisée à distance. Le périmètre du code couvert dépend
de l'intégration et de sa mise à disposition. Un essai hors ligne suffit pour le
sprint. Une éventuelle intégration réseau fera l'objet d'une revue juridique.

Trois options, à trancher avant d'écrire la moindre ligne d'intégration :

- appeler Exomiser comme **processus séparé**, en ligne de commande, sans lier son code
  au nôtre, et ne jamais exposer ce processus à travers un service en réseau ;
- l'utiliser uniquement **hors ligne**, pour produire des résultats d'étude, sans qu'il
  fasse partie d'un produit ;
- l'écarter et retenir une solution sous licence compatible.

Tant que ce choix n'est pas fait, Exomiser ne doit pas être intégré. La frontière exacte
entre « processus séparé » et « œuvre dérivée » relève du droit, pas de la technique :
la question doit être posée avant, non après.

### 2. GenoSiS n'a pas de licence, et demande des données que nous n'avons pas

Le dépôt de référence ne contient aucun fichier de licence. Sans licence explicite, le
code reste sous le droit d'auteur par défaut : aucun droit d'usage, de modification ou
de redistribution n'est accordé. Il n'est donc pas utilisable, même pour la recherche,
sans accord écrit des auteurs.

L'article publié en 2026 est sous CC BY 4.0, mais cela couvre le **texte**, pas le code.

S'ajoute un obstacle de fond : l'outil cherche des patients génétiquement proches à
l'échelle d'une biobanque. Il suppose donc une cohorte de milliers de génomes, que ce
projet n'a pas et ne cherchera pas à obtenir. Son intérêt est réel mais hors de portée
du sprint.

**Conclusion : écarté, pour licence et pour données.** À noter dans la décision du
18 décembre comme une piste fermée, avec sa raison.

### 3. AlphaGenome 2 et les possibilités d'exécution locale

Aucun poids public n'a été identifié pour une exécution locale. Le préprint annonce
leur publication avec l'article final et signale des prédictions pré-calculées.
Le modèle est accessible via une API avec clé. Google Cloud documente aussi
un déploiement sur un endpoint propre au projet.

Trois conséquences :

- toute donnée soumise **quitte la machine**. Compatible avec notre règle uniquement
  parce que nous n'utilisons que des données synthétiques. Cette contrainte doit rester
  écrite noir sur blanc ;
- la reproductibilité ne nous appartient pas. Le service peut changer de version ou
  fermer, et un résultat ancien devient invérifiable. À documenter avec la date de
  chaque appel ;
- l'usage commercial relève d'un autre régime, en accès restreint, dont le tarif n'est
  pas public.

Les chiffres d'amélioration annoncés proviennent de l'évaluation interne de l'éditeur.
Ils n'ont pas valeur de validation indépendante, et cette revue ne les reprend pas.

## Les trois technologies directement exploitables

### AlphaMissense

Le code est sous Apache-2.0 et, contrairement à ce qu'on lit souvent, **les prédictions
sont sous CC BY 4.0** : pas de restriction non commerciale. C'est la licence la plus
confortable de toute la liste.

Deux réserves. Le dépôt n'a pas bougé depuis mars 2024 : l'outil est stable, pas
abandonné, mais il ne suivra pas les évolutions des bases de référence. Et sa portée est
étroite : uniquement les substitutions d'un acide aminé par un autre. Il ne dit rien des
variants qui n'affectent pas directement une protéine, ni des grands remaniements.

Les auteurs précisent eux-mêmes que l'outil n'est pas validé pour un usage clinique.

### Open Targets

Sous Apache-2.0, maintenue, interrogeable sans installation. C'est la brique naturelle du
moteur 2 : passer d'un gène à des cibles et à des médicaments, avec un niveau de preuve
attaché.

C'est la seule technologie de la liste à couvrir le moteur 2, ce qui la rend
structurante. La licence des jeux de données qu'elle agrège reste à vérifier source par
source avant de les réutiliser, car elle diffère de celle de la plateforme.

### DeepRare

Sous CC BY-NC 4.0 : usage de recherche autorisé, usage commercial exclu. Le dépôt est
actif. Son intérêt propre est la **traçabilité du raisonnement**, qui rejoint directement
notre exigence de documentation.

Une réserve de méthode, importante. C'est un système à base de modèles de langage
coordonnant de nombreux outils. Notre règle est que les calculs et les règles de sécurité
sont faits par du code testé, jamais par un modèle de langage. DeepRare ne peut donc pas
produire un résultat qui engage une décision : il peut servir de **source d'hypothèses à
vérifier**, et son usage doit être cantonné à ce rôle, explicitement.

## Ce que cette revue change pour le sprint

**Q1 (compatibilité).** Pour le premier essai, Ensembl VEP fournit un identifiant
Ensembl de gène et une prédiction AlphaMissense pour un variant faux-sens. Le gène
sert de clé de jointure avec Open Targets. La référence interroge Open Targets
avec cet identifiant seul. L'essai de compatibilité et l'apport du score sont deux
questions distinctes.

**Q5 (limites).** Quatre des six technologies portent une restriction : non commerciale
pour deux, AGPL pour une, aucune licence pour une. Une seule, Open Targets, couvre le
moteur 2. Aucune ne couvre les moteurs 3 et 4.

Sur `rs334`, les 54 annotations allèle–transcrit scorées par AlphaMissense
renvoient toutes à HBB. La requête Open Targets utilise uniquement l'identifiant
Ensembl de HBB. Elle est donc identique à la référence « gène seul » et retourne
les mêmes associations. Ce résultat montre que la jointure ne modifie pas
la requête sur ce cas. L'effet du score sur la sélection d'une piste, et le
choix de l'allèle et du transcrit à retenir, restent à évaluer.

**Discordance sur HbS.** Pour `rs334`, la réponse VEP associe l'allèle
alternatif `A` sur le brin génomique GRCh38 au transcrit `ENST00000335295`
et à la substitution `E/V` au résidu 7. AlphaMissense renvoie
`likely_benign` avec un score de **0,2229**. Pour le même allèle,
[ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/variation/15333/) rapporte
`NM_000518.5(HBB):c.20A>T (p.Glu7Val)` et une classification germinale
**pathogène**, avec plusieurs soumissions et sans conflit.

La polymérisation de l'HbS désoxygénée est le mécanisme établi pour cet
allèle. La discordance montre qu'un score faible peut manquer un variant
pathogène à effet de gain de fonction dans ce cas. Elle laisse ouverte la
cause de l'erreur du modèle et sa fréquence pour d'autres variants.
[GeneReviews](https://www.ncbi.nlm.nih.gov/books/NBK1377/)

**Règle pour le moteur 1.** Croiser le score avec des preuves cliniques
versionnées sur l'allèle normalisé et le transcrit correspondant. En cas de
discordance, présenter les deux résultats avec leurs sources et leur niveau
de preuve. Quand les preuves sont insuffisantes pour une conclusion, renvoyer
« données insuffisantes ».

**Second cas de développement, PAH.** La même comparaison sur
`rs5030858` (`NM_000277.3:c.1222C>T`, `p.Arg408Trp`) retrouve l'allèle
GRCh38 `NC_000012.12:102840492:G:A` et le transcrit MANE Select
`ENST00000553106`. AlphaMissense renvoie `likely_pathogenic` à **0,9182**.
ClinVar `VCV000000577.156` classe l'allèle **pathogène**, avec revue
par un panel d'experts. Le contrôle `python -m src.check_annotation_demo
--pah-evidence` signale une concordance de catégorie.
[ClinGen, transcrit MANE](https://search.clinicalgenome.org/kb/genes/PAH) ·
[ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/variation/577/)

La chaîne du moteur 2 a aussi été rejouée sur PAH. Le mode
`python -m src.check_annotation_demo --pah --target-query` tire l'identifiant
`ENSG00000171759` de la réponse VEP vérifiée et construit la requête.
Open Targets 26.09 renvoie en première position la phénylcétonurie
(`MONDO_0009861`), avec un score agrégé de **0,8932** et **10 sources**.
Le mode `python -m src.check_annotation_demo --pah` vérifie les empreintes
et restitue les preuves de l'allèle et les associations du gène séparément.

**Alignement du 15 décembre 2026.** Le parcours synthétique
`--pah --hypothesis` part désormais d'une requête VEP par région sur les
coordonnées du VCF, comme HbS, et non plus de l'identifiant `rs5030858`.
Les deux réponses donnent dix annotations avec score, le même gène
`ENSG00000171759` et la même prédiction `likely_pathogenic` à 0,9182 ;
seule la provenance de l'annotation change. Pour la rejouer :

```powershell
$vepQuery = python -m src.check_annotation_demo --pah --vep-query
Invoke-WebRequest -Method Post -Uri 'https://rest.ensembl.org/vep/human/region?AlphaMissense=1' -ContentType 'application/json' -Headers @{Accept='application/json'} -Body ($vepQuery -join "`n") -OutFile data/ensembl116-pah-synthetique.json
python -m src.check_annotation_demo --pah --hypothesis complet
```
L'identifiant de maladie correspond à la fiche ClinGen, dont `clingen` est
aussi une source du score Open Targets. Cette correspondance vérifie la
jointure et la traçabilité, avec une source commune aux deux références.

HbS et PAH sont deux cas publics choisis pour vérifier le contrôle des sources.
Leur contraste illustre les sorties de concordance et de discordance.
Les taux d'erreur et la généralisation restent à mesurer sur un jeu indépendant.

**Couverture par moteur.** Quatre technologies sur six visent le moteur 1, celui qui
intéresse le plus le projet. Mais deux des quatre sont écartées ou contraintes, ce qui
réduit le choix réel à AlphaMissense et, sous conditions, Exomiser et DeepRare.

## Q5 — Benchmarks publiés et portée

| Outil | Résultat publié | Ce que la mesure couvre | Limite pour le sprint |
| --- | --- | --- | --- |
| AlphaMissense | AUROC **0,940** contre **0,911** pour EVE sur **18 924** variants ClinVar, avec équilibrage des classes par gène. [Cheng et al., Science](https://doi.org/10.1126/science.adg7492) | Capacité à classer des variants faux-sens bénins et pathogènes dans ce benchmark. | Une AUROC agrégée ne donne pas le taux d'erreur à un seuil donné ni la fiabilité pour un allèle précis. HbS reste un contre-exemple local documenté. |
| Exomiser | Sur **62** dossiers déjà résolus, Genomics England rapporte **44/62** résultats retrouvés au premier rang et **57/62** dans les cinq premiers. [Validation Genomics England](https://re-docs.genomicsengland.co.uk/exomiser/) | Rang des variants déjà identifiés dans ce parcours de priorisation. | La cohorte et le parcours diffèrent du nôtre. Aucun essai Exomiser n'a été exécuté dans le sprint. |
| DeepRare | Le classement en première position atteint **70,0 %** sur RareBench-MME et **72,6 %** sur RareBench-RAMEDIS, dans l'étude des auteurs. [Zhao et al., Nature](https://www.nature.com/articles/s41586-025-10097-9) | Capacité à placer la réponse attendue au premier rang dans les jeux étudiés. | Le rang ne valide pas individuellement le raisonnement ou les sources invoquées. |
| CellGemma | En moyenne sur **32 configurations**, le rapport estime **48,9 %** du signal atteignable récupéré par CellGemma contre **32,7 %** pour la réponse moyenne, selon Pearson Δ. [Rapport technique, section 4 et table A.9](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf#page=6) | Accord entre les changements d'expression prédits et observés, rapporté au signal atteignable dans le benchmark. | Ces pourcentages utilisent l'échelle normalisée des auteurs. Les configurations internes ne satisfont pas le critère de jeu externe de Q4. |
| Open Targets | La plateforme calcule un score d'association et expose ses contributions par source. [Documentation des preuves](https://platform-docs.opentargets.org/evidence) | Hiérarchisation des associations cible–maladie selon les preuves agrégées. | Le score ne mesure ni la classification d'un allèle ni la contribution de notre annotation AlphaMissense. |

Les chiffres sont issus de leurs évaluations respectives. Ils sont conservés
comme points de comparaison. Les seules mesures produites localement sont
les essais et les contrôles décrits dans le [point de sprint](plans/POINT-SPRINT.md).
CellGemma figure ici pour la question Q4. AlphaGenome 2 est traité dans la
revue de faisabilité, son évaluation publiée portant sur des effets
régulateurs hors des essais retenus. GenoSiS est écarté de ce tableau car ses
mesures portent sur la comparaison de cohortes biobanques, hors périmètre du sprint.

## Étape proposée le 8 décembre, réalisée depuis

Vérifier la jointure **Ensembl VEP + AlphaMissense → Open Targets** à partir d'un
variant public utilisé comme cas de développement, sans donnée individuelle.
Consigner la version et l'empreinte des réponses avant analyse. Examiner scPerturb
étude par étude pour Q4, en vérifiant les identifiants des études sources et les
recoupements avec l'entraînement de CellGemma. Tahoe-100M et LINCS L1000 sont exclus
du test externe.

## Premier essai de développement — 8 décembre 2026

Sur l'identifiant public `rs334`, Ensembl VEP 116 avec `AlphaMissense=1` a
renvoyé 54 annotations allèle–transcrit scorées, toutes rattachées à HBB
(`ENSG00000244734`, GRCh38). L'interrogation de `target(ensemblId: ...)` dans
Open Targets 26.09 a retrouvé HBB et annoncé 552 associations cible–maladie.
L'essai a récupéré les trois premières lignes. Les empreintes des deux
réponses sont consignées dans [SOURCES.md](SOURCES.md).
Le passage a ensuite été rejoué sans recopier l'identifiant. La commande
`python -m src.check_annotation_demo --target-query` génère la requête
GraphQL à partir de la réponse VEP vérifiée, et refuse les annotations
qui désignent plusieurs gènes. La requête générée a été envoyée à Open
Targets et a produit une réponse dont le SHA-256 est identique à la réponse
archivée.

Le parcours a aussi été exécuté sur un VCF synthétique GRCh38 contenant un
génotype hétérozygote fictif `0/1` pour l'allèle public HbS. Ensembl a reçu
uniquement les champs du variant, sans le nom ni le génotype de l'échantillon.
VEP avec AlphaMissense a renvoyé 18 annotations scorées pour HBB. La requête
Open Targets construite à partir de cette réponse a retrouvé HBB sans
ressaisie. **Q1 atteint son seuil d'une chaîne fonctionnelle** sur ce cas.
Le résultat montre l'interopérabilité sur ce seul locus, préparé d'avance,
et ne la démontre pas au-delà. La contribution du
score AlphaMissense au classement des pistes reste à évaluer.

**Moteur 2 (provenance des associations).** Le même parcours en mode
`--source-scores` a récupéré la version déclarée par Open Targets
(26.09) ainsi que les identifiants et scores des sources composant chacune
des trois associations affichées. Les trois lignes comportent respectivement
10, 7 et 6 sources. Le rejeu de la requête a produit la même empreinte.
Le contrôle renvoie `{"statut": "données insuffisantes"}` si une association
affichée n'a aucune source. Ce statut est une réponse JSON normale.
Ces scores documentent des associations agrégées cible–maladie.
Une preuve rattachée à l'allèle HbS se vérifie séparément, comme pour ClinVar.

Les réponses HBB initiale, automatique et synthétique ont donné le même
SHA-256. Les rejeux des requêtes avec scores par source pour HBB et PAH ont
aussi retrouvé les empreintes des réponses initiales. Une copie par contenu
est conservée dans `data/`. Les empreintes dans le registre documentent
la reproduction octet pour octet lors de ces essais.

Pour rejouer ce parcours sur un poste disposant de PowerShell :

```powershell
$vepQuery = python -m src.check_annotation_demo --vep-query
Invoke-WebRequest -Method Post -Uri 'https://rest.ensembl.org/vep/human/region?AlphaMissense=1' -ContentType 'application/json' -Headers @{Accept='application/json'} -Body ($vepQuery -join "`n") -OutFile data/ensembl116-hbs-synthetique.json
$targetQuery = python -m src.check_annotation_demo --synthetic --target-query
Invoke-WebRequest -Method Post -Uri 'https://api.platform.opentargets.org/api/v4/graphql' -ContentType 'application/json' -Body ($targetQuery -join "`n") -OutFile data/opentargets2609-hbb.json
python -m src.check_annotation_demo --synthetic
```

Le contrôle local `python -m src.check_annotation_demo` vérifie les empreintes
avant de rejouer la jointure sur les réponses conservées sous `data/`. Il
compare aussi l'allèle HbS à l'entrée ClinVar via son identifiant SPDI
`NC_000011.10:5227001:T:A`. La sortie `preuves_hbs` signale une opposition
entre les classes bénignes et pathogènes, y compris les classes probables.
Une classification incertaine reste à examiner. En l'absence de preuve
pour le même allèle, le contrôle renvoie « données insuffisantes ».

## Q2 — Champs minimaux par moteur

### Moteur 1 — Comprendre

Les retraits ont été effectués sur les réponses archivées de HbS. Chaque
champ d’une ligne est requis individuellement, sauf indication contraire.

| Champ | Source | Effet de l’absence | Abstention |
| --- | --- | --- | --- |
| Assemblage, chromosome, début, fin, allèle de référence | Ensembl VEP | Le locus de l’allèle ne peut plus être confirmé. | Oui |
| Identifiant du transcrit, allèle alternatif, substitution, position protéique | Ensembl VEP | La conséquence correspondant au même allèle ne peut plus être confirmée. | Oui |
| Annotation AlphaMissense, catégorie et score | Ensembl VEP + AlphaMissense | La prédiction ne peut plus être comparée et restituée. | Oui |
| SPDI canonique | ClinVar | La preuve ne peut plus être rattachée au même allèle. | Oui |
| Classification germinale, accession versionnée | ClinVar | La classification ou sa version ne peut plus être restituée. | Oui |
| Statut de revue | ClinVar | La piste Q7 ne peut plus fournir le niveau de preuve. | Oui à la sortie Q7 |
| rsID | Ensembl VEP, réponse par région HbS | La comparaison reste disponible grâce à l’allèle normalisé. | Non pour ce contrôle |

L’absence de version ClinVar déclenchait une erreur lors du premier essai.
Après correction, elle déclenche l’abstention et fait l’objet d’un test.
Les champs requis pour une chaîne variant–gène–piste générale restent à établir.

### Moteur 2 — Sélectionner

Les retraits sur les réponses HBB et PAH ont donné le même résultat.

| Champ | Source | Effet de l’absence | Abstention |
| --- | --- | --- | --- |
| Année et mois de version | Open Targets | La version du contexte gène–maladie ne peut plus être établie. | Oui |
| Au moins une association | Open Targets | Aucun contexte gène–maladie ne peut être restitué. | Oui |
| Identifiant, nom et score de l’association | Open Targets | L’association est incomplète. | Oui |
| Au moins une source par association, avec identifiant et score | Open Targets | La provenance de l’association est incomplète. | Oui |
| Itération de version | Open Targets | L’année et le mois suffisent au contrôle de version. | Non |

### Contrôle des scores des moteurs 1 et 2 — 16 décembre 2026

Pour produire une piste, la chaîne exige des nombres JSON entre 0 et 1
inclus pour la prédiction AlphaMissense, l’association Open Targets et
chacune de ses sources. Un zéro est recevable. Une valeur nulle (`null`),
un booléen, du texte, une valeur non finie ou hors intervalle entraînent
« données insuffisantes ». Une prédiction AlphaMissense fournie avec un
score invalide bloque aussi la requête de cible pour éviter de masquer
un gène concurrent.

Le test sur manifeste synthétique modifie un seul score à la fois, aux
trois niveaux. Il vérifie la validité des entrées. Il ne mesure ni la
pertinence d’une piste ni le gain de classement.

### Moteur 3 — Simuler

| Champ | Source | Effet de l’absence | Abstention |
| --- | --- | --- | --- |
| Non établi | CellGemma | Non établi | Non établi |

### Moteur 4 — Optimiser

| Champ | Source | Effet de l’absence | Abstention |
| --- | --- | --- | --- |
| Non établi | PharmCAT et modèles PK/PD/PBPK | Non établi pour le moteur complet | Non établi |

## Faisabilité du signal phénotypique — 17 décembre 2026

Question de développement pour les moteurs 1 et 2. Peut-on décrire un cas
à partir de son variant, sans consulter la maladie attendue ni importer de
données individuelles réelles ? Revue documentaire seulement. Les trois
liens ci-dessous décrivent des ressources. Aucun fichier de données n’a
été téléchargé ou utilisé dans un calcul.

| Ressource | Ce qu’elle permet | Décision |
| --- | --- | --- |
| [Annotations HPO](https://hpo-annotation-qc.readthedocs.io/en/latest/annotationFormat.html) | Décrire les phénotypes associés aux maladies | Utilisables en principe pour comparer les candidates sous réserve des droits et de la provenance. Interdit de fabriquer le profil du cas depuis sa maladie attendue. |
| [Phenopacket Store](https://github.com/monarch-initiative/phenopacket-store) | Décrire des individus atteints de maladies mendéliennes | Écarté du projet. Les dossiers individuels restent hors périmètre, même publics. |
| [Statistiques agrégées du GWAS Catalog](https://www.ebi.ac.uk/gwas/docs/methods/summary-statistics/) | Examiner des associations statistiques variant–trait à l’échelle d’une population | Piste pour un signal biologique agrégé. Une association de population ne décrit pas les symptômes d’un individu. Couverture et indépendance inconnues. |

**Décision à ce stade.** Aucune des trois ressources ne fournit un profil
individuel indépendant admissible pour le classement. Ne pas ajouter de poids
phénotypique au score actuel. Cette revue ne démontre pas qu’aucune autre
source ne convient.

Avant tout essai de statistiques agrégées, fixer les traits quantitatifs
admissibles et exclure les libellés de maladies, leurs synonymes et les
variables qui révèlent la réponse. Vérifier les cohortes et publications
communes, la version, les droits et l’empreinte de chaque fichier. Vérifier
l’assemblage, les deux allèles et le sens de l’effet. Un rsID seul ne suffit
pas. Contrôler d’abord la couverture sur un développement disjoint après
réservation du test. Consigner les absences sans les interpréter comme
une absence d’effet.

## Références

- [AlphaGenome 2 — annonce de l'éditeur](https://deepmind.google/blog/alphagenome-2-deciphering-how-cells-read-dna-to-better-understand-disease/)
- [AlphaGenome 2 — déploiement sur Google Cloud](https://docs.cloud.google.com/gemini/platform/models/alphafold/alphagenome-2-self-deployed)
- [AlphaMissense — dépôt et licences](https://github.com/google-deepmind/alphamissense)
- [Exomiser — dépôt, AGPL-3.0](https://github.com/exomiser/Exomiser)
- [DeepRare — dépôt, CC BY-NC 4.0](https://github.com/MAGIC-AI4Med/DeepRare)
- [DeepRare — article](https://www.nature.com/articles/s41586-025-10097-9)
- [GenoSiS — dépôt, sans licence](https://github.com/kristen-schneider/genosis)
- [GenoSiS — article 2026](https://genome.cshlp.org/content/36/8/1624)
- [Open Targets — licences par source](https://platform-docs.opentargets.org/licence)
- [scPerturb — études harmonisées](https://www.nature.com/articles/s41592-023-02144-y)
