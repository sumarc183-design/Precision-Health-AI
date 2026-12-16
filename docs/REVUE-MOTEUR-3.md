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

## Trois corrections de ma première lecture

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
cela dit qu'**aucune vérification indépendante n'existe encore**. C'est un motif
suffisant pour reproduire avant d'adopter, et c'est un motif meilleur que celui
que j'avais avancé.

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
déclarent aucune licence sur Hugging Face. Comme **MAP s'appuie sur STATE**
comme modèle de fondation d'après la présentation de l'article, retenir MAP
revient à accepter les conditions de STATE. La licence MIT de MAP porte sur son
code, pas sur ce dont il dépend.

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
