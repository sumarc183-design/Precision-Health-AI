# Couverture de REP1M après contrôle des témoins

Le 31 décembre 2026, sur les seules métadonnées du lot B, **un seul
support sur quatre** satisfait le décompte historique de 32 témoins de
chaque type sur chacune de ses trois plaques. La restriction change aussi
la proportion de composés avec une cible renseignée.

| Support | Triplets | Avec cible | Avec mécanisme renseigné | Triplets conformes au décompte |
|---|---:|---:|---:|---:|
| PREP049 | 319 | 27 | 304 | 0 |
| PREP050 | 320 | 17 | 314 | 0 |
| PREP051 | 317 | 140 | 304 | 317 |
| PREP052 | 304 | 247 | 289 | 0 |

Sur les 1 278 identifiants de B, 18 n’ont pas de triplet admissible.
Avant filtrage chimique, les 943 triplets hors PREP051 mentionnent 367
libellés de cible distincts dont 275 absents des 317 triplets de PREP051.
Le comptage sépare les libellés sur virgule et ignore la casse. Les
synonymes ne sont pas résolus. Une annotation de mécanisme peut être générale.

## Après les exclusions chimiques prudentes

| Champ renseigné | PREP051 | Trois autres supports |
|---|---:|---:|
| Cible | 97 / 245 (39,6 %) | 220 / 708 (31,1 %) |
| Mécanisme | 235 / 245 (95,9 %) | 688 / 708 (97,2 %) |

Le graphe des familles reste entier pendant le comptage. Le filtre sur le
champ renseigné s’applique uniquement au décompte des triplets. Le contrôle
porte sur la disponibilité des annotations. Il ne chiffre pas un biais de
prédiction. L’effet du support et celui du décompte des témoins sont
indissociables ici. Aucune pondération ne recrée les supports sans représentant.

**Conséquence.** Une éventuelle comparaison limitée aux 245 entrées porterait
sur PREP051 seul. Pour conclure sur plusieurs supports, prévoir un autre
panel indépendant avec témoins comparables ou justifier et préenregistrer
une nouvelle règle sur des données de développement. Le seuil historique
reste inchangé. Aucun score calculé, aucune réponse consultée, aucun tirage.

Reproduire avec `python -B -m src.couverture_supports --prudent` dans
l’[environnement RDKit](STRUCTURES-DP7.md). Sans option, le [module](../src/couverture_supports.py)
décrit les triplets avant filtres chimiques. Voir les [tests](../tests/test_couverture_supports.py),
la [séparation](SEPARATION-TRANSFERT.md) et les [métadonnées 24Q2](FAISABILITE-PRISM-24Q2.md).
