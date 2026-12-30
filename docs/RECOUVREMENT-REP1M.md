# REP1M — quelles cibles sont absentes des annotations DP7 ?

Contrôle exploratoire du 30 décembre 2026. **Neuf gènes restent introuvables dans
les annotations historiques examinées.** Pour établir leur nouveauté, le verdict
reste « données insuffisantes ». Aucune réponse expérimentale n’a été lue.

## Du catalogue aux gènes

| Étape | Effectif |
|---|---:|
| Entrées REP1M | 1 278 |
| Même triplet de répétitions dans les deux collections | 1 260 |
| Après exclusion des identifiants communs et des noms manquants, répétés ou déjà connus | 1 233 |
| Entrées avec une seule cible correspondant exactement à un symbole unique de gène associé à une réaction Human-GEM | 66 |
| Gènes distincts correspondants | 56 |
| Gènes absents des symboles DP7, y compris les listes à plusieurs cibles | 14 (17 entrées) |
| Parmi ces 14, ambiguïtés ou recoupements supplémentaires par alias ou réannotation DP7 | 0 |
| Parmi ces 14, gènes retrouvés ailleurs dans REP.PRIMARY | 5 |
| Gènes restants | 9 (10 entrées) |

Les triplets X1 à X3 doivent partager la même plaque et les mêmes puits
entre PR500A et PR500B. La comparaison des noms ignore la casse et les
espaces aux extrémités. Aucun identifiant Broad complet REP1M n’est commun
avec DP7. Des identifiants différents peuvent toutefois désigner la même
molécule. Le contrôle par alias se limite aux synonymes fournis par Human-GEM.

## Conséquence pour la validation du moteur 3

Sur 4 139 entrées DP7, 1 059 n’indiquent aucune cible et 4 138 ont pu être
rapprochées de REP.PRIMARY par identifiant complet. Sur 1 278 entrées REP1M,
836 n’indiquent aucune cible. Une absence peut donc venir des annotations.
La présence dans le catalogue élargi ne prouve pas une utilisation en apprentissage.

Conserver les neuf gènes comme observation descriptive. Ne pas les sélectionner
comme jeu de validation. Avant une comparaison indépendante, vérifier séparément
les identités chimiques, les origines et la provenance des annotations, puis
figer une méthode capable de classer des composés absents des sorties DP7.
Ce contrôle ne mesure aucun gain face à Open Targets.

## Reproduction

Exécuter `python -B -m src.recouvrement_rep1m` depuis la racine.
Le [module](../src/recouvrement_rep1m.py) vérifie les empreintes des deux
tables [PRISM 24Q2](FAISABILITE-PRISM-24Q2.md) (46630981 et 46631146),
du [panel HTS](plans/QUALITE-HTS.md) et des fichiers Human-GEM
(`genes.tsv` et `Human-GEM.yml`, voir le [registre](SOURCES.md)).
Les [tests](../tests/test_recouvrement_rep1m.py) utilisent des entrées synthétiques.
