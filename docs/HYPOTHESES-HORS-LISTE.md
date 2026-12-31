# Peut-on proposer une hypothèse absente de la liste de départ ?

**Oui sur un catalogue fictif. Une erreur dans ce catalogue suffit à
changer toutes les propositions sans déclencher d’abstention.** Ce
contrôle du 31 décembre 2026 ne démontre ni découverte biologique ni
supériorité du solveur.

Le [classement précédent](MASQUAGE-CLINVAR.md) réordonne les candidates
fournies. Le [prototype](../src/hypotheses_hors_liste.py) effectue une
recherche séparée parmi quatre fiches fictives, dont deux déjà citées.
Il ne change pas les rangs ni les candidates du protocole Open Targets.
Aucune réponse attendue ne figure dans les arguments de la recherche.

## Règle de développement

Chaque fiche indique, pour trois contrastes, la branche présentant la
plus forte perte. Les [réseaux fictifs](CONTRASTE-CAPACITES.md) donnent
trois situations par contraste, A, B ou égalité. Les 27 combinaisons
réutilisent les mêmes réseaux. Ce ne sont pas 27 observations indépendantes.

La recherche exige des contrastes stables sur les niveaux d’activité et
des profils complets. Une seule fiche doit correspondre exactement. Les
fiches déjà citées participent à cette comparaison. Si la seule fiche
concordante est déjà citée, aucune proposition supplémentaire n’est émise.
Toute autre fiche qui ne diffère que par un contraste bloque la proposition,
car supprimer ce contraste créerait une égalité. Une entrée manquante ou
ambiguë rend « données insuffisantes ».

## Résultats exhaustifs sur les exemples construits

| Méthode | Hors liste | Déjà citée | Sans correspondance unique | Contraste instable |
|---|---:|---:|---:|---:|
| Solveur | 2 | 2 | 4 | 19 |
| Propagation des bornes | 2 | 2 | 4 | 19 |
| Plafond local | 0 | 0 | 0 | 27 |

Les nombres décrivent le fonctionnement du code. Ils ne mesurent pas la
justesse des propositions. La distribution découle des quatre fiches
construites et des combinaisons énumérées.

## Contre-exemple et décision

Échanger les signatures des deux fiches hors liste modifie les deux
propositions du solveur. Aucune des 27 décisions de proposer ou de
s’abstenir ne change. La stabilité au retrait d’un contraste ne détecte
donc pas une erreur d’attribution de profil.

Garder le module isolé du passage unique et de l’interface. Avant une
étude indépendante, vérifier les sources des profils, la correspondance
entre chaque fiche et son mécanisme et l’absence de la piste dans
l’ensemble de référence daté. Une absence des vingt premiers rangs ne
prouve pas une absence de la base. Exiger une confirmation externe et
un protocole dédié avant toute mesure. Aucun cas réservé consulté.

Reproduire avec `python -B -m src.hypotheses_hors_liste` dans
l’environnement de [simulation](../requirements-flux.txt).
Voir les [tests](../tests/test_hypotheses_hors_liste.py).
