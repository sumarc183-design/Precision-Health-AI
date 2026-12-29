# Moteur 3 — contraste de capacités sur réseaux fictifs

Exercice de développement du 29 décembre 2026. Aucune mesure sur un jeu
réservé, aucune sélection sur une réponse réelle. Le [contrôle de signe](../ABLATION-SIGNAL-CAPACITE.md)
montre pourquoi la règle précédente ne pouvait départager deux baisses.

## Hypothèse et décision

Pour deux axes fixés avant le calcul dans un même réseau, mesurer pour
chaque axe la baisse relative de capacité par rapport à son propre niveau
à 100 %. Les deux maxima sont calculés séparément. Ils ne représentent
pas des flux simultanés. Si le premier axe perd davantage dans les six
scénarios de 0 à 50 %, préférer les hypothèses annonçant cet ordre.
Appliquer la règle symétrique pour le second axe. Garder l'ordre initial
dans chaque groupe. S'abstenir dès qu'un scénario est absent, ambigu,
à égalité à 1e-7 près ou en désaccord. Publier les écarts extrêmes.
Les profils des hypothèses indiquent un axe plus affecté, jamais une
valeur apprise sur ce cas. Aucune hypothèse n'est une maladie réelle.

## Contrôle de développement

Associer deux branches fictives du [contrôle aval](../../src/comparaison_aval.py)
dans une même matrice. Une branche possède un détour de capacité 2,
l'autre le même détour avec une sortie impossible. Inverser les branches
puis contrôler les deux cas symétriques. Essayer les deux ordres initiaux.
Le bilan analytique impose un débit nul dans tout détour sans sortie.
Pour une fraction résiduelle x, les maxima attendus sont 8x et 8x + 2.
La première branche perd donc proportionnellement davantage. Les cas
symétriques n'ont pas de premier rang attendu et exigent l'abstention.

Mesure descriptive unique sur les cas asymétriques, proportion de premiers
rangs conformes au bilan analytique sur toutes les permutations, abstentions
comptées séparément sans crédit. Comparer à l'ordre initial conservé par
le signe uniforme, au plafond local et au même plafond après suppression
des colonnes forcées à zéro par un bilan à un seul terme. Si cette dernière
règle suffit, ne pas attribuer au solveur le bénéfice du contraste. Les
permutations ne constituent pas des observations indépendantes. Même un
succès complet ne démontrerait aucune capacité prédictive hors de ces
exemples construits, ni aucune supériorité face à Open Targets.

## Extension exploratoire après le premier contrôle

Le plafond corrigé a égalé le solveur sur les quatre ordres asymétriques.
Pour isoler la dépendance à un bilan plus éloigné, ajouter une évacuation
limitée du sous-produit. Fixer pour chaque branche les trois états suivants
avant l'extension du calcul : sans sortie, sortie de capacité 1, détour
libre de capacité 2. Croiser tous les états, y compris les symétries, dans
les deux ordres initiaux. Conserver la même mesure. La première série est
incluse dans la seconde, sans addition des effectifs.

La borne locale ignore la limite d'évacuation tant qu'elle ne voit que
les bilans de la réaction observée. Ajouter une référence forte sans solveur,
qui propage les plafonds de production et de consommation de chaque bilan
jusqu'à stabilisation sur ces petits réseaux. Elle ignore l'ordre attendu.
Le maximum analytique de chaque branche vaut 8x + b, où b est la capacité
effective du détour. La perte relative 8(1 − x)/(8 + b) est strictement
décroissante en b à tous les niveaux étudiés. Le plus petit b détermine
donc la réponse du contrôle indépendamment des classements calculés.
