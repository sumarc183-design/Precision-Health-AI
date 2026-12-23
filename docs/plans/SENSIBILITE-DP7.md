# Sensibilité aux absences sur DP7 — exploration du 23 décembre 2026

Étude de développement distincte du [verdict initial](../RESULTAT-DP7.md).
Plan écrit avant les simulations, après inspection de la répartition des
défauts. Aucune évaluation confirmatoire, aucun changement du panel initial,
aucun ajustement sur DP8. Les seuils ci-dessous sont des hypothèses de
travail proposées pour apprécier la sensibilité numérique.

## Population et mesure

Sur les 284 origines et 4 139 sorties DP7 fixées, séparer les contrôles
des répétitions expérimentales. Pour ce scénario descriptif, exiger au
moins 24 des 32 témoins de chaque rôle par plaque et deux plaques utilisables
sur trois par support. Conserver le seuil de séparation robuste de 2 du
[protocole initial](QUALITE-HTS.md) sur les témoins valides de ces plaques.
Ne jamais remplacer un témoin manquant par celui d'une autre lignée.
Une plaque sans témoin exploitable ne contribue pas au centrage.

Compter la couverture à trois, deux puis une répétition minimum. Ne pas
imputer les cibles totalement absentes. Aucune suppression d'origine pour
faire remonter la couverture. Pour mesurer une déformation connue, simuler
seulement sur les triplets initialement complets après ces contrôles.
La référence est la médiane observée des trois valeurs centrées, sans
prétention à une vérité biologique.

## Simulation

Comparer la médiane exigeant trois, deux ou une valeur. Tirages emboîtés
de 1 %, 5 % et 10 % de pertes **supplémentaires** sur les répétitions,
après centrage. Graine 2312, dix tirages par scénario aléatoire. Trois
schémas de perte, uniforme par valeur, groupé par origine et plaque
de détection, puis ciblé sur les valeurs centrées les plus basses.
Ce dernier est un stress déterministe, avec départage aléatoire des
égalités. Les taux effectifs seront publiés. Les témoins restent fixes.

Mesure principale unique, écart absolu moyen entre médiane dégradée et
médiane initiale, d'abord par origine puis à poids égal entre origines.
Rapporter aussi le sens de l'écart, la couverture et le nombre d'origines.
Une méthode qui s'abstient sur les triplets affectés peut masquer une
dégradation. Ne pas conclure sur ses seuls survivants. Pour chaque méthode,
signaler les origines sans référence complète ou sans mesure restante.

Seuils de vigilance proposés avant simulation, écart supérieur à 0,05
unité log2, couverture sous 95 % des triplets de référence ou perte
d'une origine représentée. Examiner chaque scénario séparément. Ces
repères ne constituent pas une marge de non-infériorité clinique.

Cette étape mesure la stabilité des cibles. Elle ne démontre ni l'absence
de biais dans les absences naturelles, ni la stabilité du classement ou
de la régression. L'effet sur les erreurs prédictives réelles exige un
protocole séparé, commité avant évaluation, avec les mêmes cibles observées
pour tous les modèles et une séparation par lots à l'intérieur de DP7.
