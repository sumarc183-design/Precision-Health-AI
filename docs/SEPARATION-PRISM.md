# PRISM HTS — séparation des lots et prétraitement fictif

**23 décembre 2026. Décision de développement.** La comparaison indépendante
reste suspendue. Aucune matrice numérique ouverte pour cette étape, aucun
cas réservé, aucune mesure de performance réelle.

## Pourquoi les deux lots se rejoignent

Le [contrôle des origines](ORIGINES-PRISM.md) a trouvé une seule composante
en conservant les lots de détection. Le [nouvel audit](../src/separation_prism.py)
utilise les mêmes métadonnées et les mêmes empreintes, y compris les
[références PRISM](RECOUVREMENT-PRISM.md). Lancer depuis la racine
`python -B -m src.separation_prism`.

Le calcul relie les 568 modèles HTS par les relations Cellosaurus connues,
même via des intermédiaires sans profil ARN. Chaque groupe de mesure est
rattaché à un seul lot de détection. Une seule origine connue relie DP7
et DP8. Deux des 558 modèles admissibles appartiennent à cette origine.

| Scénario exploratoire | Nombre d’origines connues |
| --- | ---: |
| Avant exclusion | 550 |
| DP7 après retrait de toute origine commune | 284 |
| DP8 après le même retrait | 265 |

Les décomptes correspondent à une origine par composante, sans choisir
de représentant. Ce scénario est postérieur au constat de bloc unique.
Il ne constitue ni une partition validée ni un remplacement du protocole.
Il ne garantit pas l’exhaustivité des parentés. Avec seulement deux lots,
un écart entre eux peut aussi refléter un effet de lot.

## Deux contrôles à distinguer

- Les 39 plaques disposent de colonnes témoins selon les métadonnées
  des répétitions. La [vérification des axes](AXES-MATRICES-PRISM.md)
  confirme la correspondance des colonnes.
- La notice primaire prévoit aussi des codes de contrôle technique dans
  les lignes. Dix noms commencent par `CONTROL` dans le catalogue.
  Aucun de ces noms ne figure sous HTS dans la table de groupes.
  Ce constat ne démontre ni leur absence physique ni leur utilisabilité.
  La correspondance avec les mesures HTS doit être établie avant d’attribuer
  les contrôles à un lot. Ne pas réutiliser les dix lignes dans les deux lots
  par défaut.

## Prétraitement testé sur données fictives

Le [module](../src/pretraitement_prism.py) reçoit des dictionnaires en mémoire.
Le groupe de contrôles, le groupe de mesure, le lot et l’origine doivent être
disjoints entre apprentissage et réserve. Le code vérifie les identifiants
fournis. La résolution des synonymes reste à faire en amont.

Dans le scénario fictif, pour une origine et une plaque, chaque colonne
est exprimée en log2 du rapport à la médiane de ses contrôles techniques.
On soustrait la médiane des colonnes témoins de cette même origine.
On agrège les répétitions par médiane dans l’ordre trié des sorties.
Les colonnes et les codes attendus sont fixés en entrée. Les références
absentes, les valeurs non positives ou non finies et toute réponse réservée
dans les entrées d’apprentissage entraînent « données insuffisantes ».

Le module passe ces sorties au [pilote](plans/PILOTE-REPONSE-LIGNEES.md)
qui compare la régression à la moyenne et au voisin. Il ne reproduit pas
le filtrage global ou la correction ComBat de PRISM. Les [tests](../tests/test_pretraitement_prism.py)
vérifient le calcul, les refus et les parentés indirectes.

Avant un passage réel, établir la provenance des contrôles HTS, vérifier le
caractère basal des profils, définir le contrôle qualité local par plaque
et le traitement des répétitions entre plaques. Si ces points sont résolus,
préenregistrer la règle d’exclusion, les affectations et les critères avant
de réserver des origines. Sinon conserver PRISM en développement.
