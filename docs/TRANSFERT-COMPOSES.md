# Moteur 3 — classer des composés absents de l’apprentissage

Le [contrôle REP1M](RECOUVREMENT-REP1M.md) ne retrouve aucun identifiant
commun avec les sorties DP7. Le [prototype](../src/transfert_composes.py)
accepte des candidats décrits dans le même espace que les composés connus.
Seuls des [exemples synthétiques](../tests/test_transfert_composes.py) ont été utilisés.

## Comparaison proposée

Chaque observation d’apprentissage indique si le composé appartient aux dix
premiers pour cette origine. Une observation manquante est exclue des deux
sommes. Une valeur zéro compte comme une observation.

- La référence estime la fréquence parmi toutes les observations disponibles,
  pondérées par la similarité entre composé connu et candidat.
- Le modèle multiplie ce poids par la similarité entre origine connue et
  origine à évaluer. Chaque similarité vaut le carré du cosinus positif.

Le score est la somme pondérée des indicateurs divisée par la somme des poids
observés. Le classement est décroissant, avec départage alphabétique des ex æquo.
Une somme de poids inférieure ou égale à 1e-12 pour une paire entraîne
« données insuffisantes » pour tout le lot. Ce seuil numérique ne garantit
aucune fiabilité statistique. Les scores ne sont pas calibrés.

## Limites avant évaluation

Le code refuse le partage des clés, y compris les différences de casse.
Il faut résoudre les alias chimiques et les familles d’origines en amont,
vérifier les unités et l’ordre des caractéristiques, et documenter leur
provenance indépendante des réponses. Des dimensions égales ne suffisent pas.

Sur les exemples synthétiques, deux profils opposés dans leur préférence
inversent le classement. Un profil équidistant retrouve la référence.
Ces contrôles vérifient le calcul. Le gain sur des données indépendantes
et la comparaison à Open Targets restent à établir.

Avant toute mesure réelle, figer le découpage sur les deux axes, les
descripteurs, le traitement des absences, la mesure principale et les règles
de couverture dans un plan commité. Ne pas choisir le panel à partir des
neuf gènes absents des annotations. Aucune matrice réservée n’est requise
pour exécuter les tests.

`python -B -m unittest discover -s tests -p test_transfert_composes.py`
