# DP7 — apprendre l’appartenance aux dix premières positions

Plan de développement du 30 décembre 2026 à publier avant le calcul.
Le [résultat du 29 décembre](../TOP10-DP7.md) est connu et motive cette
hypothèse. Un modèle ajusté à l’amplitude des réponses peut améliorer
l’ordre global sans améliorer la liste courte. Conserver la liste de dix
et apprendre directement une cible d’appartenance. Aucune modification
du modèle après observation du résultat, aucune consultation de DP8,
de REP1M ni du tirage de classement.

## Modèle et référence

Dans chacun des douze plis historiques, garder un groupe de mesure entier
à l’écart. Sur les onze autres, représenter chaque sortie observée par
son poids d’appartenance aux dix valeurs les plus basses de son origine.
Appliquer le partage uniforme des places à égalité déjà publié. Exclure les
sorties manquantes du calcul des poids et des dénominateurs de fréquence.

La référence principale classe par fréquence décroissante d’appartenance
parmi les origines où la sortie est observée. Elle vise directement la
même tâche, sans profil ARN. Le modèle ajoute une régression des écarts
à cette fréquence. Conserver la standardisation sur l’apprentissage, le
produit scalaire divisé par le nombre de variables et la pénalité 10 de
la régression forte. Une absence apporte zéro au résidu centré. C’est une
hypothèse de retrait vers la fréquence. Le score obtenu sert au tri
décroissant, sans interprétation probabiliste. Aucun ajustement de seuil,
de pénalité ni de pondération entre groupes.

## Mesure et garde-fous

Conserver le [protocole de précision à dix](TOP10-DP7.md), dont les
effectifs, les empreintes des données, les erreurs de référence, les
abstentions, la gestion des égalités et les bornes sur les absences.
Reproduire à 1e-10 près les précisions publiées de la médiane
(0,273943661971831) et de la régression d’amplitude (0,272887323943662).
Suspendre en cas de divergence. Aucune origine remplacée.

Mesure principale unique, différence de précision à dix du modèle ARN
d’appartenance et de la fréquence seule sur les mêmes sorties observées,
appariée puis moyennée à poids égal par origine. Publier les retraits
successifs d’un groupe sans réentraînement et les nombres de gains,
égalités et pertes. Comparer aussi à la médiane et à la régression
d’amplitude, puis au même modèle d’appartenance avec les profils échangés
dans le groupe écarté suivant le [contrôle d’appariement](APPARIEMENT-ARN-DP7.md).

Retenir le signal ARN pour cette tâche seulement si l’écart principal
reste positif après chaque retrait et si le modèle bat en moyenne tous
les témoins, avec la tolérance 1e-12 déjà employée. Sinon ne pas retenir
ce signal, même si la fréquence seule dépasse la médiane. Ne conclure à
la robustesse aux absences que si la borne basse du panel complet est
positive. Les fréquences peuvent dépendre de la couverture des mesures.
Un seul calcul réel, rapport agrégé hors Git, résultat négatif compris.
Aucune conclusion indépendante ou thérapeutique ni comparaison à Open Targets.
