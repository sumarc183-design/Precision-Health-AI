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

> **Amendement du 17 décembre 2026.** Une quatrième source, au niveau du
> variant et sans inscription, a été vérifiée depuis : voir la
> [section 13](#13-amendement-du-17-décembre-2026-second--une-vérité-au-niveau-du-variant-sans-inscription).
> Le tableau ci-dessus reste tel qu'il a été écrit ; il n'est plus complet.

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

## 12. Amendement du 17 décembre 2026 — l'appariement exact, gardé avec son défaut

Écrit en construisant le bras C, avant tout calcul sur un jeu d'évaluation.
L'amendement ne change ni la mesure principale, ni les bras, ni la décision : il
fixe la règle d'appariement et nomme ce qu'elle rate.

### La règle retenue

Une maladie de ClinVar et une maladie d'Open Targets sont la même si leurs
identifiants sont **identiques**, dans une ontologie que les deux sources
partagent. Le séparateur est unifié avant comparaison : Open Targets écrit
`MONDO_0012866`, ClinVar écrit tantôt `MONDO:0020989`, tantôt `mondo_0020989`,
tantôt l'identifiant nu. Les ontologies propres à ClinVar — MedGen, OMIM, MeSH —
sont ignorées faute de pouvoir les apparier ; les apparier par nom serait une
heuristique, et une heuristique est un réglage déguisé.

### Premier constat : sur un variant incertain, ClinVar ne nomme pas de maladie

Sur les quinze loci déjà tirés, **treize n'ont aucune condition portant un
identifiant partagé**. Ce n'est pas un défaut d'appariement : ClinVar y inscrit
une étiquette de remplissage, avec un MedGen seul.

| Locus | Étiquette ClinVar | Identifiants |
| --- | --- | --- |
| `tire-3115863` | « not specified » | MedGen CN169374 |
| `tire-1767973` | « Cardiovascular phenotype » | MedGen CN230736 |
| `tire-1344333` | « Inborn genetic diseases » | MedGen C0950123, MeSH D030342 |

Ces quinze loci sont le **bras d'abstention** de la section 7, pas le jeu
d'évaluation. Le bras C y est inerte, et il l'est **à juste titre** : ce sont
exactement les variants sur lesquels la chaîne s'abstient. Ce constat confirme ce
que la section 4 exigeait déjà — le jeu d'évaluation ne peut pas venir d'un
tirage au hasard, mais de variants à preuves suffisantes.

### Second constat : les deux sources ne nomment pas au même niveau

Pour *FA2H*, ClinVar dit « Hereditary spastic paraplegia » (`MONDO:0019064`) et
Open Targets dit « hereditary spastic paraplegia 35 » (`MONDO:0012866`). Les deux
désignent le même cas à des granularités différentes, et l'appariement exact les
sépare. Vérifié le 17 décembre 2026 auprès d'Open Targets, requête
`{ disease(efoId: "MONDO_0012866") { ancestors } }` : `MONDO_0019064` figure bien
parmi les **18 ancêtres** du terme d'Open Targets. Rien n'a été conservé de cette
réponse, qui sert de vérification et non de donnée ; la requête est écrite ici
pour être rejouable.

### Pourquoi la correction évidente est refusée

Apparier sur l'ascendance paraît la réponse. Elle est refusée, et la raison est
dans la liste même de ces 18 ancêtres : on y trouve « hereditary disease » et
d'autres termes très généraux. Dès que ClinVar emploie un terme vague — ce qu'il
fait souvent, voir le premier constat — un appariement par ascendance
promouvrait presque toutes les candidates, et le bras C cesserait de distinguer
quoi que ce soit.

Le seul garde-fou serait un **seuil de généralité** : jusqu'où remonter dans
l'ontologie. C'est un paramètre libre, que la section 3 interdit, et qui se
réglerait inévitablement sur le jeu d'évaluation.

### Ce que cela coûte, écrit dans le bon sens

**La mesure sous-lit notre propre système.** Un gain obtenu avec l'appariement
exact est un **plancher**, jamais un artefact de la règle d'appariement. La
direction de l'erreur est donc nommée : on peut manquer un gain réel, on ne peut
pas en inventer un. C'est la direction sûre pour une revendication de
supériorité, et c'est pourquoi la règle est gardée telle quelle.

Si cette règle est un jour relâchée, ce sera par un amendement daté **et sur un
jeu neuf**, jamais par une relecture des mêmes cas : relâcher une règle après
avoir vu un résultat est la définition même du réglage.

### Une mesure secondaire rendue plus précise

La section 6 compte « la part des cas où le bras C est identique au bras B, faute
de condition ClinVar exploitable ». Le contrôle sur les quinze loci montre que
cette inertie a **deux causes distinctes**, qui doivent être comptées séparément
parce qu'elles ne disent pas la même chose :

| Cause de l'inertie | Ce qu'elle signifie | Sur les quinze loci |
| --- | --- | ---: |
| Aucune condition appariable | Le moteur 1 n'a rien à dire sur ce cas | 13 |
| La condition est déjà première chez Open Targets | L'outil existant avait déjà raison | 2 |

La seconde est la plus importante pour la décision : si elle domine le jeu
d'évaluation, le classement d'Open Targets est déjà juste et il n'y a aucune
place pour une valeur ajoutée. Ce n'est pas un échec de l'architecture, mais
c'est une réponse, et elle doit être publiée comme telle.

## 13. Amendement du 17 décembre 2026 (second) — une vérité au niveau du variant, sans inscription

La section 4 laissait le jeu d'évaluation suspendu à une inscription à OMIM :
c'était la seule source citée au niveau du variant. ClinGen, le repli prévu, a
été vérifié libre d'accès, mais sa vérité est **gène → maladie**, et la
section 4 exige précisément des gènes porteurs de plusieurs maladies. Un gène à
plusieurs maladies ne dit pas laquelle *ce variant* cause : le repli ne pouvait
donc pas servir le jeu restreint, et la mesure restait non construisible.

**Une quatrième source a été vérifiée, pas supposée.** `humsavar.txt`, l'index
UniProt des variants humains annotés à partir de la littérature, est accessible
sans inscription et donne la maladie **par variant**.

| Fait | Valeur vérifiée |
| --- | --- |
| Accès | HTTP 200, sans compte ni signature |
| Version | Release 2026_04 du 04-Nov-2026 |
| Taille | 8 728 306 octets |
| Empreinte SHA-256 | `ab4c6908…e27f1222` (complète dans [SOURCES.md](../SOURCES.md)) |
| Licence déclarée dans le fichier | Creative Commons Attribution (CC BY 4.0) |
| Variants classés `LP/P` | 33 390 |
| Niveau de la vérité | Variant → maladie, avec identifiant OMIM (`[MIM:…]`) |

Les identifiants y sont des numéros MIM, que le moteur 2 ne sait pas apparier.
La conversion passe par le fichier de correspondances de MONDO
(`mondo.sssom.tsv`, 13 144 868 octets, empreinte `3e44d8d1…70f3b30f`), dont
l'en-tête déclare `license: unspecified` — MONDO est annoncé CC BY 4.0 sur son
dépôt, mais **le fichier ne le dit pas** : à vérifier avant toute distribution,
pas à supposer. Seules les correspondances `skos:exactMatch` sont retenues, soit
10 045 couples MIM → MONDO.

**Ce que le jeu devient, chiffré.** Sur les variants `LP/P` : 3 458 gènes ont au
moins une maladie convertie en MONDO ; **820 gènes portent au moins deux
maladies MONDO distinctes**, pour 2 166 couples gène–maladie. La section 4
demandait au moins 30 cas ; il y en a vingt-sept fois plus. **L'inscription à
OMIM n'est plus la condition qui décide si l'objectif B est mesurable.** Elle
reste une décision de Marc, mais c'est désormais un choix de confort, pas un
verrou.

**Le défaut de cette source, écrit avant de l'utiliser.** UniProt annote à
partir de la littérature, et ClinVar aussi : les deux décrivent souvent le même
variant à partir des mêmes publications. Le moteur 1 lit ClinVar, donc une part
des cas est connue d'avance par le bras A. Cette part n'est pas estimée ici et
ne sera pas devinée : avant la mesure, **la proportion de cas dont la condition
ClinVar désigne déjà la maladie de référence sera comptée et publiée**, et la
mesure principale sera rendue deux fois — sur tous les cas, puis sur le
sous-ensemble où ClinVar ne donne pas la réponse. Si les deux chiffres
divergent, c'est le second qui compte.

**Ce que cet amendement ne change pas.** La restriction aux gènes à plusieurs
maladies, l'exclusion des quinze loci tirés et des deux variants préparés, le
minimum de 30 cas, la règle de l'appariement exact de la section 12, et le
scellement des empreintes avant lecture restent inchangés. Aucune mesure n'a été
calculée sur ces fichiers : seules leur accessibilité, leur version et la taille
du jeu disponible l'ont été.

## 14. Amendement du 17 décembre 2026 (troisième) — la règle de tirage, fixée avant toute mesure

Le jeu construit à la section 13 ne souffre pas de rareté mais d'abondance :
**16 560 cas sur 818 gènes** satisfont les trois règles du protocole, une fois
retirés les dix-sept gènes déjà lus. Le chiffre est reproductible par
`python -m src.jeu_evaluation_objectif_b`, qui n'écrit rien.

Cette abondance est un problème, pour deux raisons que rien ne résout en
mesurant tout :

- **Le coût.** Chaque cas demande trois interrogations publiques — VEP, ClinVar,
  Open Targets. Seize mille cas, c'est environ cinquante mille requêtes sur des
  interfaces gratuites : ce n'est ni poli ni tenable.
- **La domination d'un gène.** Certains gènes portent des centaines de variants
  pathogènes. Sans règle, la mesure principale serait la moyenne de quelques
  gènes très annotés, et non celle du jeu.

**La règle est donc fixée ici, avant qu'aucun cas ne soit interrogé.**

1. **Un cas par gène.** Dans chaque gène, un variant est tiré au sort avec la
   graine 42, graine du projet. Un gène très annoté pèse alors autant qu'un gène
   décrit une fois.
2. **Cent vingt gènes**, tirés au sort parmi les 818 avec la même graine. Cela
   fait 360 interrogations, et quatre fois l'effectif minimal de trente que fixe
   la section 4.
3. **Le tirage est exécuté une fois.** Son résultat est scellé et son empreinte
   SHA-256 inscrite dans [SOURCES.md](../SOURCES.md) **avant** qu'un moteur ne
   lise le premier cas.
4. **Un cas tiré n'est jamais remplacé.** Si Open Targets ne rend aucune
   association, si ClinVar ne nomme aucune condition, ou si une requête échoue,
   le cas est compté comme **abstention** selon la section 7 — il n'est pas retiré
   du jeu et aucun cas de rechange n'est tiré. Remplacer un cas tombé, c'est
   choisir son jeu d'évaluation après l'avoir regardé, et c'est la plus discrète
   des huit façons de truquer la mesure recensées à la section 11.
5. **Un seul tirage.** Augmenter l'effectif après avoir vu un résultat demanderait
   un amendement daté **et** le rejet du premier tirage, pas son extension.

Ce que cette règle coûte : la mesure portera sur 120 gènes et non sur 818, donc
les intervalles seront plus larges qu'ils n'auraient à l'être. Ils seront publiés
tels quels. Ce qu'elle évite : un effectif choisi après coup, et une moyenne
dictée par les gènes les mieux décrits.

## 15. Amendement du 17 décembre 2026 (quatrième) — comment ClinVar est interrogé

Un contrôle technique de la collecte, fait sur un cas **déjà lu** et non sur un
cas tiré, a mis en défaut la façon dont le bras A devait interroger ClinVar.

**Le défaut.** La recherche était écrite par gène et changement d'acide aminé,
sous la forme `"PAH"[gene] AND "p.Arg408Trp"`. Elle rend **vingt
enregistrements**, parce que plusieurs changements de nucléotide donnent le même
changement de protéine. La règle de la section 7 — plusieurs enregistrements
valent abstention — aurait donc fait abstenir le bras A presque partout. Son
inertie aurait été la nôtre, pas celle du moteur : exactement le défaut qui avait
déjà failli rendre le bras C inerte, par un autre chemin.

**La correction.** La recherche se fait désormais par **identifiant dbSNP**, que
`humsavar.txt` donne pour chaque variant, sous la forme `rs5030858[Variant ID]`.
Un identifiant dbSNP désigne un variant précis.

**Ce que la correction coûte, compté avant la mesure.** La source de vérité ne
donne pas d'identifiant dbSNP pour tous ses variants : elle écrit « - ». Sur les
120 cas tirés, **89 en ont un et 31 n'en ont pas**. Ces 31 cas **s'abstiennent**
sur le bras A, et cette abstention est comptée et publiée, pas comblée. Chercher
autrement pour ces 31 cas — par le changement de protéine, puisque c'est la seule
autre prise — reviendrait à essayer une seconde écriture jusqu'à ce qu'une
réponde, c'est-à-dire à chercher le résultat plutôt que le variant.

Quatre-vingt-neuf cas restent très au-dessus du minimum de trente fixé à la
section 4.

**Le tirage n'a pas changé, et c'est vérifié.** Ajouter l'identifiant dbSNP aux
cas change le contenu du fichier scellé, donc son empreinte. Les 120 couples
gène–variant tirés, eux, sont **identiques** : le tirage ne dépend que du gène,
de l'identifiant du variant et de la graine. La comparaison a été faite avant de
remplacer le fichier. Les deux empreintes sont au registre, la première marquée
comme remplacée, pour qu'on ne puisse pas croire que le jeu a été retiré.

**Contrôle de bout en bout, sur un cas déjà lu.** Le cas PAH `rs5030858`, déjà
recensé dans [SOURCES.md](../SOURCES.md), rend l'enregistrement ClinVar 577, la
condition `MONDO:0009861` et vingt maladies candidates d'Open Targets. Cette
condition est **déjà première** dans l'ordre d'Open Targets : sur ce cas, le bras
C serait inerte. C'est précisément le diagnostic que la section 12 demande de
compter, et il fonctionne.

## 16. Traçabilité

- Constat de la section 1 : vérifié dans `src/check_annotation_demo.py`, requête
  `associatedDiseases(page: {index: 0, size: 3})`, et sur les réponses Open
  Targets enregistrées dont les empreintes sont dans [SOURCES.md](../SOURCES.md).
- Les quatre bras, la règle d'appariement et la mesure principale :
  `src/classement_moteurs_1_2.py`, fonctions pures, testées dans
  `tests/test_classement_moteurs_1_2.py`. Le module ne lit aucun fichier et
  n'interroge aucune interface.
- La collecte d'un cas : `src/collecte_objectif_b.py`, testée dans
  `tests/test_collecte_objectif_b.py` sans aucune requête. Le débit et les
  réessais viennent de `src/annotate_locus.py` ; aucune requête ne porte
  d'adresse de contact ni de jeton. Le module n'écrit aucun fichier.
- Le jeu d'évaluation et ses trois règles : `src/jeu_evaluation_objectif_b.py`,
  fonctions pures, testées dans `tests/test_jeu_evaluation_objectif_b.py`. Seule
  son interface en ligne de commande lit des fichiers, et elle n'en écrit aucun.
- Les données restent hors du dépôt.
- Décisions du 17 décembre 2026 : séparation des deux objectifs, priorité au
  gain de classement, cas de référence indépendants disposant de preuves
  suffisantes, et mesure de la contribution de chaque moteur puis de leur
  association.

## 17. Amendement du 17 décembre 2026 avant mesure — portée et abstention

Le tirage scellé reste inchangé. Contrairement à l'ordre annoncé au §14, le
code tire les 120 gènes puis un variant pour chacun. Le plancher P mélange
désormais les identifiants triés avec la graine 42 afin de ne pas réutiliser
les rangs Open Targets. Tous les bras reclassent ses mêmes candidates.

**Limite de la règle C.** Quand ClinVar ne cite aucune réponse attendue,
chaque bonne réponse conserve son rang ou recule du nombre de conditions
ClinVar initialement derrière elle. Même le meilleur de ces rangs ne peut
progresser. Le contraste C − B sur ce sous-ensemble sert donc à détecter une
dégradation. Il ne peut établir une découverte. Le §13 reste visible et les
deux analyses sont conservées. Aucun gain global ne renverse cette limite.

La question mesurable est la restitution d'associations déjà documentées.
Le seul critère principal reste la différence appariée de MRR C − B. Le
rappel à 3, les vérités hors liste, la couverture et l'inertie sont secondaires.
Publier les deux effectifs, tous les motifs et les quatre bras. En dessous
de deux cas, aucun intervalle. En dessous de 30, aucune conclusion de gain.
Borne basse nulle ou négative signifie gain non démontré.

Une fiche valide avec des traits mais sans correspondance exploitable garde
C = B (§3). Absence de fiche, de traits, de rsID, ambiguïté ou absence de
candidates entraîne l'abstention commune, sans remplacement. Un rapport
manquant ou un incident de service compte en plus comme échec de récupération.
Au-delà de cinq, la mesure reste descriptive. Une fausse piste sur les
contrôles négatifs invalide la barrière. Sans preuve d'indépendance ni contrôle
complet de cette barrière, aucun gain n'est autorisé.

L'indépendance doit porter sur la provenance des preuves, car UniProt
contribue aussi à ClinVar ([publication](https://doi.org/10.1093/database/baz040)).
Un simple écart de libellé ne suffit pas. Pour tester la découverte, une
expérience distincte devra disposer d'un signal indépendant des réponses
attendues, défini avant le calcul. Ne pas fabriquer ce signal à partir de
la maladie de référence. Aucun passage sur le tirage n'est autorisé par cet
amendement seul.

## 18. Contrôle de l’identité ClinVar avant mesure — 22 décembre 2026

La collecte conserve la requête unique du §15. Elle vérifie en plus que
l’identifiant interne de la fiche ESummary correspond à celui d’ESearch.
Une réponse incohérente compte comme incident technique. Parmi les renvois
du seul variant de la fiche, l’identifiant dbSNP attendu doit être présent
et unique après normalisation du préfixe `rs`. Une absence, une discordance
ou plusieurs identifiants distincts entraînent une abstention commune sans
seconde recherche. Le gène et la substitution restent vérifiés.

Les deux fiches de développement déjà inscrites au registre passent ce
contrôle hors ligne, PAH (577, rs5030858) et HBB (15333, rs334). La seule
concordance du changement protéique ne permet plus d’accepter une fiche
portant un autre rsID. L’effet sur la couverture du jeu scellé est inconnu.
Cet amendement ne déclenche aucun passage.
