# Jeux de données exclus du test

Règle du projet : le jeu de test ne doit pas avoir servi au développement des modèles
que nous évaluons. Ce fichier liste ce qui est exclu, et pourquoi.

Vérifié le 8 décembre 2026 sur la fiche officielle du modèle.

## CellGemma — jeux utilisés pendant son entraînement

Ces jeux ont servi au réglage fin de CellGemma. Ils sont **interdits comme jeu de test**
dans ce projet. Les utiliser mesurerait la mémoire du modèle, pas sa capacité à
généraliser.

### Molécules

| Jeu | Nature |
| --- | --- |
| Tahoe-100M | criblage chimique sur lignées cellulaires |
| SciPlex 3 | criblage chimique, trois lignées |
| EmeraldBay | pharmacologie, lignées cancéreuses |
| LINCS L1000 | criblage chimique, mesure en masse |

### Perturbations génétiques

| Jeu | Nature |
| --- | --- |
| Norman | activation combinatoire |
| Nadig & Replogle | interférence, quatre lignées |
| Virtual Cell Challenge | extinction de gènes |

### Cytokines et cohortes

| Jeu | Nature |
| --- | --- |
| Parse 10M PBMC | cytokines, plusieurs donneurs |
| Dong PBMC | cytokines, sous-populations |
| TISCH2 | cohortes cliniques |

## Jeux utilisés avant le réglage fin

CellGemma a d'abord été entraîné sur des profils non perturbés issus de **CZ CELLxGENE**,
du **Human Cell Atlas** et de **scBaseCount**, ainsi que sur des résumés de fonction de
gènes issus de la littérature (**WikiCrow**).

Conséquence : un jeu de test tiré de ces atlas est également écarté pour toute mesure
portant sur l'expression de base.

## Ce que cela implique pour le sprint

Les 32 découpages de généralisation publiés par les auteurs sont des **découpages
internes** à ces mêmes jeux : perturbation inédite, mécanisme inédit, lignée inédite,
donneur inédit. Ils mesurent la généralisation à l'intérieur d'un jeu connu, pas vers un
jeu inconnu.

Notre question est différente, et c'est celle du sprint : le modèle tient-il sur un jeu
qu'il n'a jamais vu du tout ?

Deux conséquences pratiques :

1. Il faut un jeu de test **hors de toutes les listes ci-dessus**. Sa recherche est une
   tâche du sprint, et son absence est en soi un résultat à écrire.
2. Les décodeurs disponibles sont propres aux jeux d'entraînement. Sur un jeu nouveau
   mesuré autrement, il faudrait réentraîner un décodeur — ce qui consomme des données
   du jeu nouveau et réduit d'autant ce qui reste pour tester.

## Référence à battre

Les auteurs publient pour chaque découpage un modèle de référence très simple, fondé sur
la réponse moyenne. Toute mesure que nous produisons est accompagnée de cette référence.
Un résultat qui ne la dépasse pas est écrit tel quel.
