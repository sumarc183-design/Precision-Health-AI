# DP7 — la fréquence seule reste en tête

**Sur les réponses observées, la règle de fréquence atteint 40,50 % de
précision à dix. L’ajout de l’ARN atteint 40,26 %.** La différence appariée
est de −0,246 point de pourcentage avant arrondi des deux scores. Le
[critère de développement](plans/APPRENTISSAGE-TOP10-DP7.md) échoue.
Garder la fréquence seule comme référence pour la prochaine étude.

## Pourquoi la référence change

La médiane d’une sortie résume sa valeur centrale. La nouvelle règle compte
la fréquence à laquelle cette sortie figure parmi les dix valeurs les plus
basses, parmi les seules origines d’apprentissage où elle a été observée.
La régression ARN cherche à corriger cette fréquence pour chaque origine.
Les deux méthodes visent donc la même cible d’appartenance. Chaque groupe
évalué a été entièrement écarté de l’apprentissage correspondant.

| Méthode | Précision moyenne à dix |
|---|---:|
| Fréquence seule | 40,502 % |
| Fréquence corrigée par le profil ARN | 40,256 % |
| Même correction avec un autre profil du groupe | 39,795 % |
| Médiane des réponses d’apprentissage | 27,394 % |
| Régression ARN sur l’amplitude | 27,289 % |

Le changement de référence représente **+13,11 points** par rapport à la
médiane sur ces données. La fréquence seule utilise le même ordre pour
toutes les origines d’un pli avant restriction aux valeurs observées.
Ce gain descriptif ne prouve donc aucune personnalisation. Le bon profil
fait mieux que les profils échangés sans dépasser la fréquence seule.

## Stabilité et limites

Sur 284 origines, la correction ARN améliore 60 classements, en dégrade
67 et donne la même précision sur 157. Quatre groupes sur douze progressent.
En retirant successivement chaque groupe du bilan, l’écart moyen reste
négatif, de −0,421 à −0,038 point. Les plis partagent des données
d’apprentissage. Ces retraits ne donnent pas un intervalle de confiance.

Quand les dix premières positions sont fixées avant consultation du masque
des 4 139 sorties, 88,17 % des positions du modèle ARN et 86,51 % de celles
de la fréquence sont observables. Les bornes de l’écart ARN moins fréquence
sur le panel complet vont de **−4,137 à +3,380 points**. Le signe dépend
donc des absences. Ces bornes ne portent pas sur la comparaison fréquence
contre médiane. La fréquence peut elle-même dépendre des mesures manquantes.

Cette étude interne ne valide ni une efficacité thérapeutique ni une
supériorité face à Open Targets. Aucune réponse réservée consultée.
Le [contrôle mécanistique des axes](PROVENANCE-AXES-MECANISTIQUES.md)
répond à une question distincte.

## Traçabilité

Le 30 décembre 2026, plan et [code](../src/apprentissage_top10_dp7.py)
publiés dans `214fe0f` avant le passage unique avec
`python -B -m src.apprentissage_top10_dp7`. Deux fils OpenBLAS et OMP.
Les quatre erreurs moyennes et les deux [précisions historiques](TOP10-DP7.md)
ont été reproduites aux tolérances prévues sur 1 054 093 observations.
Le rapport enregistre la révision de fin `d319143`, qui ajoute le contrôle
GitHub et modifie le README sans modifier le calcul.
SHA-256 de `data/controle-depmap/apprentissage-top10-dp7.json` hors Git,
`c5e1c3404c416ccf17f9f48bff0b2554090e7b3f84d354f5aaa5f842b837cfcf`.
