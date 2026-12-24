# DP7 — le modèle améliore légèrement l’ordre des réponses observées

Le 24 décembre 2026, sur les 284 origines de développement, la régression
améliore l’accord moyen de **0,484 point de pourcentage** face à la médiane.
Les douze groupes progressent. L’écart reste positif après retrait successif
de chaque groupe du bilan, de +0,453 à +0,507 point. Le critère du
[plan](plans/ORDRE-REPONSES-DP7.md) permet de retenir cette piste pour une
vérification ultérieure.

| Prédiction | Accord moyen par origine |
|---|---:|
| Régression ARN fortement régularisée | 66,004 % |
| Médiane d’apprentissage par sortie | 65,520 % |
| Moyenne d’apprentissage par sortie | 65,419 % |
| Régression avec profils permutés dans les groupes | 65,334 % |

Pour une origine donnée, on compare les paires de sorties observées dont les
mesures diffèrent. Un ordre correct vaut un point, une égalité prédite un
demi-point. On donne le même poids à chaque origine. Les 1 993 810 082 paires
réutilisent les mêmes mesures et ne constituent pas autant de cas indépendants.

Les quatre erreurs absolues moyennes du [contrôle précédent](COMPARAISON-MODELES-DP7.md)
sont reproduites à 1e-8 près. La mesure d’ordre apporte une information
supplémentaire sur les mêmes données. Le résultat ne permet pas de conclure
sur les premières positions du classement, les réponses manquantes ou
la pertinence thérapeutique. La permutation unique est descriptive.

Cette analyse n’évalue pas Open Targets. Elle ne modifie ni les prédictions
déjà scellées ni la mesure principale de [DP8](plans/VALIDATION-DP8.md).
Aucune réponse DP8 n’a été utilisée dans ce calcul.

## Traçabilité

- Plan et code publiés avant exécution dans `56a97f4a8d5f1dbd9fe0775234c8f3ab53420b2e`.
- Exécution locale de `python -B -m src.ordre_reponses_dp7`.
- Rapport agrégé hors Git, `data/controle-depmap/ordre-reponses-dp7.json`.
- SHA-256 du rapport, `9b4c3598577e8c52266f57e86a6437a82004eb7eb0a56c96d4c83d3bd1629ebb`.
