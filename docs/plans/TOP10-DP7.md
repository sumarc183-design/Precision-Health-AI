# DP7 — les dix premières positions

Plan exploratoire du 29 décembre 2026 à publier avant calcul. Le gain sur
[l’ordre global](../ORDRE-REPONSES-DP7.md) et celui du [contrôle par échange](../APPARIEMENT-ARN-DP7.md)
sont connus. Ils ne renseignent pas directement sur une liste courte.
Choix de conception unique, dix positions parmi les valeurs les plus
basses, sans valeur de seuil clinique. Aucun autre seuil ne sera essayé
pour ce bilan. Aucune sortie nominative, aucune réponse réservée consultée.

## Population et mesure principale

Garder le modèle, les paramètres, les contrôles de qualité et les 12 plis
par groupe de DP7. Exiger les 284 origines, les 4 139 sorties, les 1 054 093
observations et les quatre erreurs absolues moyennes du protocole d’ordre
à 1e-8 près. Aucune exclusion. Pour chaque origine, restreindre tous les
classements aux mêmes sorties observées. Suspendre avec au plus dix valeurs
observées, une origine sans variation, une sortie sans apprentissage parmi
les observations requises ou une prédiction requise non finie.

La précision à dix est la fraction des dix premières prédictions retrouvée
dans les dix premières observations. À la coupure, répartir les places
restantes uniformément entre les ex æquo. Prendre le produit scalaire des
poids de sélection observés et prédits divisé par dix, soit l’espérance
avec départages indépendants. Aucun ordre de colonne ne départage une égalité.

**Seul critère principal** — précision de la régression fortement régularisée
moins celle de la médiane d’apprentissage, appariée puis moyennée à poids
égal par origine. Rapporter en points de pourcentage. Compter les hausses,
égalités et baisses avec une tolérance de 1e-12. Publier l’étendue après
retrait successif d’un groupe du bilan sans réentraîner. Indiquer aussi les
précisions de la moyenne, de la permutation à l’apprentissage et des profils
échangés du même groupe, avec le masque de l’origine évaluée.

## Sensibilité aux absences

Séparément, figer les dix prédictions sur le panel complet, y compris les
sorties sans observation. Si une sortie n’a aucune donnée d’apprentissage
dans un pli, suspendre cette sensibilité pour tout le panel. Publier la
part observable des dix positions des deux bras et des bornes du même
écart sur le panel complet. Pour chaque origine, envisager de zéro à dix
sorties manquantes parmi les dix vraies premières, dans la limite disponible.
Pour m manquantes, les 10 − m autres sont les premières observées. Utiliser
les m plus petites puis les m plus grandes différences de poids prédits
parmi les manquantes. La vérité hypothétique est commune aux deux bras.
Prendre les extrêmes par origine puis leur moyenne. Ces bornes ne sont
ni des intervalles de confiance ni un modèle probabiliste des absences.

## Décision de développement

Retenir la piste sur observations seulement si chaque retrait laisse un
écart positif et si la régression dépasse tous les témoins en moyenne
(tolérance 1e-12). Sinon ne pas la retenir sur cette mesure. Ne parler de
robustesse aux absences que si la borne basse du panel complet est positive.
Publier les résultats négatifs. Un passage DP7, rapport agrégé hors Git.
Aucune conclusion sur la validation indépendante, le moteur mécanistique,
Open Targets ou l’utilité thérapeutique.
