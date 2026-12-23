# DP7 — sensibilité des réponses expérimentales aux absences

**23 décembre 2026. Décision exploratoire.** Retenir deux répétitions sur
trois comme hypothèse à examiner en développement. La tolérance à 10 %
de pertes n'est pas établie. Le [résultat du panel initial](RESULTAT-DP7.md)
reste négatif. Aucune valeur DP8 consultée. Aucun modèle prédictif évalué.

## Origine des refus

Sur les 4 248 924 champs HTS examinés, 21 807 sont invalides. Les deux
supports les plus touchés en concentrent 19 144, soit 87,8 %. Sur treize
supports, les effectifs décroissants sont 9 854, 9 290, 667, 570, 269,
261, 228, 223, 206, 197, 40, 2 et 0. Une répartition uniforme des défauts
ne décrit donc pas le problème rencontré. Leur cause reste inconnue.

| Rôle | Plaques touchées sur 39 | Champs invalides | Maximum sur une plaque |
| --- | ---: | ---: | ---: |
| Véhicule | 3 | 1 565 | 800 |
| Positif | 6 | 2 423 | 800 |
| Mesure | 24 | 17 819 | 8 000 |

Pour chaque rôle témoin, 48 couples origine–plaque sont sans aucune valeur
valide. Tous les autres ont au moins 24 valeurs valides pour ce rôle.
Les deux décomptes de 48 ne doivent pas être additionnés comme s'ils
étaient disjoints.

## Couverture après contrôle local

Le [plan exploratoire](plans/SENSIBILITE-DP7.md) a été écrit et empreinté
après l'inspection des défauts, avant la simulation, sans commit préalable.
Ce travail est limité au développement. Les seuils de 24 témoins, 0,05
unité log2 et 95 % ont été proposés pour cette exploration.

9 896 couples origine–plaque sur 11 076 restent utilisables. Le contrôle
porte aussi sur la séparation des témoins, ce qui explique pourquoi la
couverture finale diffère de la seule fraction de champs numériques valides.

| Répétitions requises | Couples utilisables sur 1 175 476 | Origines avec les 4 139 sorties |
| --- | ---: | ---: |
| 3 | 1 042 008 | 0 |
| 2 | 1 054 093 | 89 |
| 1 | 1 054 102 | 92 |

Le seuil de deux récupère 12 085 couples. Passer de deux à une répétition
n'en récupère que neuf. Ne pas limiter la comparaison aux 89 lignes complètes
et ne pas assimiler les valeurs absentes à une réponse nulle.

## Pertes supplémentaires sur les 1 042 008 triplets complets

Les 284 origines ont une référence. Les masques sont appliqués après le
contrôle local. Les taux effectifs ne portent que sur les triplets complets.
Les chiffres sont des moyennes des essais, sauf le minimum d'origines.
L'écart absolu et l'écart signé (médiane masquée moins médiane initiale)
sont exprimés en unités log2 avec poids égal par origine représentée.

| Perte simulée | Visée | Effective | Minimum requis | Couverture | Écart absolu | Écart signé | Origines min. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Uniforme | 1 % | 1,001 % | 3 | 97,028 % | 0,00000 | +0,00000 | 284 |
| Uniforme | 1 % | 1,001 % | 2 | 99,970 % | 0,00959 | -0,00161 | 284 |
| Uniforme | 1 % | 1,001 % | 1 | 100,000 % | 0,00972 | -0,00163 | 284 |
| Uniforme | 5 % | 4,996 % | 3 | 85,751 % | 0,00000 | +0,00000 | 284 |
| Uniforme | 5 % | 4,996 % | 2 | 99,275 % | 0,04440 | -0,00747 | 284 |
| Uniforme | 5 % | 4,996 % | 1 | 99,987 % | 0,04714 | -0,00781 | 284 |
| Uniforme | 10 % | 9,998 % | 3 | 72,908 % | 0,00000 | +0,00000 | 284 |
| Uniforme | 10 % | 9,998 % | 2 | 97,199 % | 0,08146 | -0,01381 | 284 |
| Uniforme | 10 % | 9,998 % | 1 | 99,899 % | 0,09082 | -0,01489 | 284 |
| Par plaque | 1 % | 0,995 % | 3 | 97,032 % | 0,00000 | +0,00000 | 283 |
| Par plaque | 1 % | 0,995 % | 2 | 99,982 % | 0,00979 | -0,00159 | 284 |
| Par plaque | 1 % | 0,995 % | 1 | 100,000 % | 0,00986 | -0,00158 | 284 |
| Par plaque | 5 % | 5,192 % | 3 | 85,196 % | 0,00000 | +0,00000 | 283 |
| Par plaque | 5 % | 5,192 % | 2 | 99,237 % | 0,04663 | -0,00781 | 283 |
| Par plaque | 5 % | 5,192 % | 1 | 99,991 % | 0,04961 | -0,00824 | 284 |
| Par plaque | 10 % | 10,227 % | 3 | 72,256 % | 0,00000 | +0,00000 | 283 |
| Par plaque | 10 % | 10,227 % | 2 | 97,163 % | 0,08433 | -0,01429 | 283 |
| Par plaque | 10 % | 10,227 % | 1 | 99,899 % | 0,09398 | -0,01522 | 284 |
| Valeurs basses | 1 % | 1,000 % | 3 | 97,754 % | 0,00000 | +0,00000 | 284 |
| Valeurs basses | 1 % | 1,000 % | 2 | 99,380 % | 0,00962 | +0,00962 | 284 |
| Valeurs basses | 1 % | 1,000 % | 1 | 99,866 % | 0,02468 | +0,02468 | 284 |
| Valeurs basses | 5 % | 5,000 % | 3 | 89,911 % | 0,00000 | +0,00000 | 284 |
| Valeurs basses | 5 % | 5,000 % | 2 | 96,501 % | 0,02779 | +0,02779 | 284 |
| Valeurs basses | 5 % | 5,000 % | 1 | 98,588 % | 0,07821 | +0,07821 | 284 |
| Valeurs basses | 10 % | 10,000 % | 3 | 80,372 % | 0,00000 | +0,00000 | 284 |
| Valeurs basses | 10 % | 10,000 % | 2 | 93,176 % | 0,04703 | +0,04703 | 284 |
| Valeurs basses | 10 % | 10,000 % | 1 | 96,451 % | 0,11443 | +0,11443 | 284 |

Avec deux répétitions, à 5 % de pertes par plaque, un essai atteint
0,05049 d'écart absolu et le minimum d'origines représentées tombe à 283.
À 10 %, l'écart moyen dépasse 0,05 dans les scénarios uniforme et par
plaque. Le retrait des valeurs basses donne 93,18 % de couverture et un
écart signé positif de 0,04703. À trois répétitions, l'écart nul découle
de l'exclusion de tout triplet affecté. Il ne prouve aucune robustesse.

Ces simulations ne révèlent pas les valeurs naturellement manquantes.
Le scénario par plaque masque les mesures d'une origine sur une plaque
après centrage. Il ne simule pas la perte simultanée de tous les témoins
ou de toutes les lignées de la plaque. La sélection des triplets complets
peut sous-estimer la sensibilité des cas les plus difficiles.

## Reproduction

Depuis la racine, `python -B -m src.absences_dp7` puis
`python -B -m src.sensibilite_dp7`. Les [sources](AXES-MATRICES-PRISM.md)
restent hors Git. Les [tests synthétiques](../tests/test_sensibilite_dp7.py)
couvrent la sélection, la perte de témoins et la pondération.
Le plan initial a pour SHA-256 local
`20573f0f4d83d64ff86b57faabf96907add0892659f0bd91af39c2edd39fdb4a`.
Le rapport agrégé local `data/controle-depmap/sensibilite-dp7-v1.json`
a pour SHA-256 `e87fd78e5e32c3c4e722f8fab88335913a75a86c13a81dc4008bc26953ea1471`.
