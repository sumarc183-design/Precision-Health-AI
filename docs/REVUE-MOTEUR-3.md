# Revue des technologies pour la reconstruction du moteur 3

**16 décembre 2026.** La reconstruction du moteur 3 est décidée : CellGemma est
sous le seuil de Q4, et plutôt que de parquer le moteur, on le rebâtit. Ce
document rassemble ce qui a été **vérifié à la source** avant tout usage, selon
la règle du projet : pour chaque source, version, licence, date et empreinte,
notées avant de s'en servir.

Il ne choisit aucune technologie. Ce choix dépend du point du 17 décembre.

## Licences, lues aux dépôts le 16 décembre 2026

Licences déclarées par l'API de GitHub et de Hugging Face. **La déclaration
n'est pas le contrat** : le texte du fichier `LICENSE` fait foi, et il reste à
lire intégralement pour toute technologie effectivement retenue.

| Technologie | Dépôt | Licence déclarée | Étoiles |
| --- | --- | --- | ---: |
| Tahoe-x1, code | `tahoebio/tahoe-x1` | **Apache-2.0** | 169 |
| Tahoe-x1, poids | `tahoebio/Tahoe-x1` (HF) | **apache-2.0** | — |
| Tahoe-100M, données | `tahoebio/Tahoe-100M` (HF) | **CC0-1.0** | — |
| MAP | `MAGIC-AI4Med/MAP` | **MIT** | 51 |
| STATE | `ArcInstitute/state` | **NOASSERTION** → licence propre | 758 |
| STATE, poids | `arcinstitute/SE-600M` (HF) | aucune licence déclarée | — |
| Human-GEM | `SysBioChalmers/Human-GEM` | **CC-BY-4.0** | 181 |
| COBRApy | `opencobra/cobrapy` | **GPL-2.0** | 604 |
| CPA | `theislab/cpa` | **BSD-3-Clause** | 160 |
| chemCPA | `theislab/chemCPA` | **MIT** | 165 |
| Zo-1 | `Zo-Labs/zo-1` | **Apache-2.0** | 3 |

## Quatre corrections de ma première lecture

Ces trois points ont été écrits puis démentis par la vérification. Ils sont
conservés avec leur correctif, parce qu'une première lecture fausse en dit
autant qu'une vérification réussie.

**1. Tahoe-x1 est bien sous Apache 2.0.** J'avais écrit que je ne pouvais pas le
confirmer, la fiche Hugging Face ne l'affichant pas dans ce que j'avais
consulté, et une source secondaire rapportant « Tahoe Therapeutics, All rights
reserved ». L'API des deux hébergeurs répond `Apache-2.0` pour le code **et**
`apache-2.0` pour les poids. Mieux encore, le jeu Tahoe-100M est en **CC0-1.0**,
soit une renonciation au droit d'auteur : aucune restriction d'usage.
J'avais tort, et j'avais tort au détriment de la proposition.

**2. Le code de Zo-1 n'a pas disparu.** J'avais relevé que son adresse change
entre la v1 et la v2 de la prépublication, sous un compte différent, et j'en
avais fait un obstacle à la reproductibilité. Les deux adresses répondent :
le dépôt GitHub `Zo-Labs/zo-1` existe, en Apache-2.0, et le chemin Hugging Face
du compte personnel redirige vers celui de l'organisation. C'est une
réorganisation ordinaire, pas une adresse perdue.

**3. La vraie réserve sur Zo-1 est ailleurs, et elle est factuelle.** Le dépôt
a été créé le 2 décembre 2026, poussé une dernière fois le 3, et porte
**3 étoiles**. À comparer aux 758 de STATE, 169 de Tahoe-x1 et 51 de MAP. Pour
un article qui annonce l'état de l'art « sur toutes les tâches que nous pouvons
tester », deux semaines plus tard, cela ne dit pas que le résultat est faux :
cela dit qu'**aucune vérification indépendante n'existe encore**. La section
« Ce que Zo-1 demande réellement » plus bas explique pourquoi : son code est
sous accès restreint, donc personne ne peut vérifier.

**4. MAP ne dépend pas de STATE.** J'avais écrit que MAP s'appuie sur STATE comme
modèle de fondation, et j'en avais tiré que sa licence MIT ne couvrait pas ce
dont il dépend — donc que le retenir reviendrait à accepter les conditions non
commerciales d'Arc. **Cette affirmation venait d'une couverture secondaire et le
dépôt officiel ne la soutient pas** : son `requirements.txt` (303 paquets
épinglés) ne contient aucun paquet d'Arc ni de STATE, et son README ne les
mentionne nulle part. Il y figure en revanche `scgpt==0.2.0`, ainsi que
`biolord`, `cell-gears` et `scvi-tools`. Le README décrit un prédicteur
conditionné par ses propres représentations, pas un modèle tiers.

**La licence MIT de MAP tient donc sur elle-même**, et la contrainte non
commerciale de STATE ne se propage pas. Réserve honnête : je n'ai pas lu la
version de revue, et le code publié peut différer de ce qu'elle décrit. À lever
en lisant l'article, pas une reprise de presse. À noter aussi que la citation du
dépôt renvoie à une prépublication bioRxiv de février 2026, pas à la revue.

C'est la deuxième de mes affirmations à avoir été fausse **au détriment de la
proposition**, après celle sur Tahoe-x1. Les deux venaient de sources
secondaires. Le dépôt aurait dû être lu en premier.

### Ce que ces quatre corrections ont en commun

Elles vont toutes dans le même sens : **j'ai été trop sévère, et toujours parce
que j'avais lu une source secondaire plutôt que le dépôt.** Une page
d'agrégateur pour la licence de Tahoe-x1, une reprise de presse pour la
dépendance de MAP à STATE, une comparaison d'adresses pour le code de Zo-1.
Trois fois sur quatre, le dépôt disait autre chose, et dans le sens favorable.

La règle à en tirer, pour la suite de ce moteur : **une affirmation sur une
licence, une dépendance ou une disponibilité se lit au dépôt, pas dans un
résumé.** Ce qui vaut pour les données du projet — version, licence, date et
empreinte avant usage — vaut aussi pour les outils qu'on envisage d'y mettre.

La seule réserve qui ait survécu à la vérification est celle sur Zo-1, et elle
s'est trouvée renforcée plutôt qu'affaiblie : non pas parce que son code a
changé d'adresse, mais parce qu'il est sous accès restreint.

## Ce que MAP demande réellement pour tourner

Point le plus conséquent de cette revue, et il n'est pas juridique.

| Usage | Ce qu'il faut | Faisable ici |
| --- | --- | --- |
| **Entraîner** MAP | Tahoe-100M, OP3 et SciPlex3, et **au moins 4 To de stockage** selon le README | Non. Le PC n'a ni ce volume ni de GPU NVIDIA |
| **Inférer** avec les poids préentraînés | `demo.py`, une entrée pseudo-bulk, lignée et SMILES ; « quelques minutes » selon le README | Oui, a priori |

La conclusion pratique est nette : **MAP s'utilise comme prédicteur, pas comme
modèle à réentraîner.** Toute proposition qui supposerait un réentraînement est
hors de portée de cette machine, et il vaut mieux le dire avant qu'après.

Deux conséquences pour le protocole :

- **Les poids sont distribués par Google Drive**, sans version ni empreinte. Un
  fichier peut y changer sans que rien ne le signale, ce qui contredit la règle
  du projet. Si MAP est retenu, l'empreinte SHA-256 de chaque fichier doit être
  calculée et inscrite à la réception, avant tout usage, comme pour les
  réponses d'API.
- **MAP est entraîné sur Tahoe-100M**, confirmé par son README. Tout jeu
  d'évaluation dérivé de Tahoe-100M est donc contaminé pour MAP. Ce n'est plus
  une précaution de principe, c'est une exclusion à appliquer.

## Ce que Zo-1 demande réellement pour être reproduit

La décision étant de reproduire avant d'adopter, voici ce que la reproduction
suppose. Le résultat n'avait pas été anticipé.

**Le dépôt GitHub annoncé dans la v1 ne contient aucun code.** Huit entrées :
une licence, un README de six octets, et un dossier `docs/` avec la page du
projet, une figure d'architecture et le PDF de la prépublication. C'est un site
de présentation, pas une implémentation.

**Le code existe, mais sur Hugging Face** — `zolabs/zo1`, 68 fichiers,
Apache-2.0 déclarée, dernière modification le 3 décembre 2026. On y trouve
`code/train.py`, `code/infer.py`, le modèle, l'opérateur, et des bancs d'essai
pour systema (RPE1, K562, GEARS) et pour Tahoe. Sur le papier, de quoi
reproduire.

**Mais le dépôt est sous accès restreint.** La liste des fichiers est publique,
leur contenu ne l'est pas. Une lecture directe répond :

> Access to model zolabs/zo1 is restricted. You must have access to it and be
> authenticated to access it.

**Zo-1 ne peut donc pas être reproduit sans demander un accès.** Cette demande
suppose un compte et une autorisation : elle relève d'une décision de Marc et
n'a pas été faite. Au 16 décembre, le dépôt affiche **0 téléchargement** et 20
mentions « j'aime ».

C'est la réserve factuelle sur Zo-1, et elle remplace les deux avancées à tort.
Un article qui annonce l'état de l'art « sur toutes les tâches que nous pouvons
tester », dont le dépôt public ne contient que le PDF et dont le code demande
une autorisation, n'est vérifiable par personne en l'état. Cela ne dit rien de
la qualité du travail ; cela dit qu'il n'est pas vérifiable aujourd'hui, ce qui
suffit à ne pas en dépendre.

À noter sans en faire un procès : une licence Apache-2.0 déclarée sur un dépôt
dont l'accès est conditionné est une combinaison inhabituelle, Apache 2.0 ne
restreignant pas la redistribution par ceux qui ont reçu le code.

Enfin, Zo-1 embarque des scripts de banc d'essai Tahoe : **il évalue aussi sur
Tahoe-100M**, donc il partage la surface de contamination de MAP.

## Un point que la proposition ne mentionne pas : COBRApy est en GPL-2.0

C'est le seul vrai obstacle juridique trouvé, et il ne venait d'aucune des
technologies sur lesquelles je m'étais méfié.

COBRApy est sous **GPL-2.0**, une licence à réciprocité. Ce dépôt est publié
« Tous droits réservés ». Tant que rien n'est distribué, l'usage privé ne pose
pas de question. Mais une diffusion d'un travail qui lie COBRApy obligerait à
publier l'ensemble sous GPL, ce qui est incompatible avec la licence actuelle
du projet.

Trois issues possibles, à trancher avant d'écrire la moindre ligne qui en
dépende :

| Issue | Ce qu'elle implique |
| --- | --- |
| Garder COBRApy et ne rien distribuer | L'usage reste interne ; aucune démonstration publique ne peut embarquer cette partie |
| Garder COBRApy et passer cette partie sous GPL | Sépare le dépôt en deux licences, à documenter clairement |
| Isoler COBRApy derrière un processus séparé | L'appel par ligne de commande ne crée pas d'œuvre dérivée, mais ce point mérite d'être vérifié plutôt que supposé |

Human-GEM, de son côté, est en **CC-BY-4.0** : utilisable, avec attribution
obligatoire.

À l'inverse, STATE porte une licence propre, non commerciale, et ses poids ne
déclarent aucune licence sur Hugging Face. Cette contrainte ne concerne que
STATE lui-même : voir la correction 4 ci-dessus, MAP n'en dépend pas.

**Version commerciale (note du 23 décembre 2026)** : STATE n'est appelé nulle part dans le code et
n'entre pas dans le produit. Pour le moteur 3, la version commerciale ne retient que des briques
sous licence permissive, comme Tahoe-x1 (Apache-2.0) et MAP (MIT). Si STATE devenait utile, il
faudrait d'abord l'accord d'Arc Institute.

## Récupérable sans signature, exécutable ici

C'est la question qui décide, avant la performance annoncée. Les tailles sont
lues aux en-têtes HTTP des fichiers de poids, le 16 décembre 2026.

| Technologie | Récupérable sans compte ni signature | Exécutable sur ce PC, sans GPU |
| --- | --- | --- |
| **Tahoe-x1 70M** | **Oui**, non restreint, Apache-2.0, **0,28 Go** | **Oui** |
| Tahoe-x1 1B | Oui, 5,42 Go | Chargeable, inférence lente sur processeur |
| Tahoe-x1 3B | Oui, taille non annoncée (fichiers découpés) | Peu probable |
| Tahoe-100M | Oui, CC0-1.0, non restreint — mais **1 694 Go** | **Non** en téléchargement ; lecture en flux à étudier |
| MAP, inférence | Oui, poids sur Google Drive, sans empreinte | Oui, « quelques minutes » selon son README |
| MAP, entraînement | Oui | **Non** : 4 To de stockage demandés |
| STATE | Lisible, mais licence propre non commerciale | À établir |
| **Zo-1** | **Non** : accès restreint, autorisation à demander | Inconnu tant que le code n'est pas accessible |
| Human-GEM, COBRApy | Oui, mais question GPL à trancher | Oui, modèles sous contraintes, pas d'apprentissage |
| CPA, chemCPA | Oui, BSD-3 et MIT | À établir |

Deux enseignements, et ils ne vont pas dans le sens que j'anticipais.

**Tahoe-x1 en version 70M est le candidat le plus immédiatement utilisable du
lot** : 280 Mo, aucune restriction d'accès, Apache-2.0 pour le code comme pour
les poids, et un jeu d'entraînement en CC0. C'est la seule entrée du tableau qui
ne pose aucune question juridique ni matérielle. C'est aussi celle dont je
doutais le plus en première lecture.

**Tahoe-100M ne se télécharge pas** : 1 694 Go pour 95,6 millions d'exemples
répartis sur 4 427 fichiers. La licence est la plus permissive du lot et
l'accès est libre, mais le volume l'exclut de cette machine. C'est ce qui
explique les 4 To demandés par MAP à l'entraînement. La seule voie à étudier
serait la lecture en flux, sans copie locale — ce qui compliquerait le calcul
d'empreinte exigé par le projet, et devrait être résolu avant usage.

**Zo-1 est le seul à ne pas être récupérable du tout**, et c'est l'inverse de ce
que son article laisse attendre : un modèle de 520 000 paramètres ajusté en six
secondes sur processeur serait le plus facile à reproduire de tous, s'il était
accessible.

## La condition préalable, indépendante du modèle retenu

Elle ne dépend d'aucun choix de technologie, donc elle est écrite ici.

### Correction du 16 décembre : une mesure qui fonctionne existe déjà

Ce paragraphe affirmait d'abord que le montage d'évaluation pénalise la tâche,
qu'un oracle échouerait aussi, et qu'on ne pourrait donc dire ni valider ni
invalider un modèle de remplacement. **C'est faux, et le point de sprint du
13 décembre le tranchait déjà.** Je ne l'avais pas relu avant d'écrire.

Le biais de −0,15 pour une liste parfaite de 1 000 gènes ne concerne que la
**mesure principale**, celle qui passe par le décodeur `vcc`. Le protocole Q4
prévoit depuis le 11 décembre une seconde mesure, la **signature sans
décodeur**, calculée sur les mêmes sorties, et elle ne souffre pas de ce biais :

| Mesure | Oracle, liste parfaite de 1 000 gènes | CellGemma |
| --- | ---: | ---: |
| Principale, via le décodeur `vcc` | **−0,15** (développement) | −0,32 sur le test, IC −0,36 à −0,28 |
| **Signature sans décodeur** | **+0,86** (développement) | **0,00** sur le test, IC −0,03 à 0,04 |

**Sur une mesure où une prédiction parfaite obtient 0,86, CellGemma obtient
zéro.** L'intervalle serre zéro de près. Il n'y a donc aucun lien détectable
entre ses sorties et l'écart réel à la référence, et ce constat ne dépend
d'aucun décodeur.

**Ce que cela change pour la reconstruction.** Le diagnostic s'inverse : il ne
s'agit pas de réparer une mesure incapable de juger, mais de **promouvoir celle
qui juge déjà**. La signature était classée secondaire et sans valeur de
décision, parce que la mesure principale avait été fixée avant le calcul et
qu'on ne change pas une règle après l'avoir vue. Pour le moteur 3 reconstruit,
rien n'empêche de la déclarer principale — à condition de le faire **avant** le
premier test, avec son étalonnage d'oracle déjà connu comme repère.

**Ce que cela ne change pas.** Un modèle de remplacement doit toujours être
comparé à une référence simple, sur un jeu dont l'origine est établie, selon un
protocole écrit d'avance. Et le verdict de décembre tient : CellGemma échoue sur
les deux mesures, pas seulement sur celle qui a un biais.

**Ce que cela coûte à mon propre argumentaire.** J'ai répété trois fois, dans
trois documents, qu'on ne pouvait pas distinguer le modèle de la mesure. Le
chiffre qui le démentait était publié depuis le 13 décembre, dans le point de
sprint, trois lignes sous la mesure principale.

## Ce que le zéro de la signature cache, et ce que la nouvelle mesure doit faire

Lecture du fichier de score du passage unique du 13 décembre, **sans nouveau
passage** : le résultat est déjà calculé et publié, seules ses valeurs par
perturbation sont examinées ici.

La moyenne de 0,0038 n'est pas un zéro plat. Sur 40 perturbations, **aucune
n'est exactement nulle** : l'étendue va de −0,199 à +0,370, écart-type 0,124,
17 positives et 23 négatives. C'est une **annulation**, pas une absence.

| | Signature | Corrélation de la référence |
| --- | ---: | ---: |
| SLU7 | **+0,370** | +0,209 |
| SNRNP200 | +0,308 | +0,509 |
| POLR2E | +0,270 | +0,586 |
| CDC5L | +0,205 | +0,568 |
| … | | |
| MICOS13 | −0,102 | +0,782 |
| ZNF219 | −0,123 | +0,769 |
| RNF41 | −0,151 | +0,767 |
| RAB6A | **−0,199** | +0,796 |

La structure est nette :

```
signature ~ corrélation de la référence : -0,473
signature ~ écart principal              : +0,642
```

**CellGemma obtient sa signature la plus haute là où la référence simple obtient
sa corrélation la plus basse.** Référence moyenne sur les huit meilleures
signatures : +0,519 ; sur les huit pires : +0,690. Et les deux mesures
s'accordent sur le classement, à +0,642.

Une hypothèse écartée en chemin : j'avais d'abord lu les cinq premiers noms
— SLU7, SNRNP200, CDC5L, POLR2E, POLR2H, soit le spliceosome et l'ARN
polymérase II — comme le signe que le modèle ne réussit que sur des effets
massifs et génériques. Les corrélations ci-dessus disent autre chose : ce n'est
pas l'ampleur de l'effet qui compte, c'est son **atypicité**. La référence
simple est la réponse moyenne ; elle gagne quand la perturbation ressemble à la
moyenne, et elle perd quand la réponse sort de l'ordinaire. C'est là, et là
seulement, que CellGemma apporte quelque chose.

SLU7 en est l'illustration complète : **seule perturbation sur 40 où CellGemma
dépasse la référence** sur la mesure principale (+0,138), **meilleure signature**
(+0,370), et **plus basse corrélation de référence** (+0,209). Les trois faits
sont le même fait.

### L'exigence que cela impose à la mesure reconstruite

Une moyenne unique sur un jeu dominé par des perturbations typiques **ne peut
pas distinguer « aucun signal » de « du signal là où la référence échoue »**.
Les deux rendent zéro. La mesure du moteur reconstruit doit donc être
**stratifiée selon la performance de la référence simple**, et publier au moins
deux chiffres : un sur les perturbations que la référence traite bien, un sur
celles qu'elle rate.

C'est aussi un avertissement sur l'ambition elle-même. Si un modèle ne peut
battre la référence que sur des réponses atypiques, et que ces réponses sont
rares dans le jeu, alors **un gain moyen restera faible même pour un bon
modèle**. Le choix du jeu décide d'avance de l'amplitude du gain mesurable.

### Réserve, et elle est lourde

Ces corrélations sont calculées **sur les 40 perturbations qui ont produit le
score publié**. Elles sont donc **descriptives, pas confirmatoires** : le
découpage « huit meilleures, huit pires » est choisi après avoir vu les
valeurs, et n'a aucune valeur de preuve.

Conséquence contraignante, à tenir : **le seuil de stratification de la
nouvelle mesure ne doit pas être réglé sur ces 40 perturbations.** Il se fixe
sur le développement, ou sur un découpage neuf, et il est écrit avant le
premier test. Sinon la mesure reconstruite serait ajustée sur le jeu de test du
sprint, ce qui invaliderait tout ce qui suit.

## Règle de contamination, à figer avant le premier test

Tahoe-100M est à la fois corpus de préentraînement et base d'évaluation : MAP y
est évalué, Tahoe-x1 y est préentraîné. La règle proposée, à inscrire au
protocole **avant** le premier test et non à constater après :

> Aucun jeu d'évaluation ne provient d'une base ayant servi au préentraînement
> du modèle évalué. Quand l'origine ne peut pas être établie, le résultat est
> publié avec cette réserve nommée.

Un modèle par récupération comme Zo-1 demande une vigilance particulière : sa
performance vient entièrement de son corpus de récupération, donc un
recoupement entre ce corpus et le jeu d'évaluation produit mécaniquement un
score élevé et sans signification. L'absence de phase d'entraînement rend ce
recoupement plus difficile à auditer, pas moins probable.

Le projet porte déjà une inconnue de ce type, non résolue : savoir si CellGemma
a pu voir une copie interne de GSE345058.

## Ce que ce document ne tranche pas

Le choix des technologies, l'ordre des composantes et le périmètre tenable
avant le 31 janvier dépendent du point du 17 décembre. Rien n'a été installé,
téléchargé ni exécuté : cette revue ne porte que sur des métadonnées publiques
de dépôts.

## Sources

Licences lues le 16 décembre 2026 via les API publiques de GitHub
(`api.github.com/repos/...`) et de Hugging Face
(`huggingface.co/api/models/...`, `.../api/datasets/...`), sans compte ni jeton.

- MAP : <https://www.nature.com/articles/s42256-026-01286-w> · <https://github.com/MAGIC-AI4Med/MAP>
- Tahoe-x1 : <https://github.com/tahoebio/tahoe-x1> · <https://huggingface.co/tahoebio/Tahoe-x1>
- Tahoe-100M : <https://huggingface.co/datasets/tahoebio/Tahoe-100M>
- STATE : <https://github.com/ArcInstitute/state> · <https://arcinstitute.org/tools/state>
- Zo-1 : <https://arxiv.org/abs/2612.04139> · <https://github.com/Zo-Labs/zo-1>
- Human-GEM : <https://github.com/SysBioChalmers/Human-GEM>
- COBRApy : <https://github.com/opencobra/cobrapy>
- CPA : <https://github.com/theislab/cpa> · chemCPA : <https://github.com/theislab/chemCPA>
