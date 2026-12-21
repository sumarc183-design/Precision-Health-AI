# Moteur 3 — comparaison sur quatre réseaux fictifs

La [démonstration](../src/comparaison_aval.py) compare le graphe initial,
le graphe sans la réaction observée, le plafond local et le solveur complet.
Les [deux nouvelles références](plans/REFERENCES-AVAL.md) utilisent les
mêmes entrées que le solveur. Aucun fichier de données n’est nécessaire.

Depuis la racine du dépôt avec les dépendances de `requirements-flux.txt` :

```text
python -B -m src.comparaison_aval
```

La voie principale transforme A en B. La réaction observée relie B et C
dans les deux sens. Une entrée indépendante apporte C. Le graphe initial
peut donc retrouver B en passant par la réaction observée elle-même.
La colonne « accès révisé » exclut cette réaction dans les deux sens.

| Voie de secours | Accès initial à B après coupure | Accès révisé après coupure | Plafond local après coupure | Capacité du réseau intact → après coupure |
|---|---|---|---:|---:|
| Absente | Oui | Non | 0 | 8 → 0 |
| Limitée à 2 | Oui | Oui | 2 | 10 → 2 |
| Limitée à 10 | Oui | Oui | 10 | 10 → 10 |
| Limitée à 2, sous-produit sans sortie | Oui | Oui | 2 | 8 → 0 |

Dans le dernier cas, le bilan du sous-produit interdit la voie de secours.
Ce bilan ne figure pas parmi les bilans locaux de B et C. Le plafond de 2
reste valide même si aucune unité ne peut effectivement passer.

Le rapport JSON conserve les sept niveaux d’activité. La comparaison refuse
des niveaux désalignés ou une capacité dépassant le plafond au-delà de la
tolérance de 10⁻⁷. Un échec du solveur reste visible. Ces exemples ont été
construits pour les [tests](../tests/test_comparaison_aval.py). Ils ne sont
pas une évaluation indépendante de la valeur prédictive du moteur 3.
