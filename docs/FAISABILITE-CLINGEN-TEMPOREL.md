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

1. ClinGen ne fournit pas à lui seul une population indépendante face à Open Targets.
2. Une date de curation ne vaut pas date de découverte. Toute coupure temporelle
   fondée sur une date de classification est à écarter.
3. Le calcul mécanistique de flux est une piste à comparer à une règle simple.

Ce contrôle ne conclut ni à l'existence ni à l'absence d'un gain de classement. Il
écarte une façon de le mesurer.

## Comparaison descriptive des archives

Une association absente de la version précédente peut aussi résulter d'un
changement de périmètre, de source ou d'identifiant.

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
source montre de fortes variations de couverture dont la cause reste à établir.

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
2. **Une variation nette ne compte pas les entrées.** Pour
   `gwas_credible_sets`, +179 694 est le solde des entrées et sorties.
   Il ne dit pas quelle fraction des 621 292 couples cette source soutient.
3. **Même réserve pour les sources curées.** Les soldes de ClinGen (+77),
   EVA (+124), Orphanet (+22) et Gene2Phenotype (+37) ne plafonnent pas
   le nombre d'ajouts. Un couple peut déjà exister dans une autre source.
   Les totaux seuls ne permettent donc pas de conclure à un manque de cas.

Le périmètre instable suffit à suspendre la validation temporelle.
Le lecteur Parquet est fixé dans [les dépendances](../requirements-opentargets.txt).
Le comptage historique reste descriptif. Avant toute réutilisation, établir
le registre complet des fichiers archivés et contrôler leurs empreintes.

## Décision de méthode du 29 décembre

Le [protocole de classement](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md)
ordonne des **maladies candidates pour un variant**. Inverser le sens pour
classer des gènes par maladie demanderait un autre protocole. B utilise
Open Targets seul. C ajoute ClinVar. Dans le [contrôle métabolique](plans/CONTROLE-CLASSEMENT-METABOLIQUE.md),
D ajoute le signal simulé à C. D − C isole l'apport de ce signal et reste
la comparaison principale proposée. D − B compare l'ensemble à Open Targets
et reste secondaire. Aucun de ces écarts ne mesure la découverte d'une
thérapie absente des bases.

### Que sait-on de l'exposition historique ?

**Une exposition à la topologie seule ne démontre pas une consultation
des rangs.** Elle peut cependant biaiser le choix des gènes ou des règles.
Voici les éléments disponibles avant toute nouvelle mesure.

- Le commit `163a98a` et les [sections 13 et 14](plans/PROTOCOLE-MOTEUR-1-VERS-3.md)
  décrivent un contrôle de pertes sur trente gènes, puis un criblage de
  980 gènes. Le critère de perte a servi à choisir les comparateurs du
  calcul de flux. Ces vingt comparateurs et les six cas d'intégration
  restent exclus. Ce commit ne fournit aucun rang comparé à Open Targets.
- Le [précontrôle](plans/PRECONTROLE-STRATE-METABOLIQUE.md) rattache les
  178 gènes restants au périmètre reconstitué du criblage. Il ne prouve
  pas que les résultats individuels n'ont servi à aucun choix ultérieur.
- Le 29 décembre, `python -B -m src.audit_controle_graphe` retrouve
  119 identifiants distincts et zéro commun aux quatre ordres plausibles
  pour la graine 42. Aucune perte ni réponse recalculée. La graine seule
  ne restitue pas la liste historique. L'union des quatre tirages ne
  garantit pas de couvrir l'ordre réellement utilisé.

**Décision pour les 178 gènes** — conserver la suspension. Un cas serait
admissible si les traces établissent que seuls ses attributs structurels
ont été consultés, sans sélection sur ses pertes, ses rangs ou sa vérité
pour régler la règle. Exclure les cas de réglage et laisser hors évaluation
ceux dont l'usage reste inconnu. Retrouver la liste originale ou une trace
de tirage déterministe avant de réexaminer ce réservoir. À défaut, chercher
une population distincte. La provenance des profils par maladie et les
contrôles négatifs restent nécessaires même si cette liste est retrouvée.
Aucun nouveau tirage, aucun passage sur les 120 cas réservés.
