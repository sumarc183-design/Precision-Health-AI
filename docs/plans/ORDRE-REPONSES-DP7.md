# DP7 — le profil ARN améliore-t-il l'ordre des réponses expérimentales ?

Projet de développement du 24 décembre 2026. La [comparaison des erreurs](../COMPARAISON-MODELES-DP7.md)
a déjà été consultée. Cette question est exploratoire et ne modifie aucun
critère du [passage réservé](VALIDATION-DP8.md). Aucun accès aux cibles DP8,
au tirage des variants ou à une nouvelle source. Commiter avant calcul réel.

## Ce que l'on compare

Reprendre les 284 origines et les 4 139 sorties DP7, dans les 12 plis par
groupe de mesure, sans réajuster les paramètres. Utiliser uniquement les
1 054 093 couples observés, selon les mêmes règles de répétition et de
qualité que la [comparaison initiale](COMPARAISON-MODELES-DP7.md). Les
prédictions et toutes leurs statistiques d'apprentissage excluent le groupe
évalué. Exiger les mêmes sorties observables pour les quatre bras.

- Régression fortement régularisée, centrée sur la médiane.
- Médiane par sortie dans le seul apprentissage, référence principale.
- Moyenne par sortie dans le seul apprentissage.
- Même régression avec permutation des profils d'apprentissage à l'intérieur
  des groupes, selon le témoin du 24 décembre. Une seule permutation.

Avant interprétation, reproduire à 1e-8 près les quatre MAE déjà publiées,
respectivement 0,4466493139731756, 0,45066674601151263, 0,4539488556077034
et 0,452025282826203. En cas de divergence, suspendre l'analyse.

## Mesure unique

Pour chaque origine, prendre toutes les paires non ordonnées de sorties
observées dont les mesures sont différentes. Compter 1 pour un ordre
concordant, 0 pour une inversion et 0,5 pour une égalité prédite.
Une cible absente ne reçoit aucune valeur. Si une origine n'a aucune paire
comparable, ou si une prédiction requise manque, le résultat est non mesurable.
Conserver les différences faibles, sans seuil choisi sur les résultats.

Le critère principal est l'accord de la régression moins celui de la médiane,
apparié par origine, puis moyenné à poids égal sur les 284 origines. Une
valeur positive favorise la régression. Publier les accords des quatre bras,
le nombre de paires comparables, les groupes améliorés et l'étendue de
l'écart en retirant successivement un groupe du bilan sans réentraînement.
Les paires d'une même origine partagent leurs mesures et ne sont pas
indépendantes. Ne leur attribuer aucun effectif statistique supplémentaire.

Retenir une piste à vérifier seulement si le modèle bat les trois témoins
en moyenne et conserve un avantage strict sur la médiane dans chacun des
douze retraits. Publier aussi les résultats défavorables. Aucun classement
nominatif n'est produit.

## Limites pour la demande du tuteur

L'accord peut être élevé si toutes les origines partagent un ordre commun.
La comparaison à la médiane mesure l'apport au-delà de cet ordre. Une baisse
de MAE à elle seule ne garantit aucune amélioration de rang.

Cette mesure porte sur des réponses de lignées et sur des identifiants
Broad qui ne correspondent pas nécessairement à des molécules distinctes.
Elle ne vérifie ni la pertinence des premières positions, ni une efficacité
thérapeutique, ni la découverte d'une association absente des bases. Le
[classement face à Open Targets](PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md)
reste une évaluation distincte. Les absences naturelles et les effets
de lot peuvent biaiser le résultat.
