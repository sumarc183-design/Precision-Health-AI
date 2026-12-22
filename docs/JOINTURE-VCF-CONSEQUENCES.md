# Du VCF synthétique aux conséquences annotées

La fonction `describe_synthetic_vcf` relie en mémoire une ligne du format
synthétique du projet au [lecteur de conséquences](CONSEQUENCES-VARIANTS.md).
Le transcrit attendu est fourni séparément. La fonction ne lance aucune requête.

| Exemple fictif à la position 20 | Allèles attendus dans le rapport | Début | Fin |
| --- | --- | ---: | ---: |
| A → T | A/T | 20 | 20 |
| A → ACGT | -/CGT | 21 | 20 |
| ACGT → A | CGT/- | 21 | 23 |
| AA → A | A/- | 21 | 21 |

Pour les insertions et délétions simples, le lecteur retire la base commune
à gauche. Une insertion consomme zéro base de référence, donc sa fin précède
son début. Les tests décalent aussi chaque annotation d’une position et
vérifient que le résultat devient « données insuffisantes ».

Le périmètre se limite au gabarit mono-échantillon synthétique GRCh38,
avec une ligne, un seul allèle alternatif, PASS et GT 0/1. Les autres
génotypes et les réécritures complexes entraînent une abstention. Aucun
génome de référence ne sert à réaligner les répétitions. Une autre
représentation équivalente peut donc rester sans correspondance.

Ce contrôle porte sur l’identité des annotations fictives. La vérification
sur des réponses publiques versionnées et l’intégration au classement
restent à faire.
