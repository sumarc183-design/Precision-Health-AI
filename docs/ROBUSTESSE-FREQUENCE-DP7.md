# DP7 — fréquence contre médiane sur le panel complet

**Les données ne démontrent pas un avantage robuste de la fréquence.** Sans restriction sur les absences d’évaluation, l’écart
de précision à dix, fréquence moins médiane, est compris entre
**-5,493 et 29,384 points** sur 284 origines.
Le premier plafond où la borne basse cesse d’être positive est **8**.

Les [précisions sur sorties observées](APPRENTISSAGE-TOP10-DP7.md) sont
reproduites à 40,502 % et 27,394 %. Sur le panel complet, 86,514 % des positions
retenues par la fréquence et 91,972 % de celles de la médiane sont observables.
Les deux listes sont fixées avant consultation du masque. Même au plafond
zéro, une prédiction sans observation garde sa place dans la liste.

Chaque plafond limite le nombre de réponses manquantes parmi les dix
vraies premières de chaque origine. Les deux règles partagent la même
vérité hypothétique. Les bornes sont en points de pourcentage.

| Plafond par origine | Borne basse | Borne haute |
|---:|---:|---:|
| 0 | 9,930 | 9,930 |
| 1 | 5,880 | 13,521 |
| 2 | 4,507 | 16,901 |
| 3 | 3,521 | 20,211 |
| 4 | 2,764 | 23,151 |
| 5 | 1,972 | 25,018 |
| 6 | 1,162 | 26,585 |
| 7 | 0,317 | 27,377 |
| 8 | -0,951 | 28,521 |
| 9 | -3,046 | 29,102 |
| 10 | -5,493 | 29,384 |

Les extrêmes ne donnent aucune probabilité. Les absences d’apprentissage
restent inchangées. Ce contrôle interne ne démontre ni personnalisation,
ni supériorité face à Open Targets, ni utilité thérapeutique.

[Plan](plans/ROBUSTESSE-FREQUENCE-DP7.md) et [code](../src/robustesse_frequence_dp7.py) publiés dans `94d72a6e58fdad5328292fc4ed800df98d84c7ba` avant calcul. Aucune réponse réservée consultée.
