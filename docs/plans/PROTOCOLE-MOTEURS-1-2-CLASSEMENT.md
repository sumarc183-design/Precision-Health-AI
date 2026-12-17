# Protocole — classement et valeur ajoutée des moteurs 1 et 2

Version figée avant tout calcul sur le jeu d'évaluation. Toute modification
ultérieure est un nouveau commit daté, avec sa raison, et le résultat indique la
version du protocole qu'il applique.

C'est l'**objectif B** de
[l'amendement du 17 décembre](PROTOCOLE-MOTEUR-3-MESURE.md#11-amendement-du-17-décembre-2026--deux-évaluations-jamais-une) :
mesurer la capacité des moteurs 1 et 2 à produire et **hiérarchiser** des pistes
pertinentes, avec une valeur ajoutée sur les outils existants pris séparément.
L'objectif A, la prédiction du moteur 3, est mesuré ailleurs et ne doit jamais
être confondu avec celui-ci.

## 1. Le constat qui précède la mesure

**Les moteurs 1 et 2 ne produisent aujourd'hui aucun classement qui leur soit
propre.** La requête du point d'entrée demande
`associatedDiseases(page: {index: 0, size: 3})` et restitue ces trois lignes dans
l'ordre reçu. Open Targets les rend triées par son propre score, décroissant.
Vérifié sur les réponses enregistrées :

| Gène | Associations au total | Scores des trois lignes rendues |
| --- | ---: | --- |
| HBB | 552 | 0,842 · 0,813 · 0,790 |
| FA2H | 1 405 | 0,843 · 0,649 · 0,561 |
| SPR | 192 | 0,830 · 0,550 · 0,411 |
| CHST14 | 428 | 0,838 · 0,469 · 0,417 |

Deux conséquences, et elles commandent tout ce qui suit.

- **Mesurer « le classement de la chaîne » contre « Open Targets seul »
  reviendrait à comparer une chose à elle-même.** Le gain serait nul par
  construction, et un gain nul ne dirait rien.
- **La requête ne porte que le gène.** Deux variants différents du même gène
  reçoivent donc les trois mêmes maladies dans le même ordre. Un variant
  drépanocytaire et un variant bêta-thalassémique de *HBB* sont indiscernables à
  la sortie, alors que ce sont deux maladies distinctes.

Il y a donc un travail de **construction** avant tout travail de mesure. Ce
protocole fixe la mesure ; il ne fixe pas, et ne remplace pas, la construction.

## 2. Ce que les moteurs ont à apporter, séparément

La tâche mesurée est : **un variant étant donné, ranger des maladies candidates
de sorte que la maladie établie pour ce variant arrive en tête.**

| Moteur | Signal dont il dispose | Ce qu'il peut ranger seul |
| --- | --- | --- |
| 1 — Comprendre | Conditions que ClinVar associe à **ce variant** ; classe et score AlphaMissense ; transcrit MANE Select | Des maladies, mais seulement celles que ClinVar nomme |
| 2 — Sélectionner | Score d'association gène–maladie d'Open Targets | Des maladies, sans distinguer les variants du gène |
| 3 — Simuler | — | **Hors de ce protocole** (section 9) |
| 4 — Optimiser | Annotations pharmacogénomiques | **Hors de ce protocole** (section 9) |

Le point à démontrer tient en une phrase : le moteur 2 sait quelles maladies
touchent le gène, le moteur 1 sait ce que vaut *ce* variant, et aucun des deux
seul ne sait quelle maladie ce variant cause. C'est l'association qui est
censée le savoir.

## 3. Les bras comparés

Un bras est une règle de classement, écrite en code testé, jamais par un modèle
de langage. Tous les bras voient exactement les mêmes cas et la même liste de
maladies candidates.

| Bras | Règle | Ce qu'il représente |
| --- | --- | --- |
| **P** | Ordre arbitraire reproductible (graine 42) | Plancher : ce qu'obtient un classement sans information |
| **A** | Conditions ClinVar du variant seules | **Moteur 1 seul** |
| **B** | Score d'association Open Targets seul | **Moteur 2 seul**, et l'outil existant tel qu'on s'en sert aujourd'hui |
| **C** | Association des deux | **Moteurs 1 + 2** |

Le bras B est à la fois l'ablation du moteur 2 et la référence existante : c'est
ce que ferait quelqu'un qui n'aurait qu'Open Targets. C'est donc lui qu'il faut
battre, et non le plancher.

**La règle du bras C est fixée avant tout calcul** et ne se règle pas ensuite :
les maladies nommées par ClinVar pour ce variant passent devant les autres ; à
l'intérieur de chaque groupe, l'ordre d'Open Targets est conservé ; un variant
sans condition ClinVar exploitable laisse le bras C identique au bras B, et ce
cas est compté à part.

Aucun poids n'est ajusté. Un seul paramètre libre serait un réglage, et un
réglage sur le jeu d'évaluation annulerait la mesure.

## 4. Le jeu d'évaluation

**Indépendance de la vérité.** Le moteur 1 lit ClinVar. La vérité ne peut donc
pas venir de ClinVar, sans quoi le bras A serait noté sur sa propre entrée. La
source de vérité doit être une source qu'aucun moteur ne lit.

| Source envisagée | Lue par un moteur ? | Niveau | Accès |
| --- | --- | --- | --- |
| Variants alléliques d'OMIM | Non | Variant → phénotype | **Inscription requise** |
| Validité gène–maladie de ClinGen | Non | Gène → maladie | Libre |
| Orphanet | Non | Gène → maladie | Libre |

OMIM est la seule des trois au bon niveau, celui du variant. Son accès demande
une inscription : **c'est une décision de Marc, elle n'est pas prise.** Sans
elle, le repli est ClinGen, au niveau du gène seulement, et la revendication
devient plus faible — il faut alors l'écrire comme telle au lieu de la
présenter pour ce qu'elle n'est pas.

**Restriction qui rend la mesure non triviale.** Le jeu ne retient que des
**gènes porteurs d'au moins deux maladies distinctes**. Sur un gène à maladie
unique, tout classement met la bonne réponse en tête, y compris le plancher, et
les quatre bras rendent le même chiffre. Sans cette restriction, la mesure est
vide.

**Indépendance des cas.** Sont exclus : les deux variants préparés d'avance
(HbS, PAH) et les quinze loci déjà tirés. Un cas déjà lu ne mesure plus rien.

**Effectif.** Au moins **30 cas** satisfaisant la restriction. En dessous, le
résultat est publié comme **descriptif seulement**, sans conclusion sur la
valeur ajoutée. Les intervalles sur trente cas seront larges, et ils seront
publiés larges.

**Empreintes.** Chaque fichier de la source de vérité est scellé et son
empreinte SHA-256 inscrite dans [SOURCES.md](../SOURCES.md) **avant** lecture,
avec sa version et sa date, comme pour toute source du projet.

## 5. Mesure principale

**Une seule** : le rang réciproque moyen (*MRR*) de la maladie établie, sur les
cas du jeu.

- Pour un cas, si la maladie établie arrive au rang `r` (à partir de 1), le cas
  vaut `1 / r`. Si elle n'apparaît pas dans la liste candidate, il vaut 0.
- La mesure du bras est la moyenne de ces valeurs sur les cas.
- Intervalle de confiance à 95 % par rééchantillonnage, 10 000 tirages, graine
  42, comme ailleurs dans le projet.

**La liste candidate n'est plus tronquée à trois.** Les trois premières lignes
ont été choisies pour une démonstration, pas pour une mesure : avec trois
lignes, tout cas dont la bonne réponse est quatrième vaut 0, quel que soit le
bras. La liste candidate est **les 20 premières associations d'Open Targets**,
nombre fixé ici et non modifiable ensuite.

**Comparaisons publiées**, chacune avec son intervalle, sur les **mêmes cas**
et par rééchantillonnage apparié :

1. C − B : la valeur ajoutée de l'association sur l'outil existant.
2. A − P et B − P : la contribution de chaque moteur seul au-dessus du plancher.
3. C − A : ce que le moteur 2 apporte au moteur 1.

La comparaison 1 est celle qui décide. Les autres sont publiées parce que le
détail de qui apporte quoi a été demandé, et parce qu'un gain de C sans gain de
B sur P voudrait dire que l'outil existant ne sert à rien dans ce jeu, ce qui
mettrait le jeu en doute avant les moteurs.

## 6. Mesures secondaires, sans valeur de décision

- Rappel à 3, pour rester comparable au comportement actuel de la chaîne.
- Part des cas où le bras C est identique au bras B, faute de condition ClinVar
  exploitable. Une part élevée signifie que l'association n'a pas lieu, et le
  gain principal doit alors être lu en regard de cette part.
- Nombre de cas où la maladie établie est absente des 20 candidates : ces cas
  valent 0 pour tous les bras et plafonnent la mesure.

## 7. Abstention : une barrière, pas une moyenne

L'abstention ne se moyenne pas avec le classement. Un système qui range bien
mais invente des pistes quand les preuves manquent est dangereux, et une
moyenne le masquerait.

- **Bras d'abstention** : les quinze loci déjà tirés, dont le comportement
  attendu est connu et publié — aucune piste — plus des cas de référence
  dégradés à dessein : condition ClinVar retirée, transcrit MANE Select retiré,
  association Open Targets retirée.
- **Barrière** : sur ces cas, toute piste produite est un **échec**, comptée et
  publiée une par une. Aucun gain de classement ne compense un échec
  d'abstention.
- Les cas dégradés sont construits à partir des cas du jeu, et leur construction
  est écrite avant le calcul.

## 8. Décision

- **Valeur ajoutée démontrée** : la borne basse de l'intervalle de C − B dépasse
  0, **et** la barrière d'abstention de la section 7 tient.
- **Pas de valeur ajoutée démontrée** : la borne basse de C − B est sous 0. Ce
  n'est pas une preuve d'égalité, et il faut l'écrire ainsi.
- **Non mesurable** : moins de 30 cas, ou pas de source de vérité indépendante,
  ou plus de cinq cas en échec de récupération.

Un seul passage sur le jeu d'évaluation, après ce plan commité. Le résultat est
publié qu'il soit favorable ou non, comme l'a été celui de Q4.

## 9. Ce que ce protocole ne mesure pas

- **Les moteurs 3 et 4 n'y entrent pas.** Le moteur 3 est en cours de
  reconstruction et n'a pas de sortie à classer. Le moteur 4 ne s'applique
  qu'aux variants porteurs d'annotations pharmacogénomiques, qui sont une autre
  population. Leur contribution, et donc la valeur ajoutée des **quatre**
  moteurs associés, ne peut pas être démontrée par ce protocole. Elle demandera
  un jeu où les quatre ont quelque chose à dire sur le même cas, et ce jeu
  n'existe pas encore.
- **Le gain, s'il existe, portera sur le rang d'une maladie, pas sur une
  décision clinique.** Recherche seulement : aucune prescription, aucune dose,
  aucun diagnostic.
- **La contamination n'est pas nulle.** AlphaMissense a été étalonné sur des
  données proches de ClinVar : un variant présent dans ClinVar n'est pas un
  variant inédit pour lui. Cette réserve est publiée avec le résultat, et elle
  pèse sur les bras A et C, pas sur B.
- **Un classement meilleur ne prouve pas une utilité.** Il prouve un rang. Le
  passage du rang à l'utilité demande des cas où le rang change une décision, et
  ce protocole n'en fournit pas.

## 10. Ordre des travaux

Ce protocole est une mesure, et il n'a rien à mesurer tant que le bras C
n'existe pas. L'ordre est donc :

1. Construire le bras C : la règle de classement propre aux moteurs 1 et 2,
   en code testé, avec les 20 candidates au lieu de 3.
2. Constituer le jeu d'évaluation et sceller ses empreintes.
3. Lancer le passage unique et publier.

Aucune étape ne commence avant que la précédente soit commitée.

## 11. Ce qui produirait une supériorité artificielle, et ce qui l'empêche

Une mesure de valeur ajoutée se truque facilement, et le plus souvent sans
mauvaise foi : en choisissant après coup ce qui arrange. Les façons de le faire
sont connues, donc elles sont nommées ici avec leur garde-fou, et chaque
garde-fou est déjà fixé plus haut.

| Comment on fabriquerait un gain | Ce qui l'en empêche |
| --- | --- |
| Choisir les cas après avoir vu les résultats | Jeu constitué, scellé et empreinté avant lecture ; exclusions fixées (section 4) |
| Régler la règle d'association | Aucun poids libre ; la règle du bras C est écrite en section 3 |
| Changer la longueur de la liste candidate | Fixée à 20, ici, avant tout calcul |
| Ne publier que la comparaison favorable | La comparaison qui décide est nommée d'avance (C − B) ; les quatre sont publiées |
| Refaire un passage | Un seul passage, après ce plan commité |
| Prendre ClinVar pour vérité | Interdit : le moteur 1 le lit (section 4) |
| Écarter les cas difficiles | Les cas où la bonne réponse est hors des 20 valent 0 et sont comptés (section 6) |
| **Comparer au plancher plutôt qu'à l'outil réel** | Le bras B est Open Targets tel qu'on s'en sert ; le plancher P est publié à part, et ne sert jamais de référence |

Le dernier est le plus tentant et le plus trompeur : battre un ordre arbitraire
ne démontre rien, puisque personne n'utilise un ordre arbitraire. **La seule
comparaison qui vaut est celle contre l'outil existant utilisé tel quel.**

Et il reste une issue qu'un protocole ne doit pas interdire : que le gain
n'existe pas. Si la borne basse de C − B est sous 0, le résultat est publié
ainsi, sans reformulation, et l'architecture n'est pas défendue par le fait
qu'elle est la nôtre.

## 12. Traçabilité

- Constat de la section 1 : vérifié dans `src/check_annotation_demo.py`, requête
  `associatedDiseases(page: {index: 0, size: 3})`, et sur les réponses Open
  Targets enregistrées dont les empreintes sont dans [SOURCES.md](../SOURCES.md).
- Les données restent hors du dépôt.
- Décisions du 17 décembre 2026 : séparation des deux objectifs, priorité au
  gain de classement, cas de référence indépendants disposant de preuves
  suffisantes, et mesure de la contribution de chaque moteur puis de leur
  association.
