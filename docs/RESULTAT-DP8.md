# DP8 — comparaison non mesurable le 24 décembre 2026

**Décision.** Le passage unique s’est arrêté avant le calcul des erreurs.
Deux origines sur les 265 réservées n’ont aucune cible exploitable.
Le [plan de validation](plans/VALIDATION-DP8.md) exigeait au moins une cible
par origine et interdisait tout retrait après ouverture. Le statut produit
est « données insuffisantes », avec le motif « origine sans cible ».

## Couverture après contrôle

| Indicateur | Valeur |
|---|---:|
| Origines réservées | 265 |
| Origines avec au moins une cible exploitable | 263 (99,25 %) |
| Origines sans aucune cible exploitable | 2 |
| Sorties prévues par origine | 4 139 |
| Couples origine–sortie exploitables | 942 126 sur 1 096 835 (85,89 %) |
| Couples absents après contrôle | 154 709 (14,11 %) |
| Couverture individuelle, minimum à maximum | 0 à 100 % |

Le nombre d’origines représentées et la part de réponses exploitables ont
des dénominateurs différents. Même si presque toutes les origines sont
représentées, la couverture de leur panel varie. Le reçu ne donne pas
la cause des deux absences complètes. On ne peut pas en déduire qu’elles
sont aléatoires ou sans effet sur la comparaison.

| Groupe de mesure, ordre trié | Part des couples exploitables |
|---|---:|
| 1 | 88,346 % |
| 2 | 90,105 % |
| 3 | 92,388 % |
| 4 | 85,553 % |
| 5 | 77,242 % |
| 6 | 88,493 % |
| 7 | 85,593 % |
| 8 | 80,955 % |
| 9 | 79,884 % |
| 10 | 92,015 % |
| 11 | 83,251 % |

## Ce qu’on peut conclure

Aucune MAE par méthode, différence appariée, borne sur le panel complet
ou estimation d’incertitude n’a été calculée. Aucune conclusion sur le sens
du gain n’est possible. Le [gain interne DP7](COMPARAISON-MODELES-DP7.md)
et l’[accord sur l’ordre des réponses](ORDRE-REPONSES-DP7.md) restent
des observations de développement. La supériorité face à Open Targets
relève encore d’une autre évaluation.

Le passage est consommé. Ne pas le répéter sur les 263 origines, compléter
les cibles après coup ou modifier le seuil. Pour une nouvelle évaluation,
rechercher un lot indépendant, établir la couverture admissible avant de
voir les résultats et quantifier le risque de sélection sur le développement.
Définir à l’avance la population visée, les motifs d’abstention, le seuil
de gain utile et les conditions qui empêchent de conclure.

## Traçabilité

- Protocole et lecteur dans `264abca`. Prédictions préparées à la révision
  `dd36eb1`, à partir de DP7 et des profils ARN réservés.
- [Manifeste](plans/EMPREINTES-DP8.json) publié dans
  `46eefa5e048c5a3e40b77f4690f9639581e5e743` avant lecture des réponses.
  Les quatre matrices de 265 × 4 139 valeurs finies ont été revérifiées.
- Passage du 24 décembre 2026 vers 18 h 36, heure de Paris, via
  `src.lecteur_dp8.valider_reserve`. Aucun second passage.
- Sous `data/controle-depmap/validation-dp8/`, hors Git, SHA-256 du
  verrou `passage.lock` conservé, `990bf4bdcd52de3d2ea4b61fe0bd36d47e7dd9a07e620ab40ebe1cf0b40162cd`.
  SHA-256 du reçu agrégé `rapport.json`,
  `894199aa8a56337e5d7636e3a18ae7bf8491481ac8f2c940e737dec967faa747`.
