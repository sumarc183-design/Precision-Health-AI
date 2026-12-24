# DP7 — effet de la sélection des sorties, 24 décembre 2026

Plan exploratoire à commiter et pousser avant calcul. Les [bornes](ROBUSTESSE-GAIN-DP7.md)
ne garantissent pas le signe sur le panel complet. Examiner si le profil
des sorties manquantes peut favoriser la régression sur des réponses connues.

## Population et contrôle

Reprendre exactement la [comparaison](COMPARAISON-MODELES-DP7.md) pour
la régression forte et la médiane, en excluant successivement chacun des
12 groupes. Vérifier leurs MAE à 1e-8 près (0,4466493139731756 et
0,45066674601151263), 284 origines, 4 139 sorties, 1 054 093 couples
observés et 89 origines complètes. Aucune nouvelle source. DP8 fermé.

## Critère principal

Calculer pour chaque origine complète la différence d'erreurs absolues
(régression moins médiane) par sortie. À prédictions fixes, appliquer
successivement les 284 masques de disponibilité aux 89 origines complètes,
y compris les masques complets. Pour chaque paire, soustraire la différence
moyenne sur panel complet de celle sur sorties conservées. Mesure unique,
moyenne de ces déplacements à poids égal entre masques et entre origines.
Une valeur négative indique un avantage apparent supplémentaire pour la
régression sous cette redistribution des masques.

Présenter aussi l'écart avant et après masquage, les extrêmes du déplacement
moyen par masque, les masques qui annulent ou inversent un gain moyen initial
et les déplacements moyens par groupe donneur. Les masques sont réutilisés.
Les paires ne sont pas des observations indépendantes. Cette simulation
rompt volontairement le lien entre origine et défaut de mesure. Elle ne
peut identifier le biais réel sur les valeurs inconnues.

## Diagnostics descriptifs

Publier les taux d'absence par groupe, les extrêmes par sortie et par
origine, les effectifs et écarts observés à poids égal par origine pour
les lignes complètes et incomplètes. Mesurer aussi la distance absolue
entre prédictions sur couples présents et absents, à poids égal par couple.
Une différence indique une exposition différente au risque d'inversion,
sans renseigner la direction de l'erreur sur les absences.

Suspendre si contrôle non reproduit, cible entièrement absente pour une
origine ou prédiction manquante. Aucun remplacement, seuil adapté ou
nouveau modèle. Ne pas extrapoler aux origines incomplètes. Les résultats
guident le choix de la population de validation et ne débloquent pas DP8.
