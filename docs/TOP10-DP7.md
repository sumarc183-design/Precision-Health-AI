# DP7 — aucun gain démontré aux dix premières positions

Le 29 décembre 2026, sur les réponses observées de 284 origines, la
régression ARN retrouve en moyenne **27,289 %** des dix valeurs les plus
basses, contre **27,394 %** pour la médiane d’apprentissage. L’écart
apparié de **−0,106 point de pourcentage** ne satisfait pas le
[critère fixé avant calcul](plans/TOP10-DP7.md). Ne pas retenir le modèle
actuel pour une liste courte sur la foi de cette expérience.

## Comparaison sur les mêmes observations

Pour chaque origine, ne considérer que les sorties mesurées. Comparer les
dix valeurs prédites les plus basses aux dix valeurs observées les plus
basses, avec partage uniforme des places à égalité. Les 284 origines ont
le même poids. Aucune valeur manquante n’est imputée.

| Méthode | Précision à dix |
|---|---:|
| Médiane d’apprentissage | 27,394 % |
| Régression ARN fortement régularisée | 27,289 % |
| Profils échangés dans le groupe évalué | 26,952 % |
| Profils permutés à l’apprentissage | 26,725 % |
| Moyenne d’apprentissage | 25,792 % |

Face à la médiane, 46 origines progressent, 49 régressent et 189 restent
à égalité. Seuls 5 groupes sur 12 progressent. L’écart moyen varie de
−0,538 à +0,231 point en retirant successivement un groupe du bilan.
Cette plage décrit la sensibilité au groupe retiré, sans établir
d’infériorité statistique du modèle.

## Que changent les données manquantes ?

En classant cette fois les 4 139 sorties avant de regarder leur disponibilité,
91,34 % des dix positions prédites par la régression et 91,97 % de celles de
la médiane ont une observation. Selon la place réelle des réponses inconnues,
l’écart moyen sur le panel complet est borné entre **−1,972 et +3,116 points**.
Le même classement réel hypothétique sert aux deux méthodes. Ces extrêmes
ne donnent pas de probabilité de gain. Le signe reste indéterminé.

## Conséquence pour le projet

Le [gain de 0,484 point sur l’ordre global](ORDRE-REPONSES-DP7.md) et
[l’effet de l’appariement ARN](APPARIEMENT-ARN-DP7.md) restent valides
pour leurs mesures respectives. Ils ne justifient pas de préférer la
régression à la médiane pour les dix premières positions. Garder la médiane
comme référence à battre pour cette tâche. Les valeurs expérimentales basses
ne constituent pas une vérité de pertinence thérapeutique. Cette mesure
interne ne compare pas le système à Open Targets et ne remplace pas une
validation indépendante.

## Traçabilité

Plan, [code](../src/top10_dp7.py) et [tests](../tests/test_top10_dp7.py)
publiés dans `a6c71c5582703afb4ccf23beabf325cc31c1a053` avant le passage
unique avec `python -B -m src.top10_dp7`, deux fils OpenBLAS et OMP.
Les quatre erreurs historiques sont reproduites à 1e-8 près sur les
1 054 093 observations. Aucun accès aux réponses réservées.
Rapport agrégé hors Git, `data/controle-depmap/top10-dp7.json`,
SHA-256 `5b5d2846b2c6e734d6b58a9546448e94db223a85b82ca5a0b1fd2a2ffa150e43`.
