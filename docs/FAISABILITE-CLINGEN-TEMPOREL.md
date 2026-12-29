# ClinGen peut-il servir de population indépendante face à Open Targets ?

Contrôle de faisabilité du 29 décembre 2026. Il répond à la demande de mesurer une
valeur ajoutée du classement face à Open Targets sur des cas non préparés. Aucun
passage réservé n'a été ouvert, aucun modèle n'a été entraîné et aucun rang n'a été
modifié. **Verdict : le dispositif envisagé est rejeté.** Les raisons sont établies
ci-dessous, avant tout calcul de classement.

## Registre avant lecture

[ClinGen](https://clinicalgenome.org/docs/terms-of-use/), Clinical Genome Resource.
Les conditions d'utilisation lues le 29 décembre 2026 déclarent le contenu curé
« available free of restriction under the CC0 1.0 Universal (CC0 1.0) Public Domain
Dedication ». Aucune restriction d'usage commercial n'y figure. L'attribution et la
date d'accès sont demandées. Le logo ne peut pas être utilisé sans accord. Aucun
compte n'est exigé pour le fichier.

| Élément | Valeur |
|---|---|
| Fichier | `gene-validity-2026-12-29.csv`, hors Git sous `data/controle-clingen/` |
| Source | `https://search.clinicalgenome.org/kb/gene-validity/download` |
| Date de création annoncée dans le fichier | 2026-12-29 |
| Date de réception et de vérification | 2026-12-29 |
| Taille | 1 152 353 octets |
| SHA-256 | `e2fc7b34841675fcac548beb8573954116b58fa9c86288cede71dd27c1b363eb` |
| Version | aucune ; le fichier est reconstruit à la demande, seule la date d'accès fait foi |

Le fichier contient 3 773 curations gène–maladie, avec identifiant MONDO, mode de
transmission, classification et date de classification.

| Classification | Fiches |
|---|---:|
| Definitive | 2 358 |
| Limited | 562 |
| Moderate | 463 |
| Disputed | 205 |
| Strong | 86 |
| No Known Disease Relationship | 50 |
| Refuted | 49 |

## Premier obstacle : ClinGen est à l'intérieur d'Open Targets

La réponse Open Targets déjà archivée pour PAH, inscrite au
[registre](SOURCES.md) avec l'empreinte `afadf0d6…`, porte des scores pour les
sources `clingen`, `eva`, `gene2phenotype`, `genomics_england`, `reactome`,
`uniprot_literature`, `uniprot_variants`, `europepmc`, `impc` et
`clinical_precedence`. ClinGen est donc une des sources agrégées par le comparateur.

Une vérité construite à partir de ClinGen avantage Open Targets au lieu de le
désavantager. Le biais joue contre le prototype, ce qui reste acceptable : un gain
mesuré dans ces conditions serait conservateur. Mais une absence de gain ne
prouverait rien. Cet obstacle seul ne suffit pas à rejeter le dispositif.

## Deuxième obstacle, décisif : la date de classification n'est pas une date de découverte

Le dispositif envisagé consistait à figer Open Targets à la version 26.09 utilisée par
le projet, puis à prendre comme vérité les associations ClinGen classées après cette
date. Les effectifs disponibles étaient suffisants pour l'envisager.

| Coupure | Fiches postérieures | Dont Definitive, Strong ou Moderate | Dont gènes présents dans Human-GEM 2.2.0 |
|---|---:|---:|---:|
| 2026-07-01 | 168 | 119 | 27 |
| 2026-09-01 | 90 | 66 | 19 |
| 2026-10-01 | 61 | 44 | 14 |
| 2026-11-01 | 43 | 30 | 11 |

L'intersection métabolique utilise les 2 859 symboles de `genes.tsv` de Human-GEM
2.2.0, dont l'empreinte figure au registre. Reproduire avec
`python -B -m src.faisabilite_clingen_temporel`, qui vérifie les deux empreintes
avant tout décodage et n'émet aucun rang.

Le dispositif suppose qu'une classification récente désigne une association que le
comparateur ne connaît pas encore. **Cette hypothèse est fausse.** ClinGen cure des
associations déjà publiées, parfois de longue date. Le contre-exemple a été vérifié
sur une des 19 fiches retenues.

| Contrôle | Observation du 29 décembre 2026 |
|---|---|
| Fiche ClinGen | `PC` — pyruvate carboxylase deficiency disease, Definitive, classée le 2026-09-30 |
| Association dans Open Targets | `MONDO_0009949`, score global 0,8285607912680907 |
| Rang | première des 462 associations du gène |
| Sources qui la soutiennent | `eva` 0,946, `uniprot_variants` 0,936, `genomics_england` 0,936, `gene2phenotype` 0,608, `clingen` 0,608, `uniprot_literature` 0,608, `europepmc` 0,045 |

L'association la mieux classée du gène est donc déjà connue du comparateur, par six
sources autres que ClinGen. Une coupure sur la date de classification ne produit pas
une population que le comparateur ignore. Le dispositif ne mesurerait pas une
anticipation, mais une redite.

## Troisième obstacle : la version interrogeable n'est plus celle du projet

L'API publique interrogée le 29 décembre 2026 renvoie la version de données 26.12. Le
projet a figé la version 26.09, reçue le 8 décembre 2026. L'absence d'une association
dans 26.09 ne peut donc pas être établie en interrogeant l'API aujourd'hui. Toute
vérification d'absence demande la version archivée elle-même.

## Ce que ce contrôle établit

1. Une population indépendante ne peut pas être obtenue en choisissant une base
   publique d'associations gène–maladie : les principales sont déjà agrégées par
   Open Targets.
2. Une date de curation ne vaut pas date de découverte. Toute coupure temporelle
   fondée sur une date de classification est à écarter.
3. Le seul ingrédient du prototype absent de tout agrégateur reste le calcul
   mécanistique de flux. C'est sur lui, et non sur une source bibliographique
   supplémentaire, que peut reposer une valeur ajoutée.

Ce contrôle ne conclut ni à l'existence ni à l'absence d'un gain de classement. Il
écarte une façon de le mesurer.

## Dispositif de remplacement, à instruire avant tout calcul

La vérité temporelle doit venir de l'historique d'Open Targets lui-même, et non d'une
base tierce. Une association présente dans une version et absente de la précédente est
nouvelle pour le comparateur, par construction et de façon vérifiable.

Les versions archivées sont publiques sur le serveur de l'EBI, de 23.06 à 26.12,
26.09 comprise. Relevé du 29 décembre 2026 sur `association_by_datasource_direct` :

| Version | Fichiers | Taille d'un fichier | Volume estimé |
|---|---:|---:|---:|
| 26.09, état figé par le projet | 14 | 56 371 142 octets | environ 790 Mo |
| 26.12, état courant | 64 | 4 892 836 octets | environ 313 Mo |

### Ce dispositif est écarté à son tour

Les deux versions ont été récupérées et comparées le 29 décembre 2026, avec
`python -B -m src.ecart_versions_opentargets` dans l'environnement
`requirements-opentargets.txt`. Les 14 fichiers de 26.09 et les 64 de 26.12 ont tous
été ouverts avec succès, pour 7 522 466 et 4 618 685 lignes.

| Mesure | Valeur |
|---|---:|
| Couples cible–maladie distincts, 26.09 | 7 225 847 |
| Couples cible–maladie distincts, 26.12 | 4 367 603 |
| Couples de 26.12 absents de 26.09 | 621 292 |
| Dont soutenus par une source autre que ClinGen | 621 279 |
| Dont portant sur un gène de Human-GEM | 111 399 |
| Périmètre comparable | non |

La version récente compte 2 858 244 couples de moins que l'ancienne. Le détail par
source montre que l'écart ne vient pas du savoir mais d'une réorganisation.

| Source | 26.09 | 26.12 | Variation |
|---|---:|---:|---:|
| `impc` | 3 498 650 | 461 417 | −86,8 % |
| `cancer_gene_census` | 91 572 | 74 341 | −18,8 % |
| `clinical_precedence` | 106 998 | 88 110 | −17,7 % |
| `gwas_credible_sets` | 1 107 646 | 1 287 340 | +16,2 % |
| `eva` | 39 247 | 39 371 | +0,3 % |
| `clingen` | 3 958 | 4 035 | +1,9 % |
| `gene2phenotype` | 4 745 | 4 782 | +0,8 % |
| `orphanet` | 6 681 | 6 703 | +0,3 % |

Trois conclusions, dans l'ordre de gravité.

1. **Le périmètre a changé.** La source `impc` perd 86,8 % de ses couples. Un couple
   absent de 26.09 peut donc refléter une réorganisation et non une découverte. Le
   programme refuse de qualifier l'écart et renvoie « données insuffisantes ».
2. **Les 621 292 couples « nouveaux » sont dominés par `gwas_credible_sets`**, qui
   gagne 179 694 couples. Ce ne sont pas des associations gène–maladie curées.
3. **L'apport curé réel sur trois mois est minuscule.** Les sources curées humaines
   varient de +0,3 % à +1,9 % : ClinGen gagne 77 couples, ClinVar 124, Orphanet 22,
   Gene2Phenotype 37. Même avec un périmètre comparable, une fenêtre de trois mois
   ne fournirait que quelques centaines de couples avant filtre métabolique et
   avant exclusions.

Élargir la fenêtre augmenterait le volume mais ferait entrer des associations
présentes dans la version 26.09 que le projet a consultée. Le dispositif temporel
est donc écarté dans les deux variantes testées.

### Points qui resteraient à établir si ce dispositif était repris

1. **Dépendance nouvelle.** Ces fichiers sont au format Parquet. Aucun lecteur n'est
   installé et le projet ne dépend aujourd'hui que de la bibliothèque standard, de
   NumPy et de SciPy. Décider si cette dépendance est acceptable, et la figer.
2. **Volume réel.** Compter les couples cible–maladie présents dans 26.12 et absents
   de 26.09, puis l'intersection avec les 2 859 gènes de Human-GEM. Un écart de trois
   mois peut ne laisser que quelques cas. Le compte doit précéder toute décision.
3. **Exclusions.** Écarter les gènes exposés au criblage topologique historique, les
   cas d'intégration, les comparateurs et les gènes dont l'identité du tirage
   préliminaire reste indéterminée.
4. **Préenregistrement.** Si le volume suffit, commiter le plan avant tout calcul :
   population, exclusions, graine, bras comparés, mesure principale, seuils de
   couverture et règle de non-mesurabilité. Sceller ensuite le test séparément du
   développement, puis un seul passage.

## Ce qu'il faut retenir pour la mesure de valeur ajoutée

Deux dispositifs ont été instruits et écartés le même jour, l'un sur les dates de
curation ClinGen, l'autre sur l'historique des versions d'Open Targets. Les deux
cherchaient une population d'associations que le comparateur ignore. Cette voie est
fermée : les bases curées sont déjà dans Open Targets, et leur croissance trimestrielle
est trop faible pour une validation.

La question doit donc changer de forme. Mesurer une valeur ajoutée ne demande pas une
association que le comparateur ignore. Il suffit d'une tâche de **classement** où la
réponse est connue des deux bras : pour une maladie donnée et un ensemble de gènes
candidats, le profil mécanistique fait-il remonter le gène causal plus haut
qu'Open Targets seul ? C'est le dispositif déjà prévu par le projet, la différence
appariée entre le bras D et le bras C.

L'indépendance requise n'est alors plus celle de la population face au comparateur,
mais celle des cas face au **réglage** du prototype. Le blocage réel est donc celui
déjà consigné : l'identité des trente gènes du contrôle préliminaire n'est pas
établie, et les 178 gènes du réservoir ont tous été exposés au criblage topologique.

Reste la question que le précontrôle pose lui-même, et qui n'a pas été tranchée :
une exposition **topologique** vaut-elle exposition au **résultat de classement** ?
Connaître la place d'un gène dans le réseau métabolique n'est pas avoir consulté le
rang des maladies qui lui sont associées. Y répondre par écrit, avec les preuves
disponibles, conditionne la suite. Aucune mesure ne doit être lancée avant.
