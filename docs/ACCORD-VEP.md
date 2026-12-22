# Accord entre les deux requêtes VEP en développement

Le 22 décembre 2026, `python -B -m src.accord_vep` a comparé les quatre
réponses locales Ensembl 116 du [registre](SOURCES.md). Les quatre
empreintes brutes correspondent. Aucune requête réseau n’est nécessaire.

| Allèle sélectionné | Transcrits communs | Dont avec score dans les deux réponses | Transcrits absents d’un côté | Divergences |
| --- | ---: | ---: | ---: | ---: |
| rs334, T → A | 22 | 18 | 0 | 0 |
| rs5030858, G → A | 20 | 10 | 0 | 0 |

Pour rs334, la réponse par identifiant contient trois allèles alternatifs.
Le contrôle sélectionne A avant de comparer les transcrits à la réponse
par coordonnées. Il conserve les transcrits sans score et vérifie le gène,
les termes de conséquence, la présence de la prédiction, sa classe et sa
valeur exacte. L’ordre des annotations ne compte pas.

Une identité ambiguë, un doublon ou l’absence de prédiction sur le transcrit
attendu déclenche « données insuffisantes ». Une empreinte incorrecte arrête
le rejeu. Une différence entre annotations comparables est publiée comme écart.

Ces deux chemins interrogent la même source. Leur accord vérifie la cohérence
de la jointure sur deux substitutions. Il ne valide ni les scores, ni les
insertions et délétions, ni la performance du classement.
