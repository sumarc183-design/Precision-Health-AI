# Transfert ARN vers REP1M — profils disponibles et effet de lot possible

**Le 31 décembre 2026, 166 des 319 familles à profil unique du lot B
portent la mention `Stranded=True` (52,0 %), contre 4 des 284 profils
historiques DP7 (1,4 %).** Ce déséquilibre de 50,6 points est un risque
pour l’interprétation du transfert. Il ne démontre ni un effet sur les
valeurs ARN ni une erreur de prédiction.

## Comparabilité des entrées

| Comptage par famille après les exclusions de parenté et d’identité | PR500A | PR500B |
|---|---:|---:|
| Aucune correspondance ARN admissible | 5 | 12 |
| Au moins une correspondance | 256 | 324 |
| Parmi celles-ci, lien direct ou indirect avec DP7 | 253 | 0 |
| Plusieurs membres avec un profil admissible | 6 | 5 |
| Un seul membre avec un profil admissible | 250 | 319 |
| Profil unique et famille sans lien connu avec DP7 | 2 | 319 |

Le [contrôle](../src/profils_rep1m.py) retrouve les plafonds du
[précontrôle REP1M](FAISABILITE-PRISM-24Q2.md). Les 32 familles communes
sont exclues avant comptage. DP8 reste exclu des deux côtés et DP7 de B.
Le lot A recoupe massivement le développement historique. Ne pas traiter
une comparaison sur A comme une réplication indépendante de DP7.

| Métadonnées sur les profils uniques de REP1M et la liste historique DP7 | DP7 | PR500A | PR500B |
|---|---:|---:|---:|
| Stranded=True | 4 | 4 | 166 |
| Stranded=False | 280 | 246 | 153 |
| Stranded non renseigné ou non reconnu | 0 | 0 | 0 |

Les familles à plusieurs profils restent dans le bilan de disponibilité.
Aucun représentant n’est choisi. Parmi les profils uniques, le champ
`Product` est vide pour les 250 de A et les 319 de B. Les 15 groupes
représentés dans A comptent de 1 à 24 profils et les 17 dans B de 6 à 25.
Les groupes de mesure et les identifiants de répétition sont disjoints,
mais **quatre plaques de composés sont communes**. La séparation du
prétraitement reste à établir.

## Conséquence pour la prochaine comparaison

Avant ouverture, prévoir une mesure principale commune à toutes les
origines admissibles et des résultats descriptifs séparés par valeur de
`Stranded`. Présenter aussi la couverture et les abstentions par groupe.
Conserver la référence sans profil d’origine sur les mêmes composés.
**314 profils sur 319 dans B (98,4 %) et 247 sur 250 dans A** ont au
moins un autre profil de famille distincte avec la même valeur connue
de `Stranded` dans le même groupe de mesure. Ce sont des profils,
pas des paires disjointes. Un échange circulaire au sein de chaque
groupe et catégorie pourrait servir de contrôle négatif pour l’identité.
Les cinq profils isolés de B et les trois de A doivent rester visibles
dans le bilan principal. Pour le contrôle secondaire, comparer les deux
méthodes sur les mêmes profils échangeables. Refaire le décompte après
tout filtre de qualité fixé à l’avance. Aucun échange effectué.
Avec quatre profils orientés dans DP7, ne pas annoncer un modèle distinct
validé pour cette catégorie. Ne pas retirer les 166 profils de B pour
rapprocher les distributions après inspection.

Aucun ajustement, tirage ou calcul sur les valeurs ARN ou les réponses.
Le nombre de profils numériquement exploitables reste inconnu. Cette
analyse des métadonnées ne modifie aucun protocole et ne déverrouille
aucun passage. Les effectifs biologiques et les
[plafonds chimiques](DESCRIPTEURS-TRANSFERT.md) ne garantissent pas le
nombre de couples effectivement mesurés.

## Reproduction

Les versions, licences, dates et empreintes sont consignées pour les
[origines et profils DepMap](ORIGINES-PRISM.md), les
[conditions et listes historiques](plans/LISTES-PRISM.md) et les
[métadonnées PRISM 24Q2](FAISABILITE-PRISM-24Q2.md). Les lecteurs vérifient
les empreintes avant décodage. Seuls les inventaires historiques sont
consultés pour les exclusions. Aucune matrice n’est ouverte.

Lancer `python -B -m src.profils_rep1m` pour les agrégats et
`python -B -m unittest tests.test_profils_rep1m` pour les
[tests sur exemples fictifs](../tests/test_profils_rep1m.py).
