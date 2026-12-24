# DP7 — robustesse du gain sous données manquantes, 24 décembre 2026

Exploration décidée après la [comparaison](COMPARAISON-MODELES-DP7.md).
Plan à commiter avant exécution. Aucun accès aux réponses DP8. Aucune
sélection de modèle supplémentaire. Reprendre les 12 groupes exclus à tour
de rôle, 284 origines, 4 139 sorties, les mêmes profils, contrôles et médianes
d'au moins deux répétitions. Vérifier les 1 054 093 couples observables.

## Question principale

À prédictions fixes, les réponses absentes de l'évaluation pourraient-elles
inverser le gain face à la médiane ? Pour chaque couple, comparer les erreurs
absolues de la régression forte et de la médiane du pli. Pour une réponse
inconnue y et des prédictions a et b, la différence |a−y| − |b−y| est
comprise entre −|a−b| et +|a−b|. Les deux extrêmes sont atteignables en
prenant respectivement y = a et y = b. Ne remplir aucune cible absente.

Critère principal unique, borne supérieure de la différence moyenne sur
le panel complet, en log2. Additionner les différences observées et les
distances entre prédictions sur les absences, diviser par 4 139 pour chaque
origine puis moyenner les origines. Publier aussi la borne inférieure,
la contribution observée et le seuil moyen sur les couples manquants qui
annulerait le gain. Une borne supérieure strictement négative garantit le
signe pour ces prédictions fixes seulement. Sinon, le signe n'est pas garanti.
Cette analyse suppose qu'une réponse est définissable pour chaque couple.

## Fragilité de l'apprentissage, analyse secondaire

Refaire uniquement les deux prédictions comparées. Réutiliser la
standardisation des profils et la pénalité 10p du plan précédent. Retirer
dans chaque apprentissage les 1 %, 5 % et 10 % de répétitions valides les
plus basses après contrôle, selon la règle du [23](VALIDATION-INTERNE-DP7.md).
Ce scénario déterministe cible la fragilité déjà repérée. Il ne prétend
pas reproduire la cause réelle des absences. Recalculer les médianes des
deux bras. Évaluer sur les mêmes couples observés qu'avant retrait, à poids
égal par origine. Rapporter les deux MAE, leur différence et les groupes
améliorés. Si une sortie évaluée est sans apprentissage, le scénario entier
est non mesurable. Signaler toute inversion, égalité ou non-mesurabilité.

## Contrôles et décision

Reproduire avant retrait les MAE 0,4466493139731756 et 0,45066674601151263
à 1e-8 près, sinon suspendre. Si une prédiction manque pour le panel complet,
ne pas calculer les bornes. Aucun remplacement ni ajustement après lecture.
Distinguer dans la conclusion incertitude sur les cibles et fragilité à
l'entraînement. Même deux résultats favorables ne prouvent ni l'absence
de biais ni la généralisation à une population indépendante.
