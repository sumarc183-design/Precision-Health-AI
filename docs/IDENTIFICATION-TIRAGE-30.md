# Le tirage historique des trente gènes — un ordre compatible, et un seul

**Le tri des identifiants Ensembl reproduit exactement les deux chiffres de la
[section 13](plans/PROTOCOLE-MOTEUR-1-VERS-3.md) : douze gènes avec perte et un
maximum de 97. Aucun des trois autres ordres n'y parvient.** C'est un indice, pas
une preuve. Le [critère](plans/IDENTIFICATION-TIRAGE-30.md) avait été fixé et
commité avant tout calcul, dans `1abec38`.

## Résultat

Passage du 29 décembre 2026, `python -B -m src.identification_tirage_30`, 4,2 s.

| Ordre des identifiants | Gènes avec au moins un métabolite perdu | Maximum perdu | Compatible |
|---|---:|---:|---|
| Tri Ensembl | **12** | **97** | **oui** |
| Première apparition dans les règles | 12 | 96 | non |
| Ordre de la table des gènes | 12 | 62 | non |
| Tri par symbole | 15 | 61 | non |

Attendu d'après le §13 : 12 et 97. Les quatre tirages réunissent 119 gènes
distincts et aucun gène n'est commun aux quatre, ce que l'audit avait déjà établi.
Aucun des trente gènes de chaque tirage n'est dépourvu de réaction associée.

**Contrôle indépendant du calcul.** Sur le réseau intact, le programme retrouve
**7 495 métabolites atteignables**, exactement le chiffre du §13. La chaîne de
lecture du modèle et de calcul des pertes reproduit donc bien la référence
historique, indépendamment de la question du tirage.

## Ce que cela vaut, et ce que cela ne vaut pas

- Trois ordres sur quatre donnent douze gènes avec perte. **Ce premier chiffre ne
  départage rien** : il correspond à peu près au taux de base, les 40 % cités par
  le §13. Seul le maximum de 97 discrimine.
- La concordance porte donc sur **un seul chiffre discriminant**. Deux listes
  différentes peuvent donner le même maximum. L'ordre « première apparition dans
  les règles » atteint 96, à une unité près, ce qui montre qu'un écart très faible
  sépare des listes entièrement disjointes.
- Elle n'authentifie pas la liste. Le contrôle de sensibilité du tirage, tenu hors Git,
  l'écrivait d'avance : « une concordance avec les deux chiffres du §13 ne
  suffirait pas à authentifier les identités ». D'autres ordres que ces quatre
  restent possibles et n'ont pas été essayés.
- Ce qui renforce l'indice sans le transformer en preuve : `sorted()` est l'ordre
  qu'un programme écrit spontanément, c'est le seul des quatre à satisfaire les
  deux chiffres, et la chaîne de calcul retrouve par ailleurs le nombre de
  métabolites atteignables du §13.

## Ce qui n'a pas été publié, et pourquoi

Conformément au plan, **aucune perte gène par gène n'est affichée, écrite ni
conservée.** Le programme les agrège sans les rendre, et un test vérifie que le
bilan ne contient que les trois champs agrégés.

Publier les pertes individuelles des 119 gènes exposerait les 89 qui ne figuraient
pas dans les trente historiques et les disqualifierait sans raison, puisqu'un cas
n'est admissible que si ses pertes n'ont pas servi à le sélectionner.

Les trente identifiants de l'ordre compatible ne sont pas recopiés ici : ils se
régénèrent à l'identique depuis le code commité, par tri des identifiants Ensembl
de la population de 2 859, graine 42, trente tirés.

## Ce que ce résultat ne décide pas

Il n'ouvre aucun des 120 cas réservés, ne lève pas la suspension des 178 gènes et
ne mesure aucun gain de classement. Se servir de cette liste comme exclusion
demande un amendement séparé, commité avant tout usage, précisant population,
exclusions, graine, bras, règles et seuils, comme l'exige le point 3 du
[précontrôle](plans/PRECONTROLE-STRATE-METABOLIQUE.md).

Restent nécessaires quelle que soit la suite : la provenance des profils
mécanistiques par maladie, et les contrôles négatifs.
