# Cycle de l’urée — deux contrôles en aval du 18 décembre 2026

**Le modèle conserve toute la capacité maximale d’ASS1 quand la borne d’OTC
est mise à zéro. Il perd toute la capacité maximale d’ASL dans le sens étudié
quand celle d’ASS1 est mise à zéro.** Ces capacités sont des maxima calculés
sous les contraintes du modèle. Les flux réels restent inconnus.

Les contraintes portent sur les réactions en amont uniquement. Le second
résultat diffère de la référence simple. Cette différence ne suffit pas
pour établir quelle méthode prédit mieux une réponse biologique.

## Résultats complets

Les deux cas sont mesurables. La mesure principale est la fraction de
capacité perdue à 0 % par rapport au réseau intact. Chaque colonne de
pourcentage ci-dessous correspond à une fraction des bornes de la réaction
en amont. Les cellules donnent la capacité maximale en unités du modèle.

| Contrainte → observation | 100 % | 0 % | 1 % | 5 % | 10 % | 25 % | 50 % | Perte à 0 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OTC → ASS1 | 1000 | 1000 | 1000 | 1000 | 1000 | 1000 | 1000 | 0 % |
| ASS1 → ASL | 1000 | 0 | 10 | 50 | 100 | 250 | 500 | 100 % |

Le graphe conserve l’accès aux substrats dans les deux cas, aux sept
niveaux. Il concorde avec le calcul de flux sur OTC → ASS1 et diverge sur
ASS1 → ASL à 0 % seulement.

**OTC → ASS1.** La réduction de MAR03809 ne change jamais la capacité
maximale de MAR03811 dans le sens direct. Le réseau conserve ses échanges
par défaut. Cette observation ne permet pas de désigner une voie de
compensation ni d’exclure un effet dans un tissu particulier.

**ASS1 → ASL.** MAR03813 reste libre entre −1000 et 1000. Dans le sens
inverse, la capacité tombe à zéro puis redevient possible dès 1 %.
Le bilan de l’argininosuccinate cytosolique explique ce résultat.
Dans cette version du modèle, il s’écrit
`v03811 + v03813 − v09911 = 0`. La sortie `v09911` est positive ou nulle.
Donc `−v03813 ≤ v03811`. Cette borne découle déjà de trois réactions.
Le calcul sur le réseau complet confirme qu’elle est atteignable.

## Limite de la référence simple

La référence du [plan](plans/FLUX-AVAL-UREE.md) autorise les deux sens
de MAR03813 pendant l’expansion du graphe. Elle peut donc rendre le substrat
accessible par le sens opposé de la réaction qu’elle évalue. L’accessibilité
ne garantit pas qu’une production nette soit possible. La divergence
observée peut ainsi venir de la définition de la référence.

Pour une comparaison ultérieure, prévoir avant calcul une référence
qui exclut cette autojustification et un contrôle par bilan local.
La règle initiale et les résultats ci-dessus restent inchangés.
Les [fiches UniProt](SOURCES.md) étayent les enchaînements biochimiques.
La [présélection des preuves externes](plans/REVUE-PREUVES-AVAL.md)
n’a identifié aucune mesure indépendante directement comparable.
Ces résultats ne doivent alimenter ni un classement ni une estimation
individuelle d’activité.

## Traçabilité

Passage unique après le commit `c280f29` sur Human-GEM 2.2.0, NumPy 2.5.5
et SciPy 1.18.1. Les 14 intervalles ont été obtenus sans erreur signalée.
Les profils sont conservés localement dans `data/flux-local/aval-uree-18-decembre`.
Le manifeste `fin.json` couvre les deux profils et le manifeste initial.
Son SHA-256 est `390cd3260e190714de819433322a98fdbeaca15da4188bce24016be57b451666`.
Les vingt comparateurs et le jeu de classement scellé restent hors de ce calcul.
