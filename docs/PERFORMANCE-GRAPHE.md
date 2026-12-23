# Parcours du graphe sur des réseaux fictifs

Le 23 décembre 2026, le parcours a été comparé à celui du commit
`b4735f9`. Le premier passage conserve les directions en attente. Quand
un nœud devient accessible, seules les directions auxquelles il manquait
sont mises à jour. Cette accélération demande de stocker en mémoire les
dépendances en attente. Le pic mémoire reste à mesurer.

## Mesure locale

Médianes de onze appels par configuration, en millisecondes, dans le même
processus Python 3.12 sous Windows. La construction du graphe est exclue.
Chaque chaîne comprend 600 arcs orientés de i vers i+1, numérotés à partir
de zéro. Le départ est le nœud 0. Le mélange utilise `random.Random(2312)`.

| Configuration | Ancien parcours | Nouveau parcours |
| --- | ---: | ---: |
| Chaîne dans l’ordre | 0,852 | 0,516 |
| Chaîne inversée | 238,882 | 2,044 |
| Chaîne mélangée | 142,517 | 1,846 |
| Premier arc retiré, 599 arcs inaccessibles | 0,304 | 0,416 |
| 600 arcs au départ de 0 vers 600 cibles distinctes | 0,848 | 0,413 |

Le cas inaccessible ralentit. L’ancien parcours s’arrêtait dès le premier
passage et le nouveau garde des directions qui ne seront jamais utilisées.
Les accélérations sur chaînes longues dépendent fortement de leur ordre.
Elles ne mesurent ni le solveur, ni Human-GEM, ni le classement.

## Correction d’une différence entre listes et itérateurs

Sur A → B → C, avec départ en A et retrait du second arc, seul C doit
disparaître. La validation des coupures épuisait un itérateur avant le
calcul. Un itérateur de départ était également épuisé au second parcours.
Les deux entrées sont désormais matérialisées avant leur réutilisation.

Les [tests](../tests/test_moteur3_reference_graphe.py) vérifient ce cas et
comparent 500 graphes fictifs à un parcours exhaustif. Les résultats
historiques restent rattachés au code de leur exécution. Aucun jeu de test
scientifique n’a été rejoué pour cette mesure.
