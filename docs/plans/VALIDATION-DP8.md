# DP8 — projet de validation sur origines réservées

Protocole technique du 24 décembre 2026, à commiter avant activation. DP8 fermé. Ce texte ne déclenche aucun
passage. Les décisions proposées ci-dessous sont à figer avant ouverture.

## Question

La régression ARN entraînée sur DP7 réduit-elle l'erreur absolue moyenne
face à la médiane sur les couples observables des 265 origines réservées ?
Le [pilote](PILOTE-REPONSE-LIGNEES.md) visait un panel complet. Compte tenu
des [pertes DP7](../SELECTION-DP7.md), cette question plus restreinte
constitue un amendement explicite. Le résultat sur panel complet reste
distinct. Une seule série par lot limite la portée du transfert.

## Avant toute lecture des réponses

1. Vérifier les empreintes des [listes](LISTES-PRISM.md), des profils,
   du panel et des témoins. Contrôler à nouveau les composantes d'origine
   disjointes, les groupes et la provenance des contrôles techniques.
   Arrêt au moindre chevauchement ou doute non résolu. Aucun remplacement.
2. Entraîner sur les 284 origines DP7 uniquement. Conserver les 4 139
   sorties dans l'ordre fixé, la [régression forte](COMPARAISON-MODELES-DP7.md)
   de pénalité 10p, le centrage des résidus par médiane et la standardisation
   ARN apprise sur DP7. Prévoir aussi médiane, moyenne et voisin du même
   plan. Aucun ajustement ou filtrage à partir de la distribution DP8.
3. Tester le lecteur et le calcul sur données fictives. Commiter le plan,
   les dépendances et les tests. Après accord distinct, produire les
   prédictions à partir des profils seuls. Déposer hors Git les quatre
   matrices complètes de 265 × 4 139 prédictions finies. Commiter leurs
   empreintes, celles des axes, le code et l'environnement avant de
   joindre les réponses. Toute entrée manquante bloque cette étape.
4. Utiliser un verrou persistant créé exclusivement avant la première
   lecture des réponses. Le conserver même en cas d'erreur. Interdire
   une deuxième passe. Archiver les résultats agrégés et les motifs
   d'abstention sans données individuelles dans Git.

## Calcul unique

Appliquer les mêmes contrôles locaux que sur DP7, dont la séparation
des témoins, puis la médiane d'au moins deux répétitions valides. Une
origine sans cible entraîne une comparaison non mesurable. Exiger les
265 origines représentées et publier les couvertures par groupe et
l'étendue par origine. Aucun seuil global de complétude ne suffit à
écarter un biais. Ne jamais imputer les cibles ni retirer une origine
selon sa performance.

Mesure principale unique, MAE du modèle moins MAE de la médiane, en log2,
sur les mêmes sorties observables par origine puis à poids égal entre les
265 origines. Publier aussi les écarts à la moyenne et au voisin, les
abstentions et les [bornes sur panel complet](ROBUSTESSE-GAIN-DP7.md).

Pour l'incertitude, rééchantillonner les groupes de mesure entiers avec
remise, autant de groupes qu'à l'origine, 10 000 tirages NumPy default_rng
de graine 24122026. Garder toutes les origines de chaque groupe tiré avec
leur multiplicité. Publier les quantiles linéaires 2,5 % et 97,5 % des
écarts appariés. Signaler le faible nombre de groupes et le lot unique.

## Décision de transfert

- Comparaison non mesurable si un contrôle échoue ou si moins de deux
  groupes sont disponibles. Consigner le motif sans relancer.
- Signal de transfert sur couples observables si la borne haute de
  l'intervalle est strictement négative et si les deux autres références
  sont aussi battues en moyenne. Sinon, gain non établi. Publier les
  écarts, même défavorables.
- Ne conclure sur le signe pour le panel complet que si les bornes
  déterministes excluent zéro. Distinguer ce contrôle de l'intervalle
  de rééchantillonnage.

Le seuil zéro teste le sens du gain. Le gain minimal utile reste à
justifier avec le tuteur avant de qualifier le passage de confirmatoire.
Aucune conclusion sur le classement face à Open Targets, l'utilité
clinique ou la réplication indépendante dans un autre laboratoire.

## État de la préparation sur données fictives

Le [module](../../src/validation_dp8.py) calcule les quatre prédictions
sur des matrices déjà alignées. Pour le voisin, la différence de profils
est divisée par l'écart type d'apprentissage après soustraction des profils
bruts. Cela préserve les égalités symétriques que l'arrondi du centrage
séparé pouvait rompre. Les tests utilisent uniquement des matrices fictives.

La fonction `sceller` écrit quatre fichiers NumPy dans un répertoire neuf
et retourne les empreintes des fichiers et des axes ordonnés (origines,
sorties, groupes). Pour le futur passage réservé, le répertoire unique est
`data/controle-depmap/validation-dp8`. Le manifeste attendu dans
`docs/plans/EMPREINTES-DP8.json` contient les champs `predictions`,
`dependances` (SHA-256 des fichiers de DEPENDANCES) et les versions `numpy` et `python`.
Ce manifeste n'existe pas à ce stade.

La fonction `passage_reserve` vérifie les dimensions réelles et
l'engagement Git avant l'appel générique. Elle attend un lecteur différé
qui rend les axes et les triplets après contrôle qualité. La lecture
commence après création exclusive de `passage.lock`. Une interruption
peut laisser un verrou sans rapport. Le conserver. Ce verrou local protège
contre une relance dans le même répertoire, sans couvrir une autre copie
du dépôt ou une suppression manuelle. Le rapport agrégé reste hors Git.

## Vérification de la séparation et du lecteur le 24 décembre

La commande `python -B -m src.lecteur_dp8` reconstruit uniquement les listes
depuis les métadonnées et contrôle le panel. Le [lecteur](../../src/lecteur_dp8.py)
a retrouvé les empreintes des deux listes et du panel de 4 139 sorties.
Il vérifie 39 plaques et 32 colonnes pour chacun des deux rôles témoins
par plaque. Pour le centrage, les [témoins HTS](../CONTROLES-HTS.md)
sont propres à la lignée et à la plaque. Les colonnes techniques communes
n'impliquent donc pas la réutilisation des valeurs d'une autre lignée.

| Identifiants distincts | DP7 | DP8 | En commun |
|---|---:|---:|---:|
| Modèles retenus, un par origine | 284 | 265 | 0 |
| Membres HTS des familles retenues, modèles apparentés inclus | 290 | 266 | 0 |
| Profils ARN | 284 | 265 | 0 |
| Conditions de modèle | 284 | 265 | 0 |
| Groupes de mesure | 12 | 11 | 0 |

Les liens connus incluent les chemins indirects passant par des modèles
hors panel. Des parentés non documentées restent possibles. DP8 évalue
le transfert à d'autres origines du même programme expérimental.
La répartition entre lots confond effet technique et différence de population.

Le point d'entrée réel prévu est `valider_reserve`. Il vérifie d'abord les
métadonnées puis délègue à `passage_reserve`. Le lecteur différé ne peut
ouvrir la matrice HTS par ce chemin qu'une fois le verrou posé. Il vérifie
l'empreinte complète, sélectionne les lignes DP8 dans l'ordre des identifiants
triés et applique les mêmes contrôles locaux que DP7. Les [tests du lecteur](../../tests/test_lecteur_dp8.py)
utilisent une matrice fictive, y compris pour le contrôle de bout en bout.

## Conditions restantes avant le passage

Le seuil zéro est retenu uniquement pour rechercher un transfert statistique.
Aucun gain minimal d'intérêt pratique n'a été validé. Ce passage ne pourra
donc à lui seul fonder une affirmation d'utilité pratique. Avant toute
qualification confirmatoire, convenir du seuil utile avec le tuteur et
le consigner dans un amendement avant ouverture.

Commiter le plan, les dépendances et les tests. Figer l'environnement
et préparer le raccordement des profils ARN à la génération des prédictions.
Recueillir les accords distincts de préparation des prédictions et de passage
unique. Aucun fichier de prédictions réelles ni verrou DP8 créé pendant
ces contrôles. Aucune valeur de réponse DP8 examinée.
