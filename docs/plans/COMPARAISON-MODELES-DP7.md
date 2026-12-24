# Apport des profils ARN sur DP7 — 24 décembre 2026

Plan à commiter et pousser avant calcul. Développement exploratoire après
l'échec de la régression unitaire face à la moyenne. DP8 reste fermé.
Aucun réglage sur les erreurs de cette comparaison.

## Population et mesure unique

Reprendre les [règles du 23 décembre](VALIDATION-INTERNE-DP7.md) sans perte
supplémentaire. Une passe sur les 12 groupes exclus à tour de rôle, dans
l'ordre trié. Les 284 origines, 19 193 variables ARN et 4 139 sorties sont
fixées. Médiane d'au moins deux répétitions valides, 1 054 093 couples.
Aucune cible évaluée imputée, aucun remplacement. Arrêt si une origine
est sans cible, une sortie évaluée sans observation d'apprentissage ou
un calcul non fini. Reproduire les erreurs de la régression unitaire,
de la moyenne et du voisin à 1e-8 près (respectivement 0,4952441662,
0,4539488556 et 0,6077233766), sinon suspendre l'interprétation.

Critère principal unique, différence appariée d'erreur absolue moyenne
en log2 entre la régression fortement régularisée et la médiane par sortie.
Moyenner sur les sorties observables de chaque origine, puis à poids égal
entre origines. Une différence négative favorise la régression.

## Comparaisons fixées

Conserver les trois témoins du 23 et ajouter la médiane des observations
d'apprentissage de chaque sortie. Pour les nouveaux modèles, prédire une
correction de cette médiane. Résidu manquant d'apprentissage fixé à zéro.
Standardiser les profils sur le seul apprentissage comme le 23. Diviser
les produits scalaires par le nombre p de colonnes non constantes.

- Principal, régression duale sur ces produits, pénalité 10 (10p avant division).
- Réduction de dimension, même calcul limité aux 16 premières composantes
  d'apprentissage, au plus le rang disponible.
- Non linéaire, noyau gaussien exp(−distance² / s), s médiane des distances
  au carré entre paires distinctes d'apprentissage. Centrer dans l'espace
  du noyau par rapport à l'apprentissage, pénalité 1. Arrêt si s est nul.
- Effet de groupe, modèle principal après soustraction de la moyenne
  des résidus observés par groupe et sortie d'apprentissage, avant mise
  à zéro des absences. Aucun décalage estimé sur le groupe exclu.
- Témoin négatif, modèle principal avec permutation des profils dans
  chaque groupe d'apprentissage trié, générateur NumPy default_rng
  initialisé à 2412 plus l'indice du pli à partir de zéro.

## Lecture

Publier toutes les erreurs, les écarts à la moyenne et à la médiane,
les groupes améliorés et l'étendue de l'écart à la médiane en retirant
successivement chaque groupe du bilan, sans réentraînement. Décrire par
groupe la couverture, l'erreur et le résidu signé (prédiction moins mesure)
du modèle principal. Une concentration par groupe ne prouve pas sa cause.

Retenir une piste principale à vérifier seulement si elle bat la médiane,
la moyenne et le témoin permuté et conserve un écart strictement négatif
à la médiane dans chaque retrait. Les autres modèles restent descriptifs.
Une permutation unique ne fournit pas de test statistique. Aucune conclusion
sur les réponses absentes, la généralisation indépendante, le classement
face à Open Targets ou l'utilité clinique.
