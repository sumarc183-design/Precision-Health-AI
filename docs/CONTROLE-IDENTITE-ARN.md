# Moteur 3 — le profil propre apporte-t-il une information supplémentaire ?

Le 31 décembre 2026, sur quatre origines fictives et deux candidats,
deux scénarios donnent le même gain face à la référence sans profil.
Le contrôle par groupe et orientation ARN permet de les distinguer.

| Scénario fictif, précision au premier rang | Profil propre moins référence | Profil propre moins autres profils du groupe technique |
|---|---:|---:|
| Préférences opposées au sein de chaque groupe | +50 points | +100 points |
| Préférence entièrement expliquée par le groupe | +50 points | 0 point |
| Profils inversés dans le premier scénario | −50 points | −100 points |

Les réponses et les prédictions des deux premières lignes sont les mêmes.
Seule l’attribution des catégories techniques change. Dans le deuxième
scénario, chaque autre membre de la catégorie fournit le même classement.
Le contrôle mesure une information supplémentaire éventuelle au sein
du groupe. Il ne prouve aucune causalité biologique.

## Calcul

Le [module](../src/controle_identite_arn.py) reçoit des classements déjà
calculés, leurs réponses et une fiche technique par origine. Il ne lit
aucun fichier. La mesure principale reste la différence de précision à
dix sur toutes les origines face à la référence chimique sans profil.
Les tests utilisent une place pour que le contre-exemple soit vérifiable
à la main. Le partage des égalités et les réponses manquantes suivent les
[bornes du transfert](BORNES-TRANSFERT.md).

Le contrôle secondaire conserve le groupe de mesure et la valeur de
`Stranded`. Pour chaque origine ayant un pair, on évalue sur sa propre
réponse les classements de tous les autres membres du groupe. On moyenne
leurs poids de sélection après classement. Chaque origine reçoit le même
poids, quel que soit le nombre de pairs. C’est la moyenne de tous les
décalages circulaires non nuls dans chaque groupe. Aucun tirage favorable
ne peut être choisi. Les bornes utilisent une même réponse possible
pour le profil propre et les profils échangés.

Le rapport présente aussi la comparaison à la référence chimique sur
exactement ce sous-ensemble. Les origines isolées restent comptées dans
le calcul principal. Sans pair ou sans mesure parmi les origines
échangeables, le contrôle indique « données insuffisantes ».

## Conditions d’emploi

Cette réutilisation des classements suppose les mêmes candidats pour
tous et une prédiction qui dépend du profil évalué sans ajustement
collectif sur le lot réservé. Les familles doivent être distinctes et
les entrées alignées avant calcul. Le contrôle refuse une orientation
inconnue, une famille répétée ou un inventaire technique discordant.
Il ne traite pas les autres effets de lot éventuels.

Les [effectifs REP1M](PROFILS-REP1M.md) sont des plafonds sur métadonnées.
Aucun classement réel, échange de profils réservés, ajustement ou passage
sur les réponses. Fixer le protocole et les règles de couverture avant
évaluation. Aucun gain face à Open Targets ne découle de ce contrôle.

Reproduire les [six tests fictifs](../tests/test_controle_identite_arn.py)
avec `python -B -m unittest tests.test_controle_identite_arn`.
