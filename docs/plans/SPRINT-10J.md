# Sprint de faisabilité — 10 jours

Du 8 au 18 décembre 2026 pour l'étude de faisabilité. Le sprint se conclut
par une note **go / pivot / stop**. Après cette décision, le projet dispose
jusqu'au 31 janvier 2027 pour approfondir la piste retenue.

Avant d'ouvrir le jeu de test, consigner et commiter le protocole d'évaluation,
avec la version des données, le découpage, la référence et la règle de décision.
Les seuils sont figés à ce stade. Les essais de mise au point utilisent des données
synthétiques ou des partitions de développement distinctes.

## Objet

Répondre par des mesures, et non par des avis, aux sept questions de faisabilité
posées le 4 décembre 2026. Le sprint ne cherche pas à construire la plateforme : il
cherche à savoir si elle mérite d'être construite.

## Les sept questions, en critères vérifiables

### Q1 — Les outils sont-ils compatibles entre eux ?

**Mesure** : nombre de chaînes de deux outils de la liste qui fonctionnent de bout
en bout sur un cas synthétique, sans conversion manuelle entre les deux.

- Atteint si au moins une chaîne de deux outils fonctionne de bout en bout sur un cas
  synthétique.
- Échoué si aucune chaîne de deux outils ne remplit ce critère.

### Q2 — Quelles sont les données minimales nécessaires ?

**Mesure** : pour chaque moteur, la liste écrite des champs sans lesquels il ne produit
rien, obtenue en retirant les champs un par un.

- Atteint si la liste est établie pour les moteurs 1 et 2.
- Le résultat attendu est un tableau, pas un chiffre.

### Q3 — Peut-on intégrer un génome complet et des analyses biologiques ?

**Mesure** : un fichier de variants synthétique traverse la chaîne et ressort annoté,
avec le temps et la mémoire consommés.

- Atteint si la chaîne traite le fichier synthétique sans intervention manuelle.
- Échoué si le traitement dépasse les ressources de la machine disponible et qu'aucune
  solution locale ou distante compatible avec le budget validé n'est disponible.
- La couverture des gènes difficiles est déclarée, pas contournée. Un gène non couvert
  est écrit comme non couvert.

### Q4 — Quelle est la capacité réelle de prédiction ?

**Mesure principale** : différence de corrélation entre la simulation et une
référence simple fondée sur la réponse moyenne, calculée sur les mêmes observations
de test. La référence et tout décodeur sont ajustés sur les données de développement.
Le protocole fixe le type de corrélation, son niveau d'agrégation et la méthode
d'estimation de l'intervalle de confiance par unité indépendante avant le test.
Cette mesure porte sur la réponse transcriptionnelle dans le contexte expérimental.
Un jeu est admissible si son indépendance vis-à-vis du développement de CellGemma
est documentée selon les critères de [CONTAMINATION.md](../CONTAMINATION.md).

- **Go** si les moteurs 1 et 2 franchissent leurs critères et si la borne basse de
  l'intervalle de confiance à 95 % de l'écart est supérieure à zéro sur un jeu admissible.
- **Pivot** si les moteurs 1 et 2 franchissent leurs critères mais que la simulation
  échoue à ce seuil ou que Q4 est **non mesurable**. Le prototype porte sur les moteurs 1 et 2.
- **Stop** si les moteurs 1 et 2 échouent aux critères de validation du prototype.
- Q4 est **non mesurable** si l'indépendance du jeu ne peut pas être établie ou si
  les données disponibles ne permettent pas d'appliquer le protocole.

### Q5 — Quels sont les points de comparaison et les limites ?

**Mesure** : un tableau des points de comparaison publiés, avec pour chacun ce qu'il
mesure réellement et ce qu'il ne mesure pas.

- Atteint si les limites sont écrites noir sur blanc, y compris celles qui gênent le
  projet.

### Q6 — Quelles ressources et quel temps ?

**Mesure** : temps de calcul observé par cas traité, mémoire nécessaire, et estimation
chiffrée du coût d'un calcul distant si la machine locale ne suffit pas.

- Atteint si le chiffre est établi à partir d'une mesure, pas d'une estimation.
- Aucune ressource payante n'est engagée sans accord écrit de Marc.

### Q7 — Quels critères doit franchir le prototype au 31 janvier ?

**Validation des moteurs 1 et 2** : une exécution reproductible traite un VCF
synthétique de bout en bout et produit une piste de recherche avec la source,
sa version et le niveau de preuve. Un second cas vérifie la sortie
« données insuffisantes » lorsque des champs requis manquent. Le dossier de
validation consigne les entrées, les sorties attendues et observées, le temps,
la mémoire et les limites de couverture. Q3 distingue le passage d'un VCF
synthétique d'une validation d'intégration des analyses biologiques.

## Calendrier

| Échéance | Livrable |
| --- | --- |
| 18 décembre 2026 | État de Q1 à Q7, résultats disponibles, limites et décision **go / pivot / stop**. |
| 31 janvier 2027 | Échéance pour approfondir la piste retenue après la décision, avec un périmètre défini dans la note de fin de sprint. |

## Règles du sprint

1. Le jeu de test subit **un seul passage**. Aucun réglage après l'avoir vu.
2. Le découpage est fait par patient, ou par l'unité équivalente dans le jeu utilisé.
   Jamais par échantillon.
3. Une expérience, une mesure principale. Les mesures secondaires sont notées comme
   telles et ne servent pas à la décision.
4. Toute comparaison inclut un modèle simple. Un modèle complexe qui ne dépasse pas le
   modèle simple est un échec, et il est écrit comme tel.
5. Les résultats négatifs sont conservés dans le dépôt, pas effacés.

## Contenu de la décision du 18 décembre

Une note courte comportant :

- la réponse mesurée à chacune des sept questions ;
- la mesure principale de Q4 face à sa référence, ou la mention « non mesurable » ;
- le verdict : go, pivot ou stop, avec la règle qui l'a produit ;
- ce que le projet coûterait ensuite, en temps et en ressources ;
- ce que nous ne savons toujours pas.

## Ce que le sprint ne fait pas

- Un **go** sur Q4 valide un seuil de performance expérimentale. L'utilité
  clinique et le bénéfice pour un patient restent à établir.
- Aucune donnée de patient réel n'est utilisée, à aucun moment.
- Aucune prescription, aucune dose, aucun diagnostic n'est produit, même à titre
  d'illustration.
- Les règles de sécurité et les calculs sont du code testé. Aucun modèle de langage ne
  décide d'un seuil ni d'une règle.
