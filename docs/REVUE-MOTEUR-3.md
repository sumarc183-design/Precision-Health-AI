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

Q4 n'a pas seulement montré que CellGemma est faible : **le montage
d'évaluation pénalise la tâche elle-même**. Une liste parfaite de 1 000 gènes
n'obtient que −0,15 sur le développement. Un oracle échouerait donc aussi.

Conséquence : brancher un nouveau modèle sur le montage actuel rendrait un
mauvais chiffre sans permettre de dire s'il vient du modèle ou de la mesure. La
reconstruction serait ni validable ni invalidable. **Reconstruire la mesure
passe donc avant de choisir un modèle**, non par prudence mais parce que c'est
ce qui rendra la reconstruction démontrable.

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
