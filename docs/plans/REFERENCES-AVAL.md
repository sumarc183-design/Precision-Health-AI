# Références simples pour une prochaine évaluation du moteur 3

Le [contrôle du cycle de l’urée](../RESULTAT-FLUX-AVAL-UREE.md) a révélé
deux limites. Une réaction réversible pouvait fournir son propre substrat
dans le graphe. Un bilan local pouvait aussi expliquer la perte observée.
Ces constats motivent deux références pour de futurs cas. Les résultats
du 18 décembre restent associés à la méthode initiale.

## Deux questions distinctes

1. **Les substrats restent-ils accessibles sans la réaction observée ?**
   Retirer les deux sens de cette réaction du graphe avant toute expansion,
   sur le réseau intact puis après coupure. Conserver les imports autorisés
   et exiger tous les substrats dans le sens étudié. Si l’accès manque déjà
   au départ, la perte reste indéterminée.
2. **Quel plafond imposent les bilans locaux ?** Pour chaque métabolite
   consommé par la réaction observée, additionner les apports maximaux
   permis par les autres réactions. Pour chaque produit, faire de même
   avec les sorties. Diviser chaque somme par la valeur absolue du
   coefficient correspondant. Retenir la plus petite borne, y compris
   celle de la réaction observée. Les bornes doivent toutes autoriser zéro.
   Une borne positive ne garantit pas que les apports et les sorties
   puissent être réalisés simultanément.

La [fonction de référence](../../src/reference_aval.py) restitue les deux
profils aux niveaux du protocole initial. Elle ne modifie ni le solveur ni
la fonction utilisée pour les résultats précédents. Une perte de fonction
non établie ou une attribution ambiguë donne « données insuffisantes ».

## Ce que vérifient les essais fictifs

Dans le [réseau de test](../../tests/test_reference_aval.py), une première
réaction transforme A en deux B. La réaction observée transforme deux B
en C et peut fonctionner en sens inverse. Une entrée fournit aussi C.
Après coupure de la première réaction, le graphe initial retrouve B depuis
C en utilisant la réaction observée. Le graphe révisé ne le peut plus.
Le plafond local et le calcul complet passent tous deux de 8 à 0.

Dans un autre essai, la première réaction produit aussi un composé sans
sortie. Le plafond local reste à 8 alors que le bilan complet impose zéro
dès le départ. Ce cas montre pourquoi un plafond ne constitue pas une
prédiction de flux.

Ces exemples ont servi au développement. Toute mesure de gain nécessite
des observations indépendantes, une grandeur commune et un protocole
commité avant calcul. Ce document n’autorise aucun nouveau passage.
