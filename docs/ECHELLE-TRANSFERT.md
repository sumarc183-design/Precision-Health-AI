# Comparabilité des échelles DP7 et REP1M

**Contrôle synthétique du 31 décembre 2026.** Les deux encodages d’un
même triplet fictif donnent le même centrage et le même score de séparation
des témoins. La comparabilité expérimentale des séries reste à établir.

| Source | Entrée documentée | Opération avant centrage |
|---|---|---|
| [DP7, série 19Q4](AXES-MATRICES-PRISM.md) | Intensité MFI positive | Appliquer log2 une fois |
| [REP1M, série 24Q2](FAISABILITE-PRISM-24Q2.md) | Intensité LMFI déjà en log2 selon les notices | Conserver la valeur, y compris zéro ou une valeur négative |

Le [contrôle](../src/echelle_transfert.py) exige une unité déclarée.
Chaque plaque apporte 32 témoins de chaque type. Le centrage utilise la
médiane des véhicules de la même plaque. La séparation des témoins est
calculée sur les trois plaques du support selon la [règle HTS](plans/QUALITE-HTS.md).
Le module refuse les unités inconnues, les triplets incomplets et les
mesures non finies. Il ne dispose d’aucun lecteur de données.

Les [tests](../tests/test_echelle_transfert.py) vérifient la médiane des
trois écarts fictifs (−7, −9 et −5), la concordance avec le calcul HTS
historique de séparation et l’abstention. Reproduire avec
`python -B -m unittest discover -s tests -p test_echelle_transfert.py`.

Cette équivalence arithmétique ne contrôle ni les effets de support ni les
corrections de lot. Les colonnes corrigées par ComBat ne sont pas admises
par ce calcul. Le [biais de couverture](COUVERTURE-SUPPORTS.md) subsiste.
Aucune ouverture de la matrice REP1M, aucun apprentissage, aucun changement
de seuil ni déblocage de l’évaluation indépendante.
