# DP7 — l’ordre prédit dépend-il du bon profil ARN ?

Plan de développement du 29 décembre 2026 à publier avant le calcul.
L’[accord déjà observé](../ORDRE-REPONSES-DP7.md) est connu. Ce contrôle
apparié évalue la spécificité du modèle existant sans modifier ses paramètres.
Aucun accès aux réponses DP8, à REP1M ni aux cas de classement réservés.

## Population et calcul

Reprendre sans changement le [protocole d’ordre](ORDRE-REPONSES-DP7.md),
les sources vérifiées et le modèle fortement régularisé. Pour les 284 origines
des 12 groupes de DP7, chaque groupe est prédit en bloc après apprentissage
sur les onze autres. Exiger les 4 139 sorties, les 1 054 093 observations,
la reproduction des quatre erreurs moyennes historiques à 1e-8 près et des
1 993 810 082 paires distinctes de réponses observées. Sinon suspendre.

Pour chaque origine i, évaluer son ordre observé avec sa propre prédiction,
puis avec **chacune** des autres prédictions du même groupe. Le modèle,
les sorties observées chez i et les paires comparées restent identiques.
Ne jamais utiliser le masque d’observation du donneur de la prédiction.
Comparer les paires sans égalité observée. Une égalité prédite vaut 0,5,
une inversion 0 et un accord 1. Un groupe de moins de deux origines, une
origine sans paire ou une prédiction requise manquante invalide le bilan.

## Mesure et décision

Critère principal unique, moyenne à poids égal par origine de l’accord propre
moins l’accord moyen des autres profils du groupe. Publier les écarts en
points de pourcentage. Le témoin échangé représente l’espérance sous un
réappariement uniforme sans point fixe au sein du groupe. Aucun tirage
aléatoire ni choix du meilleur donneur. Les échanges ne sont pas indépendants.

Publier les accords de la médiane et de la moyenne d’apprentissage, ainsi
que celui de la régression à profils d’apprentissage permutés déjà définie.
La médiane commune doit être invariante par échange. Indiquer le nombre de
groupes en progrès et les extrêmes obtenus en retirant successivement chaque
groupe du bilan sans réentraîner. Compter aussi les origines améliorées,
à égalité et dégradées, avec une tolérance numérique de 1e-12.

Retenir la piste seulement si le gain principal reste strictement positif
après chaque retrait et si le bon appariement bat les trois témoins simples
en moyenne. Sinon ne pas retenir cette piste sur ce contrôle. Aucun verdict
de supériorité indépendante. Les plis partagent des données, les absences
peuvent être sélectives et la spécificité peut refléter des caractéristiques
communes à certaines lignées. Aucune conclusion sur un mécanisme causal,
un premier rang thérapeutique ou la comparaison à Open Targets.

Une exécution réelle, rapport agrégé uniquement hors Git. Aucun export de
profil, de réponse ou de classement individuel.
