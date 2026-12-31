# Moteur 3 — les absences peuvent-elles inverser le classement ?

Le 31 décembre 2026, deux exemples fictifs à **90 % de couverture** ont
donné des conclusions différentes. Chaque exemple comporte vingt candidats
et deux réponses inconnues. Le modèle sélectionne les dix B, la référence
les dix A. Les deux réponses absentes appartiennent au groupe A.

| Ordre observé, de la mesure la plus basse à la plus haute | Écart minimal | Écart maximal |
|---|---:|---:|
| 10 B puis 8 A | +60 points | +100 points |
| 4 A puis 8 B puis 4 A puis 2 B | −20 points | +20 points |

Dans le premier cas, même deux A passant devant tous les B ne prennent
que deux places. Dans le second, les deux A peuvent faire basculer le
résultat. Ces exemples vérifient le calcul. Ils ne mesurent aucun gain réel.

## Ce que calcule le contrôle

[encadrer](../src/bornes_transfert.py) compare la précision à dix du
[modèle de transfert](TRANSFERT-COMPOSES.md) à celle de sa référence
chimique sans profil d’origine. Les deux listes sont fixées avant
observation. Les scores élevés passent en tête des prédictions. Les
mesures expérimentales les plus basses définissent les dix réponses
recherchées. À égalité au seuil, les places sont réparties uniformément.

Pour un candidat, prendre son poids de sélection par le modèle moins
son poids dans la référence. Pour chaque nombre possible de réponses
inconnues parmi les dix premières, garder le début du classement observé
pour les places restantes. Ajouter les plus petits poids différentiels
des inconnues pour le minimum, les plus grands pour le maximum. Les deux
méthodes partagent ainsi une même vérité possible. Une égalité entre
mesures connues et inconnues donne une moyenne de départages possibles,
donc reste dans ces bornes. Diviser par dix et moyenner à poids égal
entre origines. Le code rend des fractions d’unité, le tableau des points
de pourcentage.

Une origine entièrement vide conserve son poids. Si le lot entier est
vide, si les inventaires divergent ou si une valeur est invalide,
le calcul renvoie « données insuffisantes ». Chaque absence doit être
explicite (`None`). Les inventaires doivent aussi être comparés au plan
scellé en amont pour détecter une omission commune aux deux entrées.

## Limites

Ces bornes supposent des réponses manquantes libres de prendre tout rang.
Elles concernent uniquement les mesures manquantes après prédiction sur
un panel fixe. Elles ne couvrent ni les biais de sélection du panel ni
les erreurs de mesure. Ce ne sont pas des intervalles de confiance.
Un minimum positif ne démontre aucune généralisation à de nouvelles origines.

Le [verdict DP8](RESULTAT-DP8.md) est inchangé. Aucun accès aux réponses
réservées. Avant toute évaluation future, fixer le panel, les contrôles
de qualité, la mesure principale et la règle de décision dans un plan
commité. Cette comparaison ne mesure pas le gain face à Open Targets.

Reproduire les [tests synthétiques](../tests/test_bornes_transfert.py)
avec `python -B -m unittest tests.test_bornes_transfert`. Un contrôle
indépendant énumère les départages sur 80 configurations de quatre candidats.
