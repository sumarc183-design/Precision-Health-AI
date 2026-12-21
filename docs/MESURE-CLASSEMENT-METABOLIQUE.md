# Effet du signal métabolique sur le classement

Le [rapport de développement](../src/mesure_classement_metabolique.py)
applique la [comparaison proposée](plans/CONTROLE-CLASSEMENT-METABOLIQUE.md)
à des cas fictifs. Il n’est pas raccordé au passage unique.

La mesure principale est la différence appariée de rang réciproque moyen
entre D (avec le signal de capacité) et C (ClinVar et Open Targets).
La comparaison avec B reste secondaire. Les cinq classements portent sur
les mêmes candidates et les mêmes cas comparables. Le classement ne reçoit
pas la réponse attendue. L’intervalle utilise le rééchantillonnage apparié
du protocole, avec un cas par gène. Il faut au moins deux cas pour le calculer.

Le rapport distingue les cas sans classement C et les abstentions propres
à D. Il conserve la performance de C sur ces dernières, sans attribuer son
rang à D. Une simulation doit désigner le même gène et le même variant que
le rapport. Ces identifiants ne prouvent pas que la contrainte est propre
au variant. Cette preuve et des profils candidats indépendants restent requis.

## Vérification synthétique

Le [premier test](../tests/test_mesure_classement_metabolique.py) présente
cinq cas fictifs. Un rapport manque et le signal est absent dans un autre.
Sur les trois cas comparables, un rang s’améliore, un se dégrade et un
reste inchangé. La différence D − C vaut zéro. C obtient 0,5 sur ces trois
cas et 1 sur le seul cas où D s’abstient alors que C classe. Cet exemple
illustre l’effet de sélection possible si l’on masque les exclusions.

Le rapport reste descriptif quel que soit l’effectif. Il ne valide ni la
provenance des preuves ni la barrière d’abstention. Aucun résultat de ces
tests ne mesure une performance sur des variants biologiques.
