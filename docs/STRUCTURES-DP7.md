# Couverture des structures DP7 au 31 décembre 2026

**Sur les 520 entrées DP7 initialement sans clé, 463 ont une clé candidate
unique, 55 en ont plusieurs et 2 restent sans structure ni clé.**
Cette vérification ne lit aucune réponse et ne modifie aucun panel.

## Rapprochement sans conversion chimique

Reprendre les empreintes des [métadonnées HTS](plans/QUALITE-HTS.md)
et des [versions 2020 et 2024 du Hub](IDENTITE-TRANSFERT.md).
Comparer les chaînes SMILES après suppression des espaces aux extrémités,
en respectant la casse. Ne pas utiliser les noms, la cible, la réponse
ou la version 2025. Ajouter chaque clé candidate aux clés historiques
sans écraser les désaccords. Conserver les liens d’identifiants dépréciés.

| Étape | Clé unique DP7 | Conflits DP7 | Sans clé DP7 | Alertes de connectivité REP1M |
|---|---:|---:|---:|---:|
| Identifiants et anciens identifiants | 3 618 | 1 | 520 | 31 |
| Avec correspondances textuelles | 3 623 | 2 | 514 | 31 |

Six entrées sortent de la catégorie sans clé. Le nombre de clés uniques
augmente de cinq et celui des conflits de un. Les 31 alertes concernent
la connectivité seule, sans les alertes supplémentaires sur les noms.
La comparaison textuelle peut manquer des écritures différentes d’une même
structure. Les clés candidates ne constituent pas une validation indépendante.

Reproduire avec `python -B -m src.structures_dp7`. Voir le
[module](../src/structures_dp7.py) et les [tests](../tests/test_structures_dp7.py).
Le module ne produit aucun identifiant individuel et ne lance aucun passage.

## Conversion locale des structures

Outil [RDKit 2026.9.3](https://pypi.org/project/rdkit/2026.9.3/), BSD-3-Clause,
installé le 31 décembre 2026 sous Windows dans le dossier ignoré
`data/controle-prism/rdkit/site`. Archive `rdkit-2026.9.3-cp312-cp312-win_amd64.whl`,
25 526 347 octets, SHA-256 vérifié avec PyPI avant installation
`1d66259bbb8e3cbe2d1be121307de042c06d8c8943c616ab2815bbe672140348`.

Calculer une clé InChIKey standard par structure DP7 unique, sans retrait
de fragments et sans correction manuelle. Conserver toute divergence
avec les références. Les absences et les échecs restent dans le dénominateur.

Le premier essai traitait chaque champ comme une seule structure et
échouait sur 2 153 champs multiples. Pour le contrôle corrigé, séparer
sur virgule suivie d’une espace, dédupliquer les valeurs identiques et
convertir chacune en interdisant les noms additionnels. Quatre champs
contiennent des valeurs manquantes parmi les valeurs disponibles.
Sur 4 137 champs renseignés, tous donnent au moins une clé et 104
en donnent plusieurs. Sur 1 209 rapprochements textuels avec une clé
unique du Hub, la conversion concorde dans 1 202 cas et diverge dans 7.

| Après cumul sur 4 139 entrées DP7 | Effectif |
|---|---:|
| Une clé candidate unique | 3 564 |
| Plusieurs clés avec le même premier bloc | 512 |
| Plusieurs premiers blocs de connectivité | 61 |
| Aucune clé | 2 |

Les **573 conflits** incluent les 55 du sous-ensemble initial et ceux
révélés en confrontant les clés déjà disponibles aux structures DP7.
La conversion améliore la couverture mais réduit le nombre de clés
sans désaccord. Une connectivité commune ne résout pas une différence de clé.

Les alertes de connectivité sur REP1M passent de 31 à **40** en tenant
compte de toutes les clés candidates. Ne pas additionner ces 40 aux 38
alertes antérieures qui incluaient aussi les noms. Les 12 entrées REP1M
sans clé restent sans clé. Le passage indépendant reste suspendu.

Avec l’installation locale indiquée, ajouter le dossier `site` au
`PYTHONPATH` du processus et exécuter `python -B -m src.structures_dp7 --rdkit`.
La commande sans option reproduit seulement le contrôle textuel.
