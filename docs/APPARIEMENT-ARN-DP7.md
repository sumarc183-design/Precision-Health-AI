# DP7 — le bon profil ARN améliore-t-il l’ordre prédit ?

**Oui, en développement.** L’accord moyen entre ordre prédit et ordre observé
passe de 65,120 % avec les profils échangés à 66,004 % avec le bon profil.
La différence appariée atteint **+0,884 point de pourcentage**. Elle est
positive dans les douze groupes. Le [critère prévu](plans/APPARIEMENT-ARN-DP7.md)
est satisfait. Conserver cette piste pour une validation indépendante.

## Ce que mesure le contrôle

Pour chaque origine, le modèle a été entraîné sans son groupe. On compare
l’ordre observé de ses réponses à deux prédictions, la sienne et, à tour
de rôle, celle de chacune des autres origines de son groupe. Les observations
à noter restent celles de l’origine initiale. On moyenne les accords des
autres profils avant de calculer la différence. Les 284 origines ont ainsi
le même poids, quelle que soit la taille de leur groupe.

| Prédiction utilisée | Accord moyen |
|---|---:|
| Régression avec le bon profil ARN | 66,004 % |
| Médiane d’apprentissage par sortie | 65,520 % |
| Moyenne d’apprentissage par sortie | 65,419 % |
| Régression avec profils permutés à l’apprentissage | 65,334 % |
| Même régression avec un autre profil du groupe évalué | 65,120 % |

Le gain sur la médiane reste de **+0,484 point**. Le profil échangé fait
moins bien que la médiane. Le contraste de +0,884 point isole l’effet de
l’appariement dans le modèle existant. Il ne représente ni une amélioration
du modèle depuis le 24 décembre ni un gain à ajouter aux +0,484 point.

## Résultats négatifs et limites

- Face à la moyenne des échanges, 257 origines progressent, 27 régressent,
  aucune n’est à égalité. Les 27 régressions sont conservées dans le bilan.
- Retirer tour à tour un groupe du bilan, sans réentraîner, laisse un écart
  de +0,856 à +0,902 point. Cette plage ne constitue pas un intervalle de confiance.
- Les 6 446 échanges et les 1 993 810 082 paires réutilisent les mêmes
  1 054 093 observations. Les groupes partagent des données d’apprentissage.
  Les observations manquantes et les différences entre lignées peuvent
  influencer le résultat.
- L’accord porte sur l’ensemble de l’ordre. Le premier rang peut rester
  erroné. Ce contrôle n’évalue ni un mécanisme causal, ni une piste
  thérapeutique, ni le classement face à Open Targets. Il ne valide pas
  le [contraste de capacités](CONTRASTE-CAPACITES.md) étudié sur réseaux fictifs.

## Traçabilité

Plan et [code](../src/appariement_arn_dp7.py) publiés avant exécution dans
`fe7bd39354d0f77e6e790c101c1110f71b2b704d`. Passage du 29 décembre 2026 avec
`python -B -m src.appariement_arn_dp7`, deux fils OpenBLAS et OMP.
Les quatre erreurs moyennes du [contrôle d’ordre](ORDRE-REPONSES-DP7.md)
sont reproduites à 1e-8 près sur les 4 139 sorties.
Rapport agrégé hors Git, `data/controle-depmap/appariement-arn-dp7.json`,
SHA-256 `7b8989febb51966dbc066053f6db1069e8255f20ec227113505470d0a16a3d0e`.
Aucune réponse réservée consultée. Le [verdict DP8](RESULTAT-DP8.md) reste inchangé.
