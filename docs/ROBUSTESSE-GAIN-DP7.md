# Moteur 3 — robustesse du gain sur DP7, 24 décembre 2026

**Décision.** Conserver la régression forte comme piste de développement.
Le gain sur les réponses observées résiste aux suppressions sélectives de
1 % et 5 % dans l'apprentissage. Le signe du gain sur le panel complet
reste indéterminé. DP8 reste fermé.

[Plan](plans/ROBUSTESSE-GAIN-DP7.md) poussé dans `b90147a` avant calcul.
Les deux erreurs de la [comparaison initiale](COMPARAISON-MODELES-DP7.md)
sont reproduites à la tolérance prévue.

## Réponses absentes de l'évaluation

Sur 1 175 476 couples, 121 383 sont inobservables (10,33 %). Pour les
prédictions fixes des 12 plis, la différence de MAE entre régression et
médiane sur le panel complet est comprise entre **−0,009066 et +0,001656
log2**. Une valeur négative favorise la régression. Ces bornes déterministes
ne donnent aucune probabilité aux valeurs possibles.

Les couples observés contribuent pour −0,003705 log2 à la moyenne du
panel complet. Si l'erreur absolue de la régression dépassait celle de la
médiane de 0,035876 log2 en moyenne sur les seuls couples absents, le gain
global serait annulé. Les réponses manquent pour déterminer cet écart.
Le calcul suppose une réponse définissable pour chaque couple.

## Pertes supplémentaires dans l'apprentissage

Suppression des répétitions valides les plus basses dans chaque pli.
Évaluation inchangée sur 1 054 093 couples, à poids égal par origine.
Ce calcul donne à chaque origine le même poids malgré les écarts de
couverture. La contribution au panel complet ci-dessus utilise le même
dénominateur de 4 139 sorties pour chaque origine.

| Retrait | MAE régression | MAE médiane | Écart en log2 | Groupes améliorés |
|---|---:|---:|---:|---:|
| 0 % | 0,446649 | 0,450667 | −0,004017 | 12/12 |
| 1 % | 0,449231 | 0,452831 | −0,003600 | 12/12 |
| 5 % | 0,482454 | 0,484886 | −0,002432 | 12/12 |
| 10 % | non mesurable | non mesurable | — | — |

À 5 %, l'erreur des deux modèles augmente et leur écart se réduit. À 10 %,
au moins une prédiction requise manque. Aucun sous-ensemble de réussite
n'a été retenu. Cette suppression ciblée de répétitions est distincte des
10,33 % de couples naturellement inobservables.

Avant une validation indépendante, préciser si la question porte sur les
couples mesurables ou sur le panel complet. Pour le panel complet, il
faudrait documenter les causes des absences ou obtenir des mesures
complémentaires pour réduire l'incertitude. Aucune conclusion de
supériorité face à Open Targets ne découle de ce contrôle.

## Traçabilité

Une exécution de `python -B -m src.robustesse_gain_dp7`, NumPy 2.5.5.
Empreintes SHA-256 du code local et du rapport ignoré par Git.

- `src/robustesse_gain_dp7.py` — `6e0b6b9b83dc40fc1d94858301a717aac3520f36515e78558284455236a0cacc`
- `src/validation_interne_dp7.py` — `6b023c1b31d53ba2d5e6d12fb3e193432e7c5b1952bf57b19c3d842f77d379c7`
- `data/controle-depmap/robustesse-gain-dp7.json` — `0962bda259ea247106ce1274ceb107d80dacfc3672ad9dbe28aca7471c738ea0`
