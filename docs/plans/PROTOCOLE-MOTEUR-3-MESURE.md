# Protocole — mesure du moteur 3 reconstruit

Version figée avant tout calcul sur un lot de test, quel que soit le modèle
retenu. Toute modification ultérieure est un nouveau commit daté, avec sa
raison, et le résultat indique la version du protocole qu’il applique.

Ce document ne choisit aucune technologie. Il fixe **comment on mesurera**, de
sorte que le choix du modèle, qui dépend de la réunion du 17 décembre, ne puisse
plus être suivi d’un choix de mesure.

**Portée : le moteur 3 seulement.** Ce protocole mesure la capacité du moteur 3
à prédire une réponse biologique. Il ne mesure pas, et ne doit jamais servir à
mesurer, la capacité des moteurs 1 et 2 à produire et hiérarchiser des pistes.
Ce sont deux évaluations distinctes : voir la section 11.

## 1. Pourquoi une nouvelle mesure

Le [diagnostic du 16 décembre](../REVUE-MOTEUR-3.md) a corrigé une erreur que
j’avais écrite dans trois documents : la mesure de Q4 n’était pas aveugle.

- La mesure principale de Q4, qui passe par le décodeur publié, rend **−0,15**
  pour une liste parfaite de 1 000 gènes
  ([protocole Q4, section 12](PROTOCOLE-Q4.md#limite-de-la-mesure-principale-et-signature-sans-décodeur)).
  Sur ce chemin, un score négatif ne prouve rien.
- La **signature sans décodeur**, prévue au même endroit, rend **+0,86** pour
  cette même liste parfaite, et **−0,07** pour CellGemma sur l’essai à blanc.
  Sur le test, elle rend **0,0038**, intervalle **[−0,033 ; 0,043]**.

La signature voit donc ce que la mesure principale ne voit pas. Le verdict de Q4
n’en est pas affaibli : CellGemma échoue sur les deux mesures, et sur celle qui
distingue une liste parfaite d’un tirage au sort, il échoue clairement.

**La reconstruction ne répare donc pas une mesure aveugle : elle promeut celle
qui voit.** C’est l’objet de la section 2.

## 2. Mesure principale du moteur reconstruit

La signature sans décodeur devient la **mesure principale**. Sa définition ne
change pas d’un caractère par rapport à la section 12 du protocole Q4 :

- Score d’un gène : `+(1 − rang / n)` s’il est annoncé en hausse,
  `−(1 − rang / n)` s’il est annoncé en baisse, 0 s’il est absent. Le rang part
  de 0, `n` est le nombre de gènes annoncés dans ce sens.
- Mesure : corrélation de Pearson, sur les 1 000 gènes évalués, entre ce score
  et l’écart réel à la référence, `réponse observée − réponse moyenne`.
- Une corrélation non définie ou une requête en échec compte pour 0.
- Agrégation et intervalle : moyenne par perturbation, puis intervalle de
  confiance à 95 % par rééchantillonnage, comme en section 8 du protocole Q4.

Elle est reprise telle quelle, et non réécrite, pour une raison précise : elle a
été définie **avant** d’avoir vu une sortie de test, et son étalonnage d’oracle
existe déjà. La réécrire reviendrait à se donner une mesure après coup.

**L’objection, nommée plutôt que tue.** Promouvoir une mesure secondaire en
mesure principale est une décision prise *après* avoir vu son résultat sur le
test. Trois raisons la rendent acceptable, et une quatrième la limite.

- Sa définition et son étalonnage d’oracle sont antérieurs à toute sortie de test.
- La promotion ne change aucun verdict : CellGemma échoue sur les deux mesures,
  et l’écart principal reste publié.
- Elle est déclarée ici, avant le premier test du moteur reconstruit, et non au
  moment de lire un résultat.
- **Mais** la contrepartie est stricte : rien de la forme ni des réglages de la
  mesure ne peut venir des 40 perturbations du passage unique. C’est pourquoi le
  seuil de la section 4 se lit sur le développement, et pourquoi la section 9
  refuse un second passage sur ces 40 perturbations.

Repères publiés, à rappeler avec tout résultat :

| Repère | Valeur | Origine |
| --- | ---: | --- |
| Liste parfaite de 1 000 gènes | +0,86 | développement, 11 décembre |
| CellGemma, essai à blanc | −0,07 | développement, 11 décembre |
| CellGemma, passage unique | +0,0038 | test, 13 décembre |

Le décodeur publié reste calculé et publié en **mesure secondaire**, sans valeur
de décision, pour que les résultats restent comparables à ceux de Q4.

## 3. Pourquoi une moyenne unique ne suffit pas

Le zéro du test n’est pas un silence : c’est une annulation. Sur les 40
perturbations du passage unique, aucune signature n’est exactement nulle ; elles
vont de **−0,199** à **+0,370**, 17 positives et 23 négatives.

Deux corrélations expliquent cette annulation :

| Paire | Corrélation |
| --- | ---: |
| Signature et corrélation de la référence simple | **−0,473** |
| Signature et écart principal | **+0,642** |

Autrement dit, le modèle s’en sort le mieux là où la référence simple s’en sort
le plus mal. Sur les huit meilleures signatures, la référence obtient **+0,519**
en moyenne, contre **+0,690** sur les huit plus basses.

Une hypothèse écartée en chemin, puisqu’elle était la mienne : les cinq
meilleurs noms sont le spliceosome et l’ARN polymérase II, ce que j’avais lu
comme un effet d’ampleur. Les corrélations disent l’**atypicité**, pas
l’ampleur. SLU7 le résume : seule perturbation où CellGemma dépasse la référence
(+0,138), meilleure signature (+0,370), et plus basse corrélation de référence
(+0,209).

**Conséquence contraignante.** Une moyenne unique sur un banc dominé par des
perturbations typiques ne distingue pas « aucun signal » de « du signal là où la
référence échoue » : les deux rendent zéro. La mesure du moteur reconstruit est
donc **stratifiée**, et publie au moins deux chiffres.

Réserve lourde, qui vaut pour toute cette section : ces corrélations portent sur
les 40 perturbations qui ont produit le score publié. Elles sont **descriptives,
jamais confirmatoires**. Elles motivent la forme de la mesure ; elles ne
fournissent aucun de ses réglages. D’où la section 4.

## 4. Seuil de stratification, fixé sur le développement

Le seuil porte sur la **performance de la référence simple**, et non sur une
sortie de modèle : il se calcule donc sans qu’aucun modèle existe, et sans
toucher au test.

**Règle de calcul, écrite avant le premier test.** Sur les 885 perturbations de
référence du développement, et sur les 1 000 gènes évalués, on calcule pour
chacune la corrélation entre sa réponse observée et la référence moyenne
**privée de ses propres réponses**. Ce retrait n’est pas un raffinement : sur le
test, les perturbations évaluées n’ont jamais contribué à la référence, alors
que sur le développement elles y contribuent toutes. Sans lui, la référence
prédit chaque perturbation un peu mieux qu’elle ne le ferait, et le seuil serait
trop haut.

Le seuil est le **premier tiers** de cette distribution : une perturbation est
dite à *référence faible* si la référence y fait moins bien que sur deux tiers
des perturbations de développement.

**Résultat de l’étalonnage**, obtenu par `python -m src.moteur3_etalonnage` sur
les agrégats de développement, le 16 décembre 2026 :

| Grandeur | Valeur |
| --- | ---: |
| Perturbations | 885 |
| Moyenne | +0,743 |
| Médiane | +0,783 |
| Écart-type | 0,158 |
| Minimum | −0,204 |
| Maximum | +0,960 |
| Centile 10 | +0,523 |
| Centile 25 | +0,682 |
| Centile 75 | +0,856 |
| Centile 90 | +0,897 |
| **Seuil, premier tiers** | **+0,720** |

Sur le développement lui-même, ce seuil donne 295 perturbations à référence
faible et 590 à référence forte.

**Le seuil est désormais +0,720. Il ne se règle plus.** Ni sur les 40
perturbations du test, ni sur un futur banc, ni après avoir vu un résultat.

**Du côté du test, le calcul est plus simple**, et c’est voulu : la performance de
la référence s’y mesure contre la référence de développement publiée avec Q4,
sans retrait, puisque les perturbations de test n’y ont jamais contribué. Le
retrait appliqué au développement n’existe que pour placer les deux côtés dans
cette même condition.

**Ce que le seuil ne garantit pas.** Le développement et le test sont des lots
biologiques distincts, traités à des moments distincts. Rien n’assure que la
distribution de la performance de la référence s’y ressemble, et donc rien
n’assure qu’un seuil au premier tiers du développement coupe un futur banc au
premier tiers. Sur les 40 perturbations déjà publiées, la référence obtient
**+0,672** en moyenne contre +0,743 sur le développement : la strate à référence
faible y serait plus grande qu’un tiers. C’est une conséquence acceptée, pas un
défaut à corriger — un seuil préenregistré qu’on rectifierait pour obtenir des
strates équilibrées ne serait plus préenregistré. Seule la section 6 peut
arrêter la mesure, et elle le fait en la déclarant non mesurable.

Contrôle de reproduction : la référence recalculée par ce chemin est identique,
au bit près, à celle enregistrée dans `prep.npz` lors du passage unique (écart
maximal 0 sur 29 892 gènes). Le calcul ne lit ni `test.npz` ni `score.json`.

## 5. Ce qui est publié

Pour tout modèle évalué, trois chiffres au moins, jamais un seul :

1. La signature moyenne sur la strate **référence faible**, avec son intervalle.
2. La signature moyenne sur la strate **référence forte**, avec son intervalle.
3. La signature moyenne sur l’ensemble, avec son intervalle — comparable au
   0,0038 de CellGemma.

Les trois sont publiés même quand ils sont mauvais, et le détail par
perturbation est joint, comme il l’a été pour Q4.

## 6. Effectif minimal et non-mesurable

Une strate de trois perturbations ne mesure rien. Chaque strate doit compter au
moins **10 perturbations**. En dessous, le résultat est déclaré **non
mesurable** sur ce banc, et il est publié comme tel.

Il n’est pas permis de déplacer le seuil pour atteindre cet effectif. Si un banc
ne permet pas les deux strates au seuil de +0,720, c’est le banc qui est élargi,
ou la mesure qui est déclarée non mesurable — jamais le seuil qui bouge.

## 7. Décision

Cette section ne redéfinit pas le verdict du sprint, arrêté au
[18 décembre](DECISION-18-DECEMBRE-2026.md). Elle fixe ce qu’un moteur 3
reconstruit devra montrer pour être tenu pour utile :

- **Utile** : la borne basse de l’intervalle dépasse 0 sur au moins une strate,
  et la strate concernée est nommée avant le calcul comme celle qui est visée.
- **Sans effet** : les deux bornes basses sont sous 0.
- **Non mesurable** : section 6, ou moins de 20 perturbations réellement
  évaluées, seuil repris de la
  [règle d’arrêt de Q4](PROTOCOLE-Q4.md#10-règles-darrêt). Une requête en échec
  compte pour une signature nulle, comme en section 2 ; elle ne retire pas la
  perturbation du décompte.

Viser la strate *référence faible* est légitime et doit être annoncé : un modèle
qui n’apporte rien là où une moyenne suffit déjà, mais qui apporte quelque chose
là où elle échoue, est exactement ce qu’on cherche. Ce qui n’est pas permis,
c’est de choisir la strate après avoir vu les deux résultats.

## 8. Règles qui ne changent pas

- Un seul passage sur le test, après un plan commité.
- Découpage par lot biologique, jamais par cellule.
- Absence du jeu de test des corpus d’entraînement vérifiée et écrite dans
  [CONTAMINATION.md](../CONTAMINATION.md) **avant** le premier calcul, pour tout
  modèle retenu, y compris si ce modèle est entraîné sur Tahoe-100M.
- Comparaison à la référence simple dans tous les cas, et publication des
  résultats négatifs.
- Recherche seulement : aucune prescription, aucune dose, aucun diagnostic.
  Données insuffisantes rendent une abstention nommée, jamais une estimation.

## 9. Ce que ce protocole ne règle pas

- Il ne dit pas quel modèle évaluer. Tahoe-x1, MAP, Zo-1 et les autres restent à
  départager ; la [revue du moteur 3](../REVUE-MOTEUR-3.md) en donne l’état, et
  Zo-1 demande une demande d’accès qui n’est pas faite.
- Il ne dit pas sur quel jeu. GSE345058 permet la comparaison directe avec Q4,
  ce qui est un avantage réel, mais ses 40 perturbations de test ont servi une
  fois : un second passage sur elles ne serait pas un test.
- Il ne prétend pas que la stratification sauve un modèle. Elle rend seulement
  le résultat lisible. Un modèle sans signal rendra deux zéros au lieu d’un.
- Les corrélations de la section 3 restent descriptives. Rien dans ce protocole
  ne doit être lu comme une prédiction de ce que le prochain modèle fera.

## 10. Traçabilité

- Calcul du seuil : `src/moteur3_etalonnage.py`, fonctions pures, testées dans
  `tests/test_moteur3_etalonnage.py`. Le module ne lit aucune donnée de test.
- Commande exécutée le 16 décembre 2026 :

  ```
  python -m src.moteur3_etalonnage \
    --agregats data/gse345058/derive/dev.npz \
    --prepare data/gse345058/derive/prep.npz \
    --annotations data/gse345058/GSE345058_cell_annotations.csv.gz \
    --phrases data/q6-cellgemma/snapshot/kg_sentences.json
  ```

- Diagnostic qui motive la mesure : commit `cdfbbb4`, 16 décembre 2026.
- Les données restent hors du dépôt ; leurs empreintes sont dans
  [SOURCES.md](../SOURCES.md).

## 11. Amendement du 17 décembre 2026 — deux évaluations, jamais une

Écrit après la réunion du 17 décembre, avant tout calcul sur un lot de test. Ni
la mesure principale, ni le seuil, ni la décision ne changent : cet amendement
borne ce que ce protocole mesure, et nomme ce qu'il ne mesure pas.

**On a décidé** de séparer explicitement deux objectifs d'évaluation, et de ne
jamais les confondre :

| | Objectif | Ce qui est mesuré | Où |
| --- | --- | --- | --- |
| **A** | Moteur 3 | Prédire une réponse biologique ou métabolique à une perturbation | **Ce protocole** |
| **B** | Moteurs 1 et 2 | Produire et **hiérarchiser** des pistes pertinentes, avec une valeur ajoutée sur les références existantes | Un protocole à part |

**Pourquoi cette séparation est nécessaire et pas seulement propre.** Les deux
objectifs n'ont ni la même unité, ni la même référence, ni le même jeu.
L'objectif A se mesure par une corrélation à une réponse observée, contre une
référence qui est la réponse moyenne. L'objectif B se mesurerait par un rang,
contre des références qui sont des outils existants. Une mesure unique qui
mélangerait les deux rendrait un chiffre qu'aucun des deux résultats ne pourrait
expliquer — et c'est précisément le défaut que la section 3 vient de corriger
sur une seule mesure.

**Ce que la séparation coûte.** Elle interdit d'invoquer un bon résultat sur A
pour soutenir B, ou l'inverse. En particulier : le présent protocole, même
entièrement satisfait, ne dira **rien** sur l'utilité des moteurs 1 et 2.

**État de l'objectif B.** Il n'est pas écrit ici, et son protocole est le travail
suivant. Son obstacle est connu et il est sérieux : sur quinze loci tirés au
hasard, les moteurs 1 et 2 ont produit **zéro piste**, et on ne hiérarchise pas
une liste vide. La voie décidée le 17 décembre est de ne plus tirer au hasard mais
de partir de **cas de référence indépendants disposant de preuves suffisantes**,
et d'y mesurer trois choses à la fois : la pertinence des pistes, leur classement,
et l'abstention quand elle est due. Le tirage au hasard garde sa fonction propre,
qui est de vérifier que la chaîne se tait proprement ; il ne peut pas servir à
mesurer un classement.

Cet amendement ne résout pas l'objectif B. Il refuse seulement qu'on le contourne
en comptant la mesure du moteur 3 pour les deux.

## 12. Amendement du 17 décembre 2026 avant le prochain passage

La règle ci-dessous précise le §7 et remplace la mention « sans effet ».
Après application des critères d'effectif du §6 et du §7, seule la strate
désignée avant le calcul peut justifier une conclusion positive. Si sa borne
basse est strictement positive, publier le gain avec son intervalle et le nom
de la strate. Si elle est nulle ou négative, écrire « gain non démontré ».
Si l'intervalle est entièrement négatif, signaler aussi la dégradation.
Une amélioration limitée à la strate non ciblée reste descriptive. En cas
d'intervalle invalide ou de strate cible non désignée avant le calcul,
l'expérience est non mesurable. Cette règle ne réinterprète pas Q4.
