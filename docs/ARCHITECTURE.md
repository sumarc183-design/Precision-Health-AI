# Architecture — les quatre moteurs et leurs composantes

État au 17 décembre 2026. Ce document sert à **construire progressivement**, non
à décrire un système qui existerait déjà. Chaque composante y porte donc son état
réel, sa licence et le protocole qui l'évaluera — et une composante sans
protocole est signalée comme telle plutôt que présentée comme prête.

Recherche seulement : aucune composante décrite ici ne produit de prescription,
de dose ou de diagnostic, et aucune donnée familiale ou de patient réel n'entre
dans ce dépôt.

## 1. Règles qui s'appliquent à toute composante

Elles valent avant toute ligne de code, et elles ne se négocient pas composante
par composante.

1. **Un protocole adapté à sa fonction réelle.** Une composante qui prédit une
   réponse ne s'évalue pas comme une composante qui classe des pistes. Les deux
   évaluations du projet sont séparées et ne doivent jamais être confondues :
   [moteur 3](plans/PROTOCOLE-MOTEUR-3-MESURE.md) et
   [moteurs 1 et 2](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md).
2. **Une référence simple**, toujours. Une composante qui ne dépasse pas la
   référence simple est un échec, et il est écrit comme tel.
3. **Un jeu indépendant de ses données d'entraînement**, vérifié et consigné dans
   [CONTAMINATION.md](CONTAMINATION.md) avant le premier calcul.
4. **Plan commité avant tout calcul sur le test. Un seul passage.**
5. **Les calculs et les règles de sécurité sont du code testé.** Aucun modèle de
   langage ne décide d'un seuil, d'une règle ou d'une abstention.
6. **Données insuffisantes rendent une abstention nommée**, jamais une
   estimation. Le contrat de sortie est le même partout : abstention en JSON et
   code 0, incohérence d'intégrité en code 1, erreur d'usage en code 2.
7. **Chaque source porte version, licence, date et empreinte**, inscrites dans
   [SOURCES.md](SOURCES.md) avant usage.
8. **Les licences conditionnent la distribution, pas seulement l'usage.** Une
   composante sous licence contaminante est utilisable pour la recherche et
   bloquante pour une distribution ; la vérification se fait avant, pas après.

## 2. Les quatre moteurs

| Moteur | Fonction | État mesuré |
| --- | --- | --- |
| 1 — Comprendre | Rapprocher génome, données biologiques et cliniques pour formuler des hypothèses de mécanisme | **Fonctionne** sur faux-sens germinaux ; s'abstient proprement hors de son contrat |
| 2 — Sélectionner | Identifier et hiérarchiser des pistes, repositionnement et combinaisons | **Fonctionne sans hiérarchiser** : voir section 4 |
| 3 — Simuler | Prédire les réponses moléculaires, cellulaires et métaboliques | **En reconstruction** : CellGemma écarté, mesure fixée, briques décidées |
| 4 — Optimiser | Personnalisation des traitements et des doses, efficacité et toxicité attendues | **Partiel** : contrastes PharmCAT faits, PK/PD et PBPK non essayés |

Les quatre restent dans la feuille de route. Le pivot du 18 décembre porte sur
l'**architecture** du moteur 3, pas sur son abandon.

## 3. Moteur 1 — Comprendre

| Composante | Technologie | Licence, telle que consignée | État |
| --- | --- | --- | --- |
| Annotation de variant | Ensembl VEP, version 116 | Non consignée à ce jour : **à vérifier** | En service |
| Prédiction de pathogénicité | AlphaMissense | Code Apache-2.0 ; prédictions **CC BY 4.0** telles que servies par Ensembl | En service |
| Classification de référence | ClinVar | Domaine public (NCBI) | En service |
| Choix du transcrit | Règle MANE Select, en code | — | En service, testée |

**Ce qui a été exécuté.** Un VCF alimente VEP, puis l'identifiant du gène alimente
le moteur 2 sans ressaisie. Sur quinze loci tirés au hasard, la chaîne s'abstient
correctement sur les quinze, en nommant la cause, sans produire une seule piste.

**Ce qui reste ouvert.** La couverture ne porte que sur les **faux-sens
germinaux**. L'extension aux pertes de fonction, à l'épissage et aux petites
insertions-délétions est décidée pour après le verdict ; chaque type demandera
ses propres règles d'entrée, les faux-sens en ayant demandé quatre.

**Réserve de licence, corrigée.** J'avais d'abord écrit ici qu'AlphaMissense
était en CC BY-NC-SA 4.0, donc non commercial. C'est faux au regard de ce que ce
dépôt a vérifié : [SOURCES.md](SOURCES.md) et la
[revue des technologies](REVUE-TECHNOLOGIES.md) enregistrent **code Apache-2.0 et
prédictions CC BY 4.0**, telles que servies par Ensembl. Il n'y a donc pas de
réserve non commerciale sur ce point, et je ne dois pas en inventer une. La
licence de VEP lui-même n'est pas consignée : elle reste à vérifier et à
inscrire, comme toute source.

## 4. Moteur 2 — Sélectionner

| Composante | Technologie | Licence, telle que consignée | État |
| --- | --- | --- | --- |
| Associations gène–maladie | Open Targets Platform 26.09 | **Conditions par source**, selon le catalogue de la plateforme | En service |
| Classement propre | — | — | **N'existe pas** |

**Le constat à ne pas masquer.** Le moteur 2 ne hiérarchise rien par lui-même.
La requête demande les trois premières associations d'Open Targets et les
restitue dans l'ordre reçu, qui est l'ordre du score d'Open Targets. Comme elle
ne porte que le gène, deux variants différents du même gène reçoivent les mêmes
maladies dans le même ordre.

**Conséquence sur la feuille de route.** La valeur ajoutée des moteurs 1 et 2 ne
peut pas être mesurée avant d'être construite. L'ordre est : construire un
classement propre, puis le mesurer selon
[son protocole](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md), jamais l'inverse.

**Ce que la construction doit apporter.** Le moteur 2 sait quelles maladies
touchent le gène ; le moteur 1 sait ce que vaut *ce* variant ; aucun des deux
seul ne sait quelle maladie ce variant cause. Le classement propre est le
croisement des deux, et c'est le seul endroit où une valeur ajoutée est
démontrable.

## 5. Moteur 3 — Simuler, reconstruit

Cinq composantes, construites dans l'ordre et non de front. Engager des travaux
d'intégration simultanés sur toutes est explicitement exclu.

| Rang | Composante | Technologie retenue | Licence lue | État |
| ---: | --- | --- | --- | --- |
| 1 | Métabolique et mitochondriale | Human-GEM + COBRApy | CC-BY-4.0 / **GPL-2.0 ou LGPL-2.1, au choix** | Première brique retenue |
| 2 | Perturbations chimiques, combinaisons, repositionnement | MAP | MIT | Premier candidat retenu |
| 3 | Simulation cellulaire et transcriptomique | Tahoe-x1 70M | Apache-2.0, code et poids | Gardée en feuille de route |
| 4 | Modélisation de réseaux biologiques | — | — | Non engagée |
| 5 | Fusion des preuves et personnalisation | Construite ici même | — | Section 7 |

Non abandonnés mais non engagés : **Zo-1** (accès restreint, son dépôt public ne
contient aucun code), **STATE** (licence non reconnue par l'API GitHub, donc non
vérifiable en l'état), **CPA** et **chemCPA**.

### 5.1 Première brique — contraintes du moteur 1 vers le moteur 3

C'est le premier travail de communication entre moteurs, et il est plus
intéressant que l'ajout d'un modèle : il relie une preuve génomique à une
conséquence métabolique calculable.

Son protocole, écrit le 17 décembre 2026 avant toute exécution, fixe les six cas,
la règle de traduction, le balayage de l'activité résiduelle et la référence
simple : [PROTOCOLE-MOTEUR-1-VERS-3.md](plans/PROTOCOLE-MOTEUR-1-VERS-3.md).

- **Principe.** Une perte de fonction établie par le moteur 1 se traduit en
  contrainte sur la ou les réactions que l'enzyme catalyse. Le premier
  [contrôle de flux](RESULTAT-INTEGRATION-FLUX.md) utilise Human-GEM avec
  SciPy et HiGHS. La perte est simulée. Le retour par gène est disponible
  en lecture seule et ne modifie aucun classement. COBRApy reste une option.
- **Vérification.** Sur quelques cas métaboliques **bien documentés**, choisis et
  commités **avant** tout calcul, on vérifie que les modifications produites sont
  biologiquement cohérentes.
- **Réserve à porter dans le résultat, pas à écarter.** L'**activité enzymatique
  résiduelle** est incertaine : une perte de fonction n'est presque jamais une
  activité nulle. Une contrainte posée à zéro est une hypothèse, pas une mesure,
  et le résultat doit montrer ce qu'il devient quand cette hypothèse varie.
- **Réserve de licence, corrigée le 17 décembre 2026.** La première lecture, faite
  par l'API GitHub, ne donnait que **GPL-2.0** : c'était incomplet. Le fichier
  `LICENSE` du dépôt contient **deux** textes, la GPL-2.0 puis la LGPL-2.1, et le
  `setup.cfg` déclare `license = LGPL-2.0-or-later OR GPL-2.0-or-later`. COBRApy
  est donc **à double licence**, et la branche LGPL est disponible.
  - Ce que cela change : sous LGPL, un programme sous une autre licence peut
    utiliser la bibliothèque sans devenir lui-même libre. Le verrou que la
    première lecture faisait peser sur une distribution commerciale **n'existe
    pas** tel qu'il était écrit.
  - Ce que cela ne change pas : la LGPL pose ses propres obligations — citer la
    bibliothèque, permettre de la remplacer par une autre version, et ne pas
    l'incorporer statiquement sans prévoir ce remplacement. Elles sont à tenir,
    pas à ignorer.
  - Ce qui reste hors de ma portée : dire si ces obligations conviennent au modèle
    de distribution retenu n'est pas un avis que je peux donner seul. Ce qui est
    établi, c'est le fait ; l'arbitrage reste à prendre.
  - Vérifié le 17 décembre 2026 sur `setup.cfg` et sur le fichier `LICENSE`
    (SHA-256 `f545869994ddac0ef10e761fe5d2c061e483c040216d29dd81ab5ce1d2a41645`).
    **Human-GEM** est en **CC BY 4.0**, confirmé par son fichier `LICENSE.md`.
- **Seconde correction, le même jour : la contrainte existe, mais elle ne vient
  pas de COBRApy.** Lire la licence d'une bibliothèque ne suffit pas ; il faut
  lire celles dont elle dépend. `cobra` 0.32.1 exige **`swiglpk`**, qui est en
  **GPL-3.0**, et l'exige deux fois : directement, et à travers `optlang`
  (pourtant en Apache-2.0). `python-libsbml`, également exigé, est en LGPL.
  - Usage recherche local : aucune obligation déclenchée, rien n'est distribué.
  - Distribution d'un ensemble contenant cet environnement : elle emporte du
    code **GPL-3.0**, quelle que soit la branche choisie pour COBRApy.
  - Une voie sans GPL existe et n'est pas écartée : l'analyse de flux est un
    programme linéaire ordinaire, que `scipy.optimize.linprog` (BSD) résout, la
    lecture du modèle se faisant par `libsbml` (LGPL) ou directement sur le
    fichier YAML. Elle demande d'écrire ce que COBRApy fournit, et ce coût n'a
    pas été évalué.
  - **Ce point est un arbitrage, pas un constat**, et il revient à Marc : aucune
    de ces deux voies n'a été engagée le 17 décembre 2026.

### 5.2 Deuxième brique — MAP

- Entraînement complet hors de portée : Tahoe-100M, OP3 et SciPlex3, « au moins
  4 To ». La voie praticable est l'inférence depuis les poids préentraînés.
- Ces poids sont distribués par Google Drive, **sans version ni empreinte
  publiée**. L'empreinte sera donc prise au téléchargement, publiée dans
  [SOURCES.md](SOURCES.md), avec la mention que l'éditeur n'en fournit aucune.
- MAP ne dépend pas de STATE : ses 303 dépendances figées n'en contiennent
  aucune trace. Sa licence MIT tient donc seule.

## 6. Moteur 4 — Optimiser

| Composante | Technologie | État |
| --- | --- | --- |
| Pharmacogénomique | PharmCAT | Contrastes faits ; sortie muette distinguée des causes fournies |
| PK/PD | — | Non essayé |
| PBPK | — | Non essayé |

Le moteur 4 ne s'applique qu'aux variants porteurs d'annotations
pharmacogénomiques. C'est une **autre population** que celle des moteurs 1 et 2,
et cela a une conséquence directe : la valeur ajoutée des **quatre** moteurs
associés ne peut pas être démontrée tant qu'il n'existe pas un jeu où les quatre
ont quelque chose à dire sur le même cas. Ce jeu n'existe pas.

## 7. Composante de fusion des preuves

Une première fusion est exécutable avec `python -B -m src.fusion_preuves`.
Elle rejoue les deux cas synthétiques de développement sur les réponses locales
vérifiées. Elle conserve les versions, le statut de revue et les scores par
source. Elle vérifie la comparaison de catégories et signale les contributions
EVA et UniProt susceptibles de recouper les références. L’indépendance reste
non démontrée, même en l’absence de ces contributions.

| Cas | Moteur 1 | Moteur 2 | Moteur 3 |
| --- | --- | --- | --- |
| HBB | Discordance ClinVar et AlphaMissense | Association avec contributions UniProt | Données insuffisantes |
| PAH | Concordance de catégorie | Association avec contributions EVA et UniProt | Données insuffisantes |

Les deux dossiers rendent « données insuffisantes » en conservant les éléments
disponibles. Le moteur 3 exige un modèle déclaré, le même gène et le même
allèle SPDI, un témoin et six scénarios d’activité résiduelle. Un profil de
gène seul ne permet pas de rattacher une simulation à un variant. Le parcours
complet est testé sur un profil fictif. La concordance des identifiants ne
valide pas l’attribution biologique.

Cette version ne calcule aucun score global et ne modifie aucun classement.
La sélection de candidats, la participation du moteur 4, la calibration des
preuves et la mesure d’un gain indépendant restent à évaluer.

## 8. Ce que cette architecture ne prétend pas

- Elle ne démontre aucune supériorité. Elle décrit ce qui existe, ce qui est
  décidé et ce qui manque. Les démonstrations se font dans les protocoles, avec
  des jeux indépendants et des comparaisons chiffrées.
- Elle ne garantit pas que l'association des moteurs apporte quelque chose. C'est
  une hypothèse à mesurer, et les protocoles prévoient qu'elle puisse être
  réfutée.
- Elle ne couvre pas l'utilité clinique, qu'aucun travail du projet ne mesure à
  ce jour.

## 9. Références

[Décision du 18 décembre](plans/DECISION-18-DECEMBRE-2026.md) ·
[Sprint de 10 jours](plans/SPRINT-10J.md) ·
[Revue du moteur 3](REVUE-MOTEUR-3.md) ·
[Revue des technologies](REVUE-TECHNOLOGIES.md) ·
[Validation des moteurs 1 et 2](VALIDATION-MOTEURS-1-2.md) ·
[Contamination](CONTAMINATION.md) · [Sources](SOURCES.md)
