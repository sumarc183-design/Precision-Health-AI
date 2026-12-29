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

## Contrôle du rôle du solveur, 29 décembre 2026

Pour un axe fixé avant toute simulation, appeler `measure_development`
avec `fixed_axis`. La [règle simple](ABLATION-SIGNAL-CAPACITE.md)
place les profils de signe négatif en tête et garde l’ordre C à égalité.
Elle ne lit ni les capacités ni la réponse. Sans axe fourni, la comparaison
reste absente. Un axe différent de celui de la simulation invalide le contrôle.

Sur les cas où C est disponible, le rapport distingue les deux classements
disponibles, les deux abstentions et les deux désaccords de couverture.
L’écart apparié D − règle fixe est descriptif. Lorsque seule la règle fixe
classe, on compte ses améliorations, dégradations et égalités face à C.
Aucun rang n’est imputé à D.

**Limite structurelle.** Dès que D classe, le signal actuel vaut toujours
−1 sur l’axe fixé. Les deux règles départagent donc les candidates de la
même manière. Le solveur peut modifier la couverture. Son apport au rang
ne peut pas être démontré dans ce cadre. Dans le test fictif où D améliore
C, les trois ordres comparables sont identiques à la règle fixe. Deux
variantes du test montrent qu’une abstention peut masquer une amélioration
ou éviter une dégradation. Aucune conclusion sur les cas réels.
