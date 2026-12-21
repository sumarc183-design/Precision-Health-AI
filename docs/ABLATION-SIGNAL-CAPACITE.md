# Que change la simulation dans le classement ?

**Résultat du 21 décembre 2026.** Sur 1 152 configurations synthétiques
comparables, la règle fixe reproduit les 1 152 classements du bras D.
Le solveur intervient dans la décision de classer. Une fois la baisse
acceptée sur l’axe fixé, son amplitude ne change jamais l’ordre.

## Comparaison sans réponse attendue

Le [contrôle](../src/ablation_signal_capacite.py) fixe la réaction observée
et son sens. La règle simple place les candidates de signe −1 en tête,
en préservant l’ordre C dans chaque groupe. Elle ne reçoit aucun flux.
Le [bras D](plans/CONTROLE-CLASSEMENT-METABOLIQUE.md) reçoit le profil
des sept scénarios. Il s’abstient sans baisse stable. Sinon le seul signe
transmis au tri est −1. À profils et axe identiques, les deux règles
produisent donc la même partition des candidates lorsqu’elles classent.

Pour chacun des [quatre réseaux](COMPARAISON-AVAL-SYNTHETIQUE.md), le code
parcourt les six permutations de trois candidates, les huit sous-ensembles
de conditions et les 27 combinaisons de signes −1, +1 ou absent.
La mesure principale compte les ordres différents parmi les ordres appariés.

| Secours | Comparables | D diffère de la règle fixe | D diffère de C | D seul s’abstient | Les deux s’abstiennent |
|---|---:|---:|---:|---:|---:|
| Absent | 384 | 0 | 192 | 0 | 912 |
| Partiel | 384 | 0 | 192 | 0 | 912 |
| Complet | 0 | Sans objet | Sans objet | 384 | 912 |
| Sous-produit sans sortie | 384 | 0 | 192 | 0 | 912 |

La règle fixe ne s’abstient jamais seule. Les 5 184 configurations
réutilisent quatre réseaux fictifs. Elles ne constituent pas des observations
biologiques indépendantes. Les 576 changements par rapport à C ne prouvent
aucune amélioration, car aucune vérité n’est utilisée.

## Conséquence pour la mesure

Un éventuel écart D − C ne suffira pas à attribuer un gain de rang au
solveur. Conserver la règle fixe comme comparateur et publier séparément
la couverture et les erreurs évitées ou introduites par l’abstention.
Il faudra une vérité indépendante pour juger ces erreurs. Ce contrôle ne
mesure ni le choix de l’axe ni la qualité des profils candidats.

Reproduction locale avec les dépendances de `requirements-flux.txt` et
`python -B -m src.ablation_signal_capacite`. Le tirage scellé reste fermé.
