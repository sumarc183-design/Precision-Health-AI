# Validation interne de développement DP7 — protocole du 23 décembre 2026

À commiter avant calcul. Cette expérience suit le [résultat négatif](../RESULTAT-DP7.md)
et l’[exploration des pertes](../SENSIBILITE-DP7.md). Les règles de qualité
sont choisies après examen de DP7. Les résultats seront descriptifs et ne
pourront servir à revendiquer une supériorité indépendante. DP8 reste fermé.

## Question et population

Quelle est l’augmentation de l’erreur de la régression quand des répétitions
supplémentaires manquent dans les données d’apprentissage ? Unité primaire,
l’origine. Population fixée par les [listes](LISTES-PRISM.md), 284 origines
DP7, 12 groupes de mesure de 22 à 25 origines, 4 139 sorties HTS fixées.
Aucun remplacement. Ne retirer aucune origine selon la qualité de sa prédiction.

Construire les triplets selon le [plan exploratoire](SENSIBILITE-DP7.md)
et utiliser la médiane des valeurs valides si au moins deux répétitions
restent. Laisser les cibles inobservées manquantes. La mesure porte sur
les couples observables, pas sur le panel complet du premier protocole.
Donner la couverture globale et par origine. Vérifier 1 054 093 couples
observables avant les masques. Arrêter si une origine n’a aucune cible
observable ou si une sortie observée dans le groupe écarté n'a aucune
valeur d'apprentissage avant perturbation.

## Séparation et modèles

Laisser à tour de rôle un groupe de mesure entier hors apprentissage.
Tous les groupes partagent le lot de détection DP7. Aucune valeur cible
du groupe écarté ne doit servir au centrage, à l'imputation ou au choix
des modèles. Les identifiants servent uniquement aux jointures.
Employer les 19 193 variables ARN de la [matrice](../AXES-MATRICES-PRISM.md).
Pour chaque pli, retirer les colonnes constantes et standardiser avec
les statistiques du seul apprentissage, écart type de population.

- Moyenne des réponses observées par sortie dans l'apprentissage.
- Voisin euclidien le plus proche parmi les profils d'apprentissage,
  moyenne en cas d'égalité.
- Régression multiréponse, intercept non pénalisé et pénalité unitaire
  sur les coefficients, résolution duale comme dans le [pilote](PILOTE-REPONSE-LIGNEES.md).

Pour le voisin et la régression, remplacer uniquement les réponses manquantes
de l'apprentissage par la moyenne d'apprentissage de la sortie. Cette
convention peut réduire artificiellement la variabilité. Ne jamais imputer
une réponse d’évaluation. Si une sortie n'a plus de valeur d'apprentissage,
déclarer le scénario non mesurable lorsqu’elle est nécessaire au calcul.

## Sensibilité et règle de lecture

Calculer d'abord la référence sans perte supplémentaire. Appliquer ensuite
les trois schémas de perte à 1 %, 5 % et 10 % après centrage, sans modifier
les témoins. Uniforme par répétition, groupé par couple origine–plaque,
puis suppression des valeurs les plus basses dans l'apprentissage du pli.
Pour ces dernières, choisir le nombre entier inférieur au taux demandé
multiplié par le nombre de valeurs disponibles, départager les ex æquo
par ordre de ligne, sortie et répétition. Pour les deux schémas aléatoires,
utiliser dix graines 2312 à 2321 et des masques emboîtés. Réutiliser le
masque d’une origine pour tous les plis où elle est en apprentissage.
La référence d'évaluation demeure fixe, même si la même origine est
masquée dans un autre pli. Aucun réglage d'hyperparamètre.

Mesure principale unique, variation appariée de l'erreur absolue moyenne
de la régression par rapport à la même régression sans perte supplémentaire.
Moyenner par origine puis à poids égal entre les 284 origines. Publier
la moyenne et l'étendue sur les graines, le nombre d'essais non mesurables,
les erreurs des deux références simples et la couverture. Ne pas agréger
les seuls essais réussis si un essai échoue.

Repère exploratoire proposé avant calcul, une hausse de plus de 5 % de
l'erreur initiale dans un essai, une inversion de l'avantage de la régression
face à la moyenne ou un essai non mesurable suffisent à signaler une fragilité.
Signaler aussi tout échec initial face à une référence. Ce seuil relatif
de travail est distinct du seuil de 0,05 log2 sur les cibles. Il ne valide
ni les absences naturelles, ni un usage clinique, ni le classement thérapeutique.
Une validation indépendante demanderait une étude et un engagement distincts.
