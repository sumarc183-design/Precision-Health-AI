# Les substitutions au même site sont-elles bien ordonnées ?

Plan de développement du 23 décembre 2026, écrit avant le nouveau calcul.
Les [corrélations globales](COMPARAISON-FONCTION-AM.md) sont connues.
Réutiliser les trois essais et les exclusions du relevé initial, sans accès
au tirage ni recherche de seuil.

Pour chaque position, comparer toutes les paires de substitutions dont les
scores mesurés diffèrent. Fixer la direction inverse observée précédemment
pour AlphaMissense et pour la référence de changement de groupe. Une paire
bien ordonnée vaut 1, une égalité prédite 0,5 et une inversion 0. Une
position sans paire comparable est comptée à part. Mesure principale par
essai, moyenne des accords par position avec le même poids pour chaque site.
La référence constante vaut 50 % sur les paires comparables. Les nombres
d’inversions et d’égalités sont descriptifs. Ce calcul ne tient pas compte
de l’incertitude expérimentale des écarts très faibles.

## Résultats

| Essai | Positions comparables | Paires | AlphaMissense | Groupes | Inversions AM | Égalités AM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CBL | 46 / 46 | 7 528 | 56,67 % | 46,83 % | 3 243 | 33 |
| KCNQ1 avec coexpression | 663 / 664 | 95 206 | 53,05 % | 52,13 % | 44 374 | 424 |
| KCNQ1 variant seul | 662 / 662 | 87 396 | 56,58 % | 53,00 % | 37 769 | 418 |

L’accord d’AlphaMissense dépasse 50 % sur les trois essais. L’écart par
rapport aux groupes n’atteint pas un point sur KCNQ1 avec coexpression.
Les totaux de paires sont bruts, la moyenne principale pondère chaque
position à égalité. Les paires partagent des substitutions. Elles ne
constituent pas des répétitions indépendantes.

Ce contrôle ne quantifie pas la part de la corrélation globale attribuable
à la position. Il vérifie la présence d’un signal à position constante.
Rejeu local sous Python 3.12 avec `python -B -m src.ordre_position`.
