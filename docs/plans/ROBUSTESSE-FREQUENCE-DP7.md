# DP7 — la fréquence garde-t-elle son avantage quand des réponses manquent ?

Plan du 30 décembre 2026 à publier avant calcul. Développement uniquement.
La [comparaison précédente](../APPRENTISSAGE-TOP10-DP7.md) a montré
+13,11 points pour la fréquence face à la médiane parmi les sorties observées.
Les bornes publiées concernaient la correction ARN face à la fréquence.
Ici, comparer uniquement les deux références simples. Aucun réglage,
aucun accès à DP8, à REP1M ni aux cas réservés. Aucun export individuel.

## Périmètre et vérifications

Conserver les 284 origines, les 12 groupes et les 4 139 sorties de DP7.
Appliquer les contrôles historiques du [plan de précision à dix](TOP10-DP7.md).
Dans chaque pli, apprendre la médiane et la fréquence sur les onze autres
groupes, selon les définitions du 30 décembre. Ne modifier ni les absences
d’apprentissage ni les modèles après coup. Exiger 1 054 093 observations,
une valeur d’apprentissage par sortie et par pli, des scores finis et la
reproduction des précisions observées 0,4050212852678774 et
0,273943661971831 à 1e-10 près. Sinon publier « données insuffisantes ».

## Critère principal et analyse de sensibilité

Fixer les dix premières prédictions de chaque règle sur le panel complet
avant restriction aux réponses connues. Le seul critère principal est la
**borne inférieure de l’écart de précision à dix, fréquence moins médiane**,
à poids égal par origine. Garder la même vérité hypothétique pour les deux
règles. Départager les égalités en poids fractionnaires comme le 29 décembre.

Pour chaque origine et chaque nombre m de réponses inconnues parmi les dix
vraies premières, conserver les 10 − m meilleures réponses connues et ajouter
les m plus petites différences de poids prédits parmi les inconnues pour
la borne basse, les m plus grandes pour la haute. Diviser par dix. Pour
chaque plafond de 0 à 10, retenir les extrêmes sur tous les m possibles
sans dépasser ce plafond, puis moyenner sur les origines. Le plafond de
dix impose zéro restriction. Vérifier la concordance des deux extrêmes
avec le calcul historique par origine à 1e-12 près.

Publier les onze intervalles, le premier plafond pour lequel la borne basse
cesse d’être positive et la part observée des prédictions de chaque règle.
Le plafond zéro conserve les prédictions faites sur toutes les sorties.
Il ne reproduit donc pas nécessairement l’écart calculé en classant
seulement les sorties observées. Les plafonds sont des hypothèses par
origine, sans probabilité attribuée. Aucun plafond choisi après mesure.

Retenir un avantage robuste aux absences d’évaluation uniquement si la
borne basse sans restriction dépasse 1e-12. Sinon ne pas conclure à un
gain robuste, même si les premiers plafonds sont favorables. Il ne s’agit
ni d’une validation indépendante ni d’une comparaison avec Open Targets.
Un seul passage et un rapport agrégé, y compris si le résultat est négatif.
