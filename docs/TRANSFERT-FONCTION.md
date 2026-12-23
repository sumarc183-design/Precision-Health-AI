# Référence entre gènes et fusion exploratoire

Plan de développement du 23 décembre 2026. Les deux gènes ont déjà été
observés. Aucune conclusion de généralisation à des gènes inédits.

Pour chaque condition KCNQ1, estimer sur CBL seul la médiane des mesures
par couple ordonné de résidus, avec repli sur la médiane globale de CBL
quand le couple manque. Pour CBL, utiliser uniquement KCNQ1 variant seul,
condition choisie sans coexpression. Ne jamais apprendre sur une deuxième
condition du même gène. Les différences de mesure entre essais limitent
l’interprétation du transfert.

Comparer la référence par médiane à AlphaMissense et à une fusion sans
ajustement. Dans chaque position, additionner les rangs moyens de la médiane
et du score AlphaMissense inversé. Garder les égalités, sans poids appris.
Mesure principale identique au [contrôle par position](ORDRE-POSITION.md).
Afficher les cas de repli et les changements de sens entre prédicteurs.
En cas de désaccord l’analyse reste descriptive. Aucune règle du moteur
de classement ne change. Les prédictions AlphaMissense sont préexistantes,
pas réentraînées ou garanties indépendantes par ce découpage.

## Résultats

| Essai cible | AlphaMissense | Médiane transférée | Fusion | Écart fusion − AM | Replis |
| --- | ---: | ---: | ---: | ---: | ---: |
| CBL | 56,67 % | 55,74 % | 56,93 % | +0,26 point | 0 / 850 |
| KCNQ1 avec coexpression | 53,05 % | 50,32 % | 52,24 % | −0,82 point | 1 431 / 11 464 |
| KCNQ1 variant seul | 56,58 % | 50,39 % | 54,39 % | −2,19 points | 1 363 / 10 951 |

Les écarts sont calculés avant arrondi. Parmi les paires ordonnées sans
égalité par les deux prédicteurs, leurs ordres sont opposés pour 2 622 sur
7 495, 36 486 sur 83 598 et 33 599 sur 76 786 respectivement. Ce diagnostic
ne consulte pas les valeurs mesurées pour départager les désaccords.

**Décision.** Garder la fusion hors du moteur. L’amélioration descriptive
sur CBL est faible et les deux mesures KCNQ1 se dégradent. Les deux
conditions partagent de nombreuses substitutions et une publication.
Les différences de couverture et d’essai empêchent d’attribuer l’écart
au seul changement de gène. Aucun gain de classement des maladies ne peut
être déduit. Rejeu avec `python -B -m src.transfert_fonction`.
