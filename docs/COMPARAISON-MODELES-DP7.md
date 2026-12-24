# Moteur 3 — comparaison interne DP7 du 24 décembre 2026

**Décision de développement.** Retenir la régression fortement régularisée
pour une vérification indépendante. Son erreur baisse de 0,004017 log2
face à la médiane (0,89 %) et de 1,61 % face à la moyenne. Le gain est
modeste mais présent dans chacun des 12 groupes écartés. Le témoin permuté
fait moins bien que la médiane. Les trois erreurs du 23 sont reproduites
à la tolérance prévue.

[Plan](plans/COMPARAISON-MODELES-DP7.md) poussé avant calcul dans
`9b21636`. Une passe interne sur 284 origines et 4 139 sorties.
1 054 093 couples observables (89,67 %). L'erreur absolue moyenne (MAE)
est calculée par origine, puis moyennée à poids égal. Les écarts négatifs
favorisent le modèle indiqué. Les retraits décrivent l'écart à la médiane
après exclusion successive d'un groupe du bilan, sans réentraînement.

| Modèle | MAE | Écart médiane | Écart moyenne | Groupes meilleurs que la médiane | Retraits, min à max |
|---|---:|---:|---:|---:|---:|
| Régression forte, principale | 0,446649 | −0,004017 | −0,007300 | 12 | −0,004191 à −0,003793 |
| Médiane | 0,450667 | 0 | −0,003282 | 0 | 0 à 0 |
| Moyenne | 0,453949 | +0,003282 | 0 | 3 | +0,002661 à +0,004074 |
| Régression unitaire | 0,495244 | +0,044577 | +0,041295 | 0 | +0,042317 à +0,045396 |
| Voisin | 0,607723 | +0,157057 | +0,153775 | 0 | +0,155434 à +0,159632 |
| 16 composantes | 0,447522 | −0,003144 | −0,006427 | 12 | −0,003294 à −0,002909 |
| Noyau gaussien | 0,449028 | −0,001639 | −0,004921 | 8 | −0,002141 à −0,001155 |
| Correction par groupe | 0,446679 | −0,003988 | −0,007270 | 12 | −0,004133 à −0,003736 |
| Profils permutés | 0,452025 | +0,001359 | −0,001924 | 1 | +0,001223 à +0,001530 |

## Où se concentrent les erreurs du modèle principal ?

Le groupe 7 a la plus grande erreur absolue. Le groupe 2 présente la plus
forte surestimation moyenne et le groupe 4 la plus forte sous-estimation.
La correction par groupe d'apprentissage ne réduit pas l'erreur globale.
Ces différences peuvent tenir aussi bien à la composition des groupes
qu'à la mesure. Le biais signé est la prédiction moins la mesure.

| Groupe | Origines | Couples | MAE | Biais signé | Écart médiane |
|---|---:|---:|---:|---:|---:|
| 1 | 24 | 85 066 | 0,45525 | +0,05243 | −0,00353 |
| 2 | 23 | 80 601 | 0,47025 | +0,14061 | −0,00446 |
| 3 | 25 | 93 988 | 0,43781 | +0,02649 | −0,00357 |
| 4 | 25 | 99 994 | 0,46743 | −0,08079 | −0,00383 |
| 5 | 24 | 90 419 | 0,41630 | +0,07062 | −0,00562 |
| 6 | 24 | 95 519 | 0,41851 | +0,04368 | −0,00645 |
| 7 | 24 | 92 037 | 0,50451 | +0,02987 | −0,00463 |
| 8 | 23 | 85 398 | 0,43840 | +0,09102 | −0,00204 |
| 9 | 23 | 86 976 | 0,45411 | −0,01929 | −0,00439 |
| 10 | 23 | 87 030 | 0,39928 | +0,05834 | −0,00324 |
| 11 | 22 | 73 914 | 0,44342 | −0,00129 | −0,00333 |
| 12 | 24 | 83 151 | 0,45272 | −0,01485 | −0,00302 |

## Limites et suite

La médiane seule bat déjà la moyenne. Le témoin permuté aussi, ce qui
rend la comparaison à la seule moyenne insuffisante. Une seule permutation
ne quantifie pas l'incertitude. La pénalité et le centrage des réponses
ont changé ensemble depuis le 23. Leur contribution individuelle reste
inconnue. Les plis partagent des données d'apprentissage et le lot DP7.

Les 10,33 % de couples non observables pourraient modifier le résultat.
La sensibilité de l'ancien modèle ne vaut pas pour le nouveau. Vérifier
sur DP7 la stabilité du gain sous pertes sélectives avant de décider
d'un protocole indépendant. DP8 reste fermé. Ce résultat ne démontre
ni un meilleur classement face à Open Targets ni une utilité clinique.

## Traçabilité

Exécution locale de `python -B -m src.comparaison_modeles_dp7` avec NumPy
2.5.5 et deux fils OpenBLAS et OMP. Code local au moment du calcul.
Empreintes SHA-256 des fichiers utilisés et du rapport ignoré par Git.

- `src/comparaison_modeles_dp7.py` — `94b6296b729c0e550ee07ddd528b021b0b739086fae96583954749fdec389c3b`
- `src/validation_interne_dp7.py` — `6b023c1b31d53ba2d5e6d12fb3e193432e7c5b1952bf57b19c3d842f77d379c7`
- `data/controle-depmap/comparaison-modeles-dp7.json` — `e4d155dc8c729f58f657c5d53a26052800e9ee1c6fd6096dd1085526c131a6ee`
