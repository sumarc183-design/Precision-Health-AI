# Protocole — la chaîne tient-elle sur un locus non préparé ?

Version figée **avant tout tirage et tout appel de source**. Toute
modification ultérieure est un nouveau commit daté, avec sa raison, et le
résultat indique la version du protocole qu'il applique.

Ce protocole traite la réserve centrale du sprint, rappelée dans la
[note de décision](DECISION-18-DECEMBRE-2026.md) : les moteurs 1 et 2 n'ont été
exercés que sur deux variants connus, HbS et PAH, choisis d'avance et préparés
dans le code. Rien n'établit que la chaîne tienne sur un locus qu'on n'a pas
préparé.

## 1. La question, et ce qu'elle n'est pas

**Question.** Sur un locus tiré sans l'avoir choisi, la chaîne des moteurs 1
et 2 produit-elle soit une piste entièrement sourcée, soit une abstention dont
le motif nomme ce qui manque ?

Ce protocole ne mesure **ni** la justesse biologique d'une piste, **ni** un
gain de classement face à une référence simple, **ni** une utilité clinique.
Un succès signifie seulement que la chaîne se comporte comme annoncée sur une
entrée qu'elle n'attendait pas.

## 2. Population admissible

Déclarée avant le tirage. Variants de ClinVar vérifiant tous les points
suivants, et eux seuls :

- germinaux, assemblage GRCh38 ;
- conséquence faux-sens, substitution d'un seul nucléotide ;
- un identifiant SPDI canonique présent dans la fiche ;
- une classification germinale non vide.

La population est obtenue par une requête ClinVar E-utilities dont le texte
exact est consigné avec le résultat, avec la date et le nombre d'entrées
renvoyées. Aucune condition sur le gène, la maladie, le statut de revue ni la
fréquence : exiger un statut de revue élevé reviendrait à ne tirer que des
loci très étudiés, donc à reconduire le biais que ce protocole veut lever.

## 3. Tirage

- Graine **42**, celle du projet, sans changement.
- **Cinq** loci, tirés sans remise de la population ci-dessus.
- Le tirage est exécuté une fois. La liste tirée est écrite avec le résultat
  avant tout appel aux sources d'annotation.
- Aucun remplacement. Un locus tiré qui ne mène à rien est rapporté comme tel.

## 4. Préparation du code, avant le tirage

La chaîne ne connaît aujourd'hui que deux allèles, écrits en dur. Elle doit
accepter un allèle quelconque décrit par ses seules coordonnées et ses
identifiants. Cette généralisation est écrite et testée **avant** le tirage,
sur les deux allèles existants, dont les sorties doivent rester identiques au
[dossier de validation](../VALIDATION-MOTEURS-1-2.md). Écrire ce code après
avoir vu les loci tirés reviendrait à l'ajuster à eux.

## 5. Sources et empreintes

Pour chaque locus tiré, les réponses publiques sont récupérées, puis
enregistrées dans le [registre](../SOURCES.md) avec leur version, leur
licence, leur date et leur empreinte **avant usage**, comme les réponses
existantes. Les réponses restent hors du dépôt, sous `data/`.

Aucune source exigeant un compte, une signature ou un formulaire n'est
utilisée sans l'accord explicite de Marc.

## 6. Critères, fixés avant le tirage

Pour chaque locus, un seul des trois verdicts :

| Verdict | Condition |
| --- | --- |
| **Piste sourcée** | La sortie porte la classification et le statut de revue ClinVar, la prédiction AlphaMissense avec sa version Ensembl, et un contexte Open Targets versionné. Aucun de ces champs n'est vide. |
| **Abstention nommée** | La sortie est « données insuffisantes » et son motif nomme l'élément absent. |
| **Échec** | Tout le reste : exception non traitée, sortie sans JSON, piste à laquelle il manque une source, une version ou un statut de revue, ou abstention dont le motif ne nomme pas ce qui manque. |

**La chaîne tient** si les cinq loci se répartissent entre piste sourcée et
abstention nommée, sans aucun échec. Un seul échec suffit à répondre non, et
il est écrit tel quel.

Une abstention n'est pas un échec : une chaîne qui se tait quand les données
manquent fait ce qu'on lui demande. Mais si les cinq loci aboutissent à une
abstention, la chaîne ne démontre rien d'autre que sa prudence, et le résultat
le dira.

## 7. Un seul passage

Les cinq loci tirés sont ceux qui sont rapportés. Si la chaîne échoue sur un
locus, l'échec est écrit, conservé, et toute correction qui suit est un commit
daté. Un second tirage après correction emploie une autre graine, est rapporté
comme un second passage, et ne remplace pas le premier.

## 8. Ce que le résultat ne dira pas

- Si les pistes produites ont une valeur biologique ou clinique.
- Si la chaîne tient sur un génome complet, ou sur plusieurs variants à la
  fois : chaque locus est traité seul.
- Ce que donneraient des variants autres que faux-sens, hors du périmètre
  d'AlphaMissense.
- Si les services interrogés renverraient la même chose à une autre date.

## 9. Amendement du 15 décembre 2026, avant tout tirage

En écrivant l'outil de tirage, deux des quatre conditions de la section 2 se
sont révélées inexprimables dans une requête ClinVar : la présence d'un SPDI
canonique dans la fiche et une classification germinale non vide ne
correspondent à aucun champ de recherche. Les exprimer par une liste de
classifications reviendrait à poser une condition sur le résultat clinique,
donc à biaiser le tirage.

**La population est donc exactement ce que renvoie la requête suivante**, dont
le texte est figé ici :

```
"single nucleotide variant"[Type of variation]
AND "missense variant"[Molecular consequence]
AND "germline"[Allele origin]
```

Les deux conditions retirées de la définition de la population deviennent des
cas de sortie : un locus tiré dont la fiche n'a pas de SPDI canonique ou pas de
classification produit une **abstention nommée**, verdict déjà prévu à la
section 6. Aucun remplacement, conformément à la section 3.

### Tirage uniforme sans télécharger la population

ClinVar compte trop d'entrées pour les récupérer toutes, et les récupérer en
partie ne tirerait que dans les premiers résultats. Les cinq rangs sont donc
tirés dans l'intervalle complet avec la graine 42, puis chaque identifiant est
demandé à son rang. Le tirage est uniforme sur toute la population.

Sa reproductibilité tient à la stabilité de l'ordre renvoyé par ClinVar, qui
n'est pas garantie dans le temps. La date est enregistrée, et l'outil arrête le
tirage si l'effectif a changé depuis que la population a été fixée.

### Deux étapes séparées

`python -m src.draw_locus --population` fixe la population — requête, date,
effectif, empreinte — sans rien tirer. `python -m src.draw_locus --tirage` tire
ensuite dans cette population enregistrée. Séparer les deux empêche de relancer
la requête jusqu'à ce que le tirage convienne.

Aucune donnée personnelle n'accompagne ces requêtes : seul un nom d'outil
générique est transmis, sans adresse de contact.

## 10. Amendement du 15 décembre 2026, après le premier passage

Le [premier passage](../RESULTAT-LOCUS-NON-PREPARE.md) n'a rendu aucun des
trois verdicts de la section 6 : la chaîne n'a pas démarré, faute d'un
transcrit et d'une maladie que les fiches tirées ne fournissent pas. Cet
amendement est écrit **après** avoir vu les cinq loci, ce que la section 4
interdit pour le code de la chaîne. Il est donc borné par les garanties
ci-dessous, toutes vérifiables, et le résultat qu'il produit est un **second
passage**, rapporté à part.

### Les deux règles ajoutées

**Règle A — le transcrit n'est plus déclaré, il est observé.** Parmi les
annotations VEP portant une prédiction AlphaMissense, la chaîne retient celle
du transcrit MANE Select, et en lit le transcrit, le couple d'acides aminés et
la position protéique. S'il n'y a pas de transcrit MANE Select parmi elles, la
sortie est une abstention dont le motif le nomme. MANE Select est une
convention publique Ensembl/RefSeq, antérieure au tirage et indépendante des
loci tirés : elle ne désigne aucun des cinq.

**Règle B — l'absence de maladie devient une sortie, pas un blocage.** Si la
fiche ClinVar ne déclare aucune maladie interrogeable dans Open Targets, la
chaîne répond « données insuffisantes » en nommant l'élément absent, au lieu
de refuser l'entrée. `disease_id` cesse d'être un champ obligatoire du
manifeste.

### La règle A vérifiée sur les deux cas préparés, le 15 décembre 2026

La section 4 demande que toute généralisation soit vérifiée sur HbS et PAH.
Appliquée à eux, la règle A doit retrouver seule le transcrit qui avait été
choisi à la main. Deux requêtes Ensembl, sur le point d'entrée par région avec
`AlphaMissense=1&mane=1` :

| Cas | Annotations | Portant `mane_select` | Transcrit retrouvé | Déclaré à la main |
| --- | ---: | ---: | --- | --- |
| HbS | 22 | 1 | `ENST00000335295`, `E/V`, position 7 | identique |
| PAH | 20 | 1 | `ENST00000553106`, `R/W`, position 408 | identique |

Sur les deux cas, un seul transcrit MANE Select, et c'est celui qui avait été
écrit en dur. La règle ne reproduit donc pas un choix arbitraire : elle le
retrouve. C'est la meilleure garantie disponible qu'elle n'a pas été taillée
pour les loci tirés, puisqu'elle est contrôlée sur des cas fixés avant le
tirage.

**Deux réserves, écrites parce qu'elles comptent.** Ces deux requêtes ont servi
à contrôler la règle, pas à produire un résultat : leurs réponses n'ont pas été
versées sous `data/` ni inscrites au registre, et aucune sortie de la chaîne
n'en dépend. Par ailleurs les réponses archivées du dépôt ont été récupérées
sans `mane=1` et ne portent aucun champ MANE : les réponses du second passage
devront être récupérées avec ce paramètre, et enregistrées au registre avant
usage comme les autres.

### Pourquoi ces règles ne peuvent pas améliorer un verdict

- **Aucune des deux ne peut transformer une abstention en piste sourcée.** La
  règle B ne produit qu'une abstention. La règle A ne fournit qu'un transcrit :
  elle ne fournit ni classification, ni statut de revue, ni contexte Open
  Targets, qui restent exigés par la section 6 pour une piste.
- **Le verdict des cinq loci est déterminé d'avance, et par une règle
  antérieure au tirage.** Les cinq sont classés « Uncertain significance », et
  la chaîne abstient déjà, depuis le 11 décembre, sur toute classification hors
  des classes pathogènes, en la nommant. Les deux règles ajoutées ici ne font
  que permettre à la chaîne d'arriver jusque-là : c'est une règle que
  l'amendement n'a pas écrite qui rend le verdict. L'amendement est écrit en le
  sachant, et ne peut pas être soupçonné de viser un meilleur résultat qu'il est
  incapable d'atteindre.
- **La règle B ne jouera donc probablement pas sur ces cinq loci.** Son objet
  réel est de retirer `disease_id` des champs obligatoires du manifeste, sans
  quoi aucun des cinq ne peut même y être déclaré. Si un locus franchissait la
  classification, c'est alors seulement qu'elle nommerait l'absence de maladie.
- **Le seuil de la section 6 n'est pas touché.** Cinq abstentions restent
  cinq abstentions : la chaîne « tient » au sens strict, et la section 6 dit
  déjà qu'elle ne démontre alors que sa prudence. Le second passage le
  répétera.

### Ce que le second passage teste réellement

Non pas si la chaîne trouve quelque chose — on sait qu'elle ne trouvera rien —
mais si elle **se tait proprement** : une sortie « données insuffisantes » dont
le motif nomme l'élément absent, sans exception, sur cinq entrées qu'elle
n'attendait pas. C'est la moitié de la question de la section 1, et la seule
moitié que ce tirage peut encore trancher.

L'autre moitié — une piste entièrement sourcée sur un locus non choisi —
demande une population où une maladie est déclarée. Ce serait un troisième
passage, avec une autre graine et une population redéfinie, et il n'est pas
engagé ici.

### Le tirage n'est pas refait

Les cinq loci du second passage sont **les mêmes cinq**. La section 7 prévoit
une autre graine pour un second tirage ; ici il n'y a pas de second tirage, et
reprendre les mêmes loci est plus contraignant que d'en tirer d'autres,
puisque aucune sélection ne peut changer.

## 11. Amendement du 15 décembre 2026, pendant le second passage

La récupération des annotations s'est arrêtée au troisième locus. Trois
corrections en découlent, écrites avant de la relancer. Comme celles de la
section 10, aucune ne peut transformer une abstention en piste sourcée.

**Le gène vient de l'annotation MANE Select, non d'AlphaMissense.** L'outil de
récupération exigeait un gène unique parmi les annotations portant une
prédiction AlphaMissense, pour construire la requête Open Targets. Or un des
loci tirés n'en a aucune. Le gène est désormais celui que porte l'annotation
MANE Select, c'est-à-dire la même règle que celle déjà adoptée pour le
transcrit, appliquée au même objet. Elle est cohérente avec la règle A au lieu
de la doubler.

**Un locus qui ne mène à rien est rapporté, et le lot continue.** L'outil
abandonnait le lot entier au premier refus, ce qui aurait obligé à le relancer
en entier. La section 3 veut que chaque locus soit traité seul et qu'un locus
sans suite soit rapporté comme tel : le motif est consigné et les loci suivants
sont traités.

**La révision de l'outil est inscrite avec chaque locus.** Le champ
`outil_commit` du manifeste porte la révision du dépôt au moment de la
récupération, suivie de `+modifié` si `src/` ne l'était pas. Le score de Q4
n'avait enregistré qu'un commit et un indicateur binaire, ce qui ne permet pas
de dire quel code a tourné ; la même faiblesse ne se reproduit pas ici.

### Ce que cet arrêt a appris

Le locus en cause, `NM_001375670.1(ABI2):c.1301C>T (p.Pro434Leu)`, est un
faux-sens annoté par Ensembl, dont le transcrit MANE Select correspond
exactement à sa fiche ClinVar. **AlphaMissense n'a simplement aucune prédiction
pour lui.** La section 8 ne prévoyait d'angle mort d'AlphaMissense que pour les
variants autres que faux-sens : il y a aussi des faux-sens sans prédiction, et
un tirage uniforme en trouve un sur cinq.

Les deux premiers loci avaient déjà été annotés par la révision `09721d9`. Ils
le restent : leurs réponses sont scellées, et réenregistrer leurs empreintes
pour aligner la version de l'outil serait écraser un enregistrement déjà fait.
La révision est donc inscrite locus par locus, et deux révisions coexistent.

### Correction du 15 décembre 2026, en fin de second passage

Le paragraphe ci-dessus annonçait que deux révisions de l'outil coexisteraient,
les deux premiers loci restant annotés par `09721d9`. **C'est faux, et par ma
faute :** `annotate_all` ne vérifiait pas si un locus était déjà déclaré, de
sorte que la relance a réenregistré les empreintes des loci déjà annotés — très
exactement ce que ce paragraphe disait qu'il ne fallait pas faire.

Portée réelle de l'erreur : le manifeste n'avait jamais été commité dans un état
annoté — sa version publiée portait `"loci": {}` — donc aucun enregistrement
publié n'a été falsifié, et rien n'a été effacé de l'historique. Ce qui est
perdu est l'état local d'une récupération interrompue, qui n'engageait rien.

Deux corrections en découlent :

- **Un locus déjà complet est passé, jamais réécrit.** `already_declared`
  vérifie les trois empreintes, le SPDI et la longueur du chromosome ; une
  reprise après interruption ne touche pas aux loci déjà déclarés. Une empreinte
  inscrite est un engagement, et la remplacer effacerait l'enregistrement
  qu'elle constituait.
- **Les refus passagers sont réessayés.** La récupération a été interrompue par
  des réponses `HTTP 500` d'Ensembl, service debout par ailleurs. Les codes 429,
  500, 502, 503 et 504 sont réessayés avec une attente croissante ; un 400 ou un
  404, qui disent que la requête est mauvaise, ne le sont pas.

Le second passage est donc exécuté en une seule passe, par une seule révision de
l'outil, et le manifeste le dira locus par locus.

## 12. Amendement du 15 décembre 2026, pour le locus non exercé

Le [second passage](../RESULTAT-LOCUS-NON-PREPARE.md) a laissé RFX1
`p.Thr956Ile` non exercé : deux gènes portent une annotation MANE Select à cette
position. Quatrième amendement, daté comme les trois autres, et borné de la même
façon.

**Règle C — le gène est celui dont l'annotation MANE Select code une
protéine.** Parmi les annotations portant un transcrit MANE Select, seules
comptent celles qui ont un couple d'acides aminés et une position protéique. S'il
en reste plusieurs sur des gènes différents, le locus n'est pas exercé et le
motif le dit : aucun choix n'est fait.

### Pourquoi cette règle n'est pas taillée pour RFX1

Sur ce locus, l'annotation porte RFX1 en `missense_variant`, avec acide aminé et
position, et DCAF15 en `downstream_gene_variant`, sans ni l'un ni l'autre. Un
variant situé en aval d'un gène n'en code pas la protéine : la règle écarte
DCAF15 pour la raison qui fait de lui une annotation hors sujet, pas parce qu'il
gêne. Elle laisse d'ailleurs toute ambiguïté réelle intacte, un essai le
vérifie : deux gènes MANE Select codant chacun une protéine arrêtent toujours le
locus.

**Ce qu'elle ne peut pas faire.** RFX1 est classé « Uncertain significance ». Son
verdict, une fois la règle appliquée, sera donc l'abstention déjà rendue par
trois des cinq loci, au titre d'une règle du 11 décembre antérieure au tirage.
Comme les règles A et B, celle-ci ne peut que permettre à la chaîne de parler,
jamais améliorer ce qu'elle dit.

### Quatre amendements pour cinq loci

C'est le constat que ce protocole retiendra. Chaque locus tiré a brisé une
hypothèse différente du contrat d'entrée de la chaîne : transcrit déclaré,
maladie déclarée, prédiction AlphaMissense présente, gène unique. Aucune de ces
quatre hypothèses n'était visible sur HbS ni sur PAH, parce que les deux avaient
été choisis parmi les variants les mieux décrits qui soient.

Un cinquième amendement reste probable sur un sixième locus. Ce n'est pas un
défaut de méthode : c'est la mesure, désormais chiffrée, de ce que « sortir des
deux variants connus » demande réellement.

## 13. Amendement du 16 décembre 2026, avant un second tirage

Cet amendement est écrit et commité **avant de lancer quoi que ce soit**, et
avant d'avoir vu un seul des loci qu'il fera tirer. Il fixe la graine,
l'effectif et la grille de lecture, pour qu'aucun de ces trois choix ne puisse
être ajusté après coup.

### Ce que ce second tirage mesure

La section 12 conclut que chacun des cinq premiers loci a brisé une hypothèse
différente du contrat d'entrée, et qu'un cinquième amendement « reste probable
sur un sixième locus ». C'est une impression, pas une mesure. Dix loci de plus
la transforment en taux : combien d'hypothèses non écrites restent, et à quel
rythme elles apparaissent.

C'est la seule inconnue de la note du 18 décembre qui porte sur la réserve
centrale et qui soit mesurable avant le verdict. Les autres sont soit des
travaux de plusieurs jours, soit bloquées faute de données.

### Population

La population est **requêtée à nouveau le 16 décembre**, avec la requête figée
à la section 2, inchangée. Sa réponse reçoit sa propre empreinte et son propre
effectif, consignés dans `docs/SOURCES.md` avant d'être lus.

Elle n'est pas réutilisée telle quelle, et les deux tirages ne sont pas un seul
tirage continué. Le fichier de population du 15 décembre porte son propre
avertissement : « l'ordre des résultats n'est pas garanti stable dans le
temps ». Comme le tirage sélectionne des **rangs**, un même rang peut désigner
un autre variant d'un jour à l'autre, et l'effectif lui-même change quand
ClinVar est mis à jour. Les deux tirages sont donc **deux échantillons
indépendants de la même requête, pris à deux dates**. Si l'effectif du
16 décembre diffère de 2 512 092, l'écart est écrit, pas corrigé.

### Graine et effectif

| Paramètre | Valeur | Pourquoi |
| --- | --- | --- |
| Graine | **43** | Voir la correction ci-dessous : la raison d'abord écrite ici était fausse. 43 est conservée pour une autre raison, l'indépendance vis-à-vis du premier tirage. |
| Effectif tiré | **10** | Assez pour distinguer « aucune hypothèse nouvelle » de « plusieurs », trop peu pour prétendre à une précision. Le tirage et l'annotation existent déjà, donc le coût est une demi-journée. |

La graine 42 reste la graine du projet. 43 ne vaut que pour ce second tirage et
n'est pas réutilisable ailleurs sans un amendement qui le dise.

#### Correction du 16 décembre 2026, avant le tirage

Ce tableau justifiait d'abord la graine 43 en affirmant que rejouer la graine 42
avec un effectif plus grand « ne produit pas un sur-ensemble des cinq premiers
loci, mais un tirage entièrement différent ». **C'est faux**, et un essai écrit
en préparant le tirage l'a montré avant qu'il ne serve :

```
cinq (graine 42)   [104902, 466956, 936213, 1027150, 1153556]
quinze (graine 42) contient les cinq ?   True
```

`random.Random(42).sample` consomme le même flux pour ses cinq premiers
tirages : un effectif plus grand **étend** le tirage au lieu de le remplacer.
L'affirmation était donc une conjecture sur une bibliothèque standard, présentée
comme un fait, dans un amendement destiné à figer un choix. Elle est conservée
ici plutôt qu'effacée, avec son correctif.

Les deux options réelles, une fois le fait établi :

| Option | Ce qu'elle donne | Ce qu'elle coûte |
| --- | --- | --- |
| Graine 42, effectif 15 | Un seul tirage étendu : les cinq rangs publiés sont préservés à l'identique, dix s'y ajoutent | Les rangs 1 à 5 sont redemandés à ClinVar aujourd'hui. L'ordre n'étant pas garanti stable, ils peuvent désigner d'autres variants que ceux publiés le 15, et contredire des fiches déjà scellées |
| Graine 43, effectif 10 | Deux échantillons indépendants, sans aucun contact avec les cinq premiers | Les deux tirages ne se cumulent pas en un échantillon de quinze ; ils se lisent côte à côte |

**La graine 43 est conservée**, pour la seconde raison et non pour la première :
un tirage indépendant ne peut rien contredire de ce qui est déjà publié, alors
qu'un tirage étendu redemande des rangs dont la correspondance peut avoir
changé. Le gain d'un échantillon de quinze d'un seul tenant ne vaut pas ce
risque à deux jours du verdict.

La grille de lecture ci-dessous est inchangée : elle portait déjà sur dix loci,
et le seuil de deux hypothèses nouvelles a été arrêté avant cette correction.

### Grille de lecture, fixée avant le tirage

Une **hypothèse nouvelle** est une condition du contrat d'entrée qu'aucun des
cinq premiers loci n'avait brisée : autre chose que le transcrit déclaré, la
maladie déclarée, la prédiction AlphaMissense présente et le gène unique.

| Résultat sur 10 loci | Ce que la note du 18 devra écrire |
| --- | --- |
| **0 hypothèse nouvelle** | Le contrat d'entrée est stabilisé pour cette classe de loci. Les quatre amendements du 15 décembre ont convergé. |
| **1 hypothèse nouvelle** | Une lacune résiduelle, nommée. Le contrat est proche de la stabilité sans y être. |
| **2 ou plus** | **Le contrat n'est pas stabilisé.** Les quatre amendements du 15 décembre n'étaient pas une convergence mais le début d'une série, et la note doit le dire en ces termes. |

Second compte, indépendant du premier : **combien des dix produisent une piste
de recherche**, et non une abstention. La note affirme aujourd'hui « aucune
piste sur les loci tirés ». Si un seul des dix en produit une, cette phrase
devient un taux et doit être réécrite.

### Arrêt et passage unique

Les dix loci sont lus **une fois**. Aucun nouveau tirage si le résultat déplaît,
aucune graine de remplacement.

Si la récupération échoue pour plus de cinq des dix loci — panne réseau, HTTP 5xx
persistant —, le second tirage est déclaré **non mesurable** et rapporté comme
tel, plutôt que publié sur la moitié de l'échantillon.

Le confinement reste celui de la section 11 : un locus qui échoue n'interrompt
pas les autres, et son motif est écrit à côté de son identifiant. Une empreinte
déjà inscrite ne se remplace pas, garde-fou posé à la racine le 16 décembre.

### Ce que ce second tirage ne dira pas

Il ne dira pas si les moteurs 1 et 2 **classent** mieux que le hasard : cela
demande un jeu d'évaluation admissible, qui n'existe pas. Il ne dira pas non
plus si la chaîne tient sur un génome complet. Il mesure une seule chose, la
solidité du contrat d'entrée face à des loci que personne n'a choisis.

Il peut rendre la note du 18 moins favorable qu'elle ne l'est aujourd'hui.
C'est la raison de l'écrire, et c'est écrit avant de savoir.

### Résultat du second tirage, 16 décembre 2026

Les dix loci ont été passés le jour même. **Dix abstentions nommées, code 0 pour
les dix, aucun échec, aucune piste.** Huit s'arrêtent sur la classification
« Uncertain significance », un sur l'absence de transcrit MANE Select parmi les
annotations AlphaMissense, un sur l'absence de maladie interrogeable.

Les deux motifs non majoritaires sont ceux des règles C et B, écrites le
15 décembre. **Zéro hypothèse nouvelle.** La grille ci-dessus donne donc, sans
interprétation : le contrat d'entrée est stabilisé pour cette classe de loci,
et les quatre amendements du 15 décembre ont convergé.

La phrase de la section 12, « un cinquième amendement reste probable sur un
sixième locus », est démentie. Elle reste écrite, avec ce démenti.

Second compte : zéro piste sur dix, donc zéro sur quinze. Détail et commandes
exécutées dans le [rapport](../RESULTAT-LOCUS-NON-PREPARE.md#second-tirage-dix-loci-16-décembre-2026).

**Aucun amendement n'a été nécessaire pendant ce second tirage.** C'est la
première fois depuis le début de ce protocole, et c'est son résultat principal.
