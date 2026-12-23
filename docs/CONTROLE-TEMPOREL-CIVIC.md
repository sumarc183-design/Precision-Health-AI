# CIViC — un seul groupe candidat après mars 2025

**Décision du 23 décembre 2026.** Écarter cette fenêtre pour démontrer
une supériorité du classement thérapeutique. Le [pilote proposé](FAISABILITE-CIVIC.md)
demande plusieurs thérapies pour le même profil moléculaire et la même
maladie. Aucun groupe indépendant confirmé. La pertinence des classements
reste non mesurable. Ce constat ne porte pas sur le classement variant–maladie.

## Registre et méthode

[API CIViC](https://docs.civicdb.org/en/latest/api.html), [CC0 1.0](https://civicdb.org/releases/licensing),
instantané GraphQL du 23 décembre 2026. Onze pages, requêtes, dates et
empreintes conservées localement dans `data/controle-civic/metadata-2503/`.
Les [SHA-256 par page](../src/faisabilite_civic.py) permettent une relecture
par `python -B -m src.faisabilite_civic`. Chaque page est vérifiée avant décodage.
La base en ligne évolue. Un nouvel export constitue un autre instantané.

Coupure choisie avant le décompte par profil, au 31 mars 2025 inclus, après
[la sortie d’Open Targets 25.03](https://community.opentargets.org/t/25-03-platform-release-now-live-open-targets-genetics-data-update/1708).
Fiches PREDICTIVE acceptées de niveaux A et B. Métadonnées de catalogue
seulement, sans texte libre, donnée individuelle, sens de réponse ni score.
Clés exactes CIViC de profil, maladie et thérapie, sans regroupement de synonymes.
Une année suffit si elle diffère de 2025. En 2025 il faut le mois.

| Contrôle | Nombre |
| --- | ---: |
| Identifiants de fiches distincts | 1 013 |
| Publication au plus tard en mars 2025 | 964 |
| Date insuffisante | 2 |
| Publication après mars 2025 | 47 fiches, 19 sources |
| Une seule thérapie renseignée parmi les 47 | 35 fiches, 15 sources |
| Couples profil–maladie parmi les 35 | 33 |
| Couples avec au moins deux thérapies distinctes | 1 |
| Fiches de ce groupe | 3, une seule source, aucun identifiant NCT renseigné |

Sur les 35 fiches, 6 ne donnent aucun identifiant NCT et 9 partagent
au moins un NCT avec une source antérieure ou égale à la coupure.
Il s’agit de recouvrements internes à CIViC. Ces chiffres ne mesurent
pas le recouvrement avec les entrées d’Open Targets.

Le groupe restant est un plafond sur les fiches datées selon ces règles.
Une thérapie renseignée ne prouve ni monothérapie effective ni cible unique.
La publication peut suivre une première divulgation. Un NCT absent ne
prouve pas une cohorte distincte. Aucune vérification des résultats,
des cibles ou de la présence des composés dans Open Targets n’a été faite.
Même dans le meilleur cas, une source unique ne démontre pas la généralisation.

Ne pas déplacer la coupure pour obtenir un résultat. Pour une autre étude,
chercher un panel expérimental externe mesurant plusieurs composés sur les
mêmes modèles et évaluer séparément cette réponse expérimentale. Le test
scellé et le protocole de classement généraliste restent inchangés.
