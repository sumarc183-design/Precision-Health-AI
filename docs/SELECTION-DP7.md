# DP7 — les sorties manquantes modifient-elles le gain ?

Le 24 décembre 2026, après publication du [plan](plans/SELECTION-DP7.md)
dans `e4848a3`, nous avons appliqué les 284 profils de disponibilité aux
89 origines complètes. Les deux erreurs initiales sont reproduites.
La différence de MAE est celle de la régression moins celle de la médiane.

**Le gain moyen diminue légèrement dans cette simulation.** La différence
passe de −0,004951 à −0,004836 log2. Le déplacement moyen de +0,000114
représente une réduction de 2,31 % du gain initial. Selon le masque,
il varie de −0,000569 à +0,000674. Aucun des 284 masques n'annule le gain
moyen des 89 origines. Ce constat porte sur leur moyenne, sans garantie
pour chaque origine.

## Répartition des absences

- D'une origine à l'autre, la part absente varie de 0 à 92,46 %.
  L'origine la moins couverte n'a que 312 sorties observées sur 4 139.
- D'une sortie à l'autre, elle varie de 1,41 à 34,86 %.
- Sur les 195 origines incomplètes, l'écart observé est de −0,003592
  contre −0,004951 sur les 89 complètes. Les populations diffèrent.
- La distance absolue moyenne entre les deux prédictions est de 0,051916
  sur les couples absents et 0,050175 sur les présents. Le risque d'écart
  est un peu plus élevé là où la réponse est inconnue.

| Groupe donneur | Origines | Absences | Déplacement moyen en log2 |
|---|---:|---:|---:|
| 1 | 24 | 14,37 % | +0,000148 |
| 2 | 23 | 15,33 % | +0,000177 |
| 3 | 25 | 9,17 % | +0,000109 |
| 4 | 25 | 3,36 % | +0,000033 |
| 5 | 24 | 8,98 % | +0,000088 |
| 6 | 24 | 3,84 % | +0,000029 |
| 7 | 24 | 7,35 % | +0,000096 |
| 8 | 23 | 10,29 % | +0,000143 |
| 9 | 23 | 8,64 % | +0,000138 |
| 10 | 23 | 8,58 % | +0,000124 |
| 11 | 22 | 18,83 % | +0,000166 |
| 12 | 24 | 16,29 % | +0,000134 |

## Portée

Les absences se concentrent sur certaines origines et sorties. Le transfert
des masques supprime leur dépendance éventuelle aux réponses de l'origine
d'où ils proviennent. Les paires réutilisent les mêmes observations.
Le biais réel reste inconnu et les [bornes](ROBUSTESSE-GAIN-DP7.md) restent
valables. Proposer une validation sur les couples observables avec publication
des bornes sur le panel complet. DP8 reste fermé.

Exécution locale de `python -B -m src.selection_dp7`, NumPy 2.5.5.
Empreintes SHA-256 du code et du rapport local hors Git.

- `src/selection_dp7.py` — `808e7759b2dbaf24f45d72ed474f4e7b5e2006f0552f9d457d7a7a5c717f6a07`
- `data/controle-depmap/selection-dp7.json` — `0d94489eaa363828a9b55068ad66f9876f7204c3b9d0019c83834dd93e6b744e`
