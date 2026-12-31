# Moteur 3 — des structures aux entrées du classement

Le 31 décembre 2026, **12 vecteurs distincts sont communs aux deux
inventaires bruts**. Pour un de ces vecteurs, les ensembles de clés
InChIKey n’ont aucune clé complète en commun. Une comparaison des clés
complètes seule ne suffit donc pas à garantir des entrées distinctes pour
le modèle. Ce constat ne démontre ni une identité chimique ni une fuite
après les [contrôles de familles](SEPARATION-TRANSFERT.md).

| Métadonnées avant séparation et contrôles de plaque | DP7 | REP1M |
|---|---:|---:|
| Identifiants examinés | 4 139 | 1 278 |
| Structure absente ou partiellement manquante | 6 | 6 |
| Extension CXSMILES exclue par prudence | 0 | 260 |
| Plusieurs clés calculées pour un identifiant | 104 | 0 |
| Identifiants à clé et vecteur uniques dans leur propre fiche | 4 029 | 1 012 |
| Vecteurs distincts parmi ces fiches | 3 871 | 1 012 |
| Vecteurs associés à plusieurs clés dans la série | 10 | 0 |

Les quatre motifs de fiche sont exclusifs, dans cet ordre. Les deux
dernières lignes décrivent des vecteurs dédupliqués. Le contrôle supplémentaire ne réduit aucun des deux plafonds du lot B.

| Lot B après séparation prudente | Avant contrôle des vecteurs | Après |
|---|---:|---:|
| Triplets par identifiant | 953 | 953 |
| Triplets avec 32 témoins de chaque type par plaque | 245 | 245 |

Le filtre conserve les fiches REP1M résolues dont le vecteur est unique
dans REP1M et absent des fiches DP7 résolues, avant même les exclusions
de familles. Il est appliqué au décompte des triplets des métadonnées
46631146. Le graphe entier et tous les témoins sont conservés.
Les douze répétitions brutes ne coûtent donc aucune entrée supplémentaire
à ce stade. Le [biais des supports](COUVERTURE-SUPPORTS.md) subsiste.
Les 245 entrées concernent toujours un seul support. La disponibilité
des profils par origine et la qualité des mesures restent à vérifier.
Les répétitions internes à DP7 devront aussi être traitées avant apprentissage.

## Calcul reproductible

Le [module](../src/descripteurs_transfert.py) reprend les lecteurs avec
vérification d’empreinte des [métadonnées DP7](plans/QUALITE-HTS.md),
du [catalogue 24Q2](FAISABILITE-PRISM-24Q2.md) et des [versions du Hub
2020 et 2024](IDENTITE-TRANSFERT.md). Il utilise les structures HTS pour
DP7 et les lignes du Hub de même identifiant Broad pour REP1M. Chaque
écriture renseignée doit être lisible et donner la même clé et le même
vecteur que les autres écritures de la fiche. Une valeur manquante dans
une liste rend la fiche incomplète.

[RDKit 2026.09.3](STRUCTURES-DP7.md) produit une empreinte Morgan binaire
de rayon 2 sur 2 048 bits avec chiralité. Le calcul conserve les fragments
et refuse les noms libres, les extensions et les atomes génériques. C’est
une première représentation de développement. Deux structures distinctes
peuvent donner le même vecteur. Deux vecteurs différents ne prouvent pas
l’indépendance des familles.

La fonction `classer_structures` construit les deux matrices dans le même
ordre de bits et refuse tout lot contenant une répétition de connectivité
ou de vecteur, y compris au sein d’une seule série. Elle appelle ensuite
le [classement avec contrôle des familles et lots](../src/identite_transfert.py).
Les familles résolues en amont et les lots restent obligatoires.
Une ambiguïté entraîne « données insuffisantes », sans suppression de ligne.

Dans l’environnement RDKit documenté, les commandes sont

```sh
python -B -m src.descripteurs_transfert
python -B -m unittest tests.test_descripteurs_transfert
```

Le classement a été exécuté uniquement sur des [exemples fictifs](../tests/test_descripteurs_transfert.py).
L’audit des catalogues renvoie seulement des compteurs. Aucune matrice de
réponses ouverte, aucun jeu tiré, aucune comparaison de performance.
Le passage indépendant reste suspendu.
