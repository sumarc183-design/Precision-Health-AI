# DP7 — résultat du contrôle de développement du 23 décembre 2026

**Données insuffisantes.** Aucune des 284 origines ne satisfait la règle de
complétude HTS. Le résultat porte sur la faisabilité de la mesure. Aucun
modèle entraîné, aucun gain estimé, aucune valeur DP8 interprétée.

## Passage prévu

Les [règles de qualité](plans/QUALITE-HTS.md) et les [listes](plans/LISTES-PRISM.md)
étaient commitées à la révision `7b4afff8e7f60d81ba85f047daf528907693cfc4`.
Le [lecteur](../src/controle_dp7.py) était encore local. Son SHA-256 vérifié
avant le passage était `5686a8f824563c75024e79173c1d3122a7f992921c595e9cc313df77415273b8`.
Les sources et leurs empreintes sont dans le [registre des matrices](AXES-MATRICES-PRISM.md).
Exécution de `python -B -m src.controle_dp7 --mesurer-dp7` à 16 h 52, heure de Paris.
Le reçu agrégé reste hors Git dans `data/controle-depmap/qualite-DP7-7b4afff.json`,
SHA-256 `4e7793b3a26edcb3d7bbbc7d973fc984108eb2204a898d51ccd0acc9afbe7185`.

| Critère | Origines |
| --- | ---: |
| Prévues | 284 |
| Profil ARN complet et fini | 284 |
| Ligne HTS complète, finie et strictement positive | 0 |
| Admissibles à la comparaison | 0 |

La séparation des témoins sur les 13 supports n'a donc été évaluée pour
aucune origine. Le verdict ne permet pas de conclure à une mauvaise
séparation des témoins ou à une défaillance du modèle.

## Analyse descriptive des refus après le constat

Le [décompte complémentaire](../src/refus_dp7.py) porte sur les mêmes lignes
DP7 et les seules colonnes HTS. Il distingue les motifs regroupés par le
lecteur initial. Il ne refait ni contrôle de performance ni sélection.
Commande hors ligne, `python -B -m src.refus_dp7`.

| Contrôle | Nombre |
| --- | ---: |
| Champs examinés, 284 × 14 961 | 4 248 924 |
| Valeurs absentes | 21 792 |
| Valeurs non positives | 15 |
| Champs invalides parmi les mesures expérimentales | 17 819 |
| Champs invalides parmi les témoins positifs | 2 423 |
| Champs invalides parmi les témoins véhicule | 1 565 |
| Colonnes avec au moins un défaut | 815 |
| Colonnes invalides sur toutes les origines | 2 |

Les deux colonnes systématiquement invalides sont expérimentales. Elles
suffisent à rendre le critère initial impossible. Les 284 origines ont
des absences et 15 ont aussi une valeur non positive. Le nombre de défauts
par origine va de 6 à 400, avec une médiane de 12,5. La fraction totale
de valeurs invalides est de 0,513 %. Aucun lien causal avec le lot n'est établi.

Sur les 4 139 sorties à position unique, les 1 175 476 couples origine–sortie
se répartissent en 1 157 678 triplets complets, 17 777 avec deux valeurs
valides et 21 avec une seule. Ces 21 derniers concernent 20 origines.
Pour chaque type de témoin, au moins une combinaison origine–plaque
ne conserve aucune valeur valide. Les deux minima peuvent concerner
des plaques différentes.

## Décision

Conserver le verdict du panel complet. Retirer seulement les deux colonnes
ou exiger deux répétitions sur trois ne suffit pas à rétablir les 284 lignes.
Ne remplacer aucune origine. Ne pas modifier le protocole à partir de DP8.

Pour une étude de développement distincte, examiner la couverture des témoins
par plaque et la répartition des absences par support avant de fixer un nouveau
critère. Documenter les exigences minimales, les cas exclus et les biais de
sélection. Figer tout amendement avant le calcul correspondant. Aucune
comparaison favorable ne pourra être attribuée rétroactivement au plan initial.
