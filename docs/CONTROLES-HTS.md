# PRISM primaire HTS — correction du 23 décembre 2026

**Décision.** Le rattachement des dix lignes CONTROL ne bloque plus le
centrage primaire HTS. Pour cette série, utiliser les colonnes véhicule
de la même lignée et de la même plaque de détection. Les codes techniques
du [scénario fictif](SEPARATION-PRISM.md) ne sont pas requis pour HTS.
Cette correction ne valide ni le contrôle qualité ni la séparation des lots.

## Résolution de la contradiction

La notice générale de PRISM décrit une correction par codes techniques.
Dans [Corsello et al., 2020, Extended Data Fig. 1b et méthodes](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328899/),
les séries citées pour l’ajout de ces codes sont HTS002, MTS005 et MTS006.
La méthode distingue les mesures antérieures à leur introduction.
Le [script primaire du Broad, lignes 113 à 124](https://github.com/broadinstitute/repurposing/blob/8494cdc5876a7631afa6115a7263fda55e54e15d/primary_processing_script.R#L113-L124)
centre directement les logarithmes par lignée, plaque de détection et série.
Le [script secondaire](https://github.com/broadinstitute/repurposing/blob/8494cdc5876a7631afa6115a7263fda55e54e15d/secondary_processing_script.R#L138-L141)
comporte une branche distincte pour les codes. Ne pas l’étendre au primaire.

Scripts consultés le 23 décembre 2026, révision `8494cdc5876a7631afa6115a7263fda55e54e15d`.
Aucune licence explicite identifiée dans ce dépôt. Lecture documentaire
uniquement, sans copie ni exécution des scripts. SHA-256 des fichiers consultés.

- Primaire, `998125de2997d93339b9b15b0ae2c67d3a3aec8d220669f2af028a36ed3a59ff`
- Secondaire, `778f14800ff5f36423eb91a08c826b6c086db93711cf15a665db1ccd93b6e128`

## Vérification hors ligne

Lancer `python -B -m src.controles_hts`. Le [module](../src/controles_hts.py)
lit uniquement les tables de métadonnées des [répétitions](ORIGINES-PRISM.md)
et des [conditions regroupées](RECOUVREMENT-PRISM.md), PRISM 19Q4 v4,
CC BY 4.0, après vérification des empreintes. Il ne charge aucune matrice.

| Contrôle HTS | Résultat |
| --- | ---: |
| Plaques de détection | 39 |
| Témoins véhicule par plaque | 32 |
| Témoins positifs par plaque | 32 |
| Positions expérimentales distinctes par couple support–puits | 4 155 |
| Répétitions par position | 3 |
| Identifiants Broad distincts, mêmes ensembles dans les deux tables | 4 147 |
| Identifiants Broad présents à plusieurs positions | 8 |

Une position est une unité technique. Un identifiant Broad désigne une
combinaison composé–lot. Aucun des deux ne suffit à dénombrer les molécules
uniques. Conserver les répétitions séparées avant une règle de regroupement
préenregistrée.

## Portée du code

Les [tests](../tests/test_controles_hts.py) vérifient le centrage sur une
ligne fictive. Pour chaque plaque, soustraire la médiane des log2 des
véhicules au log2 de chaque mesure expérimentale. Le contrôle positif
reste disponible pour la qualité, sans entrer dans cette médiane.
Une ligne incomplète ou non positive entraîne une abstention stricte.
Un plan structurellement incohérent est refusé.

Ce module vérifie une étape isolée. Il ne reproduit pas les filtres de
qualité du Broad, la correction ComBat ni l’agrégation des répétitions.
Le pilote antérieur reste un exemple synthétique distinct. Avant un calcul
réel, figer les règles de qualité, le traitement des positions multiples,
la séparation des origines et la gestion des effets de lot. Aucun résultat
de réponse examiné et aucun passage sur le test.
