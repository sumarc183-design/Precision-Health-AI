# Décision du 18 décembre 2026

**Brouillon, état au 11 décembre 2026.**

**Verdict** ____________________________________

Precision Health AI est une collaboration autour d’une plateforme de médecine
de précision. Le sprint évalue la faisabilité du rapprochement des données
génomiques et biologiques avec des preuves versionnées.

L’[architecture cible](../../README.md#architecture-visée) conserve les
quatre moteurs **Comprendre**, **Sélectionner**, **Simuler** et **Optimiser**.
Le sprint a vérifié l’interopérabilité des outils sur cas synthétiques,
la traçabilité des preuves, les contrastes PharmCAT et le chargement CPU de
CellGemma. Le verdict fixe les priorités du prototype jusqu’au 31 janvier.

| Question | Résultat et limite |
| --- | --- |
| Q1 — Compatibilité | Le VCF synthétique HbS alimente VEP, puis l’identifiant HBB alimente Open Targets sans ressaisie. Ce parcours atteint le seuil du sprint. |
| Q2 — Données minimales | Les retraits champ par champ documentent les entrées requises pour HbS et pour le contexte HBB/PAH. La couverture se limite aux formats et cas vérifiés. |
| Q3 — Intégration | CYP3A5 conserve son appel avec un million de lignes hors panneau. CYP2C19 reste sans appel dans les cas partiel, intermédiaire et en phase opposée. Une observation biologique fictive a été rattachée à l’échantillon HbS. |
| Q4 — Prédiction expérimentale | Résultat à renseigner. Le jeu GSE345058 est admissible sous réserve : son absence des corpus d’entraînement consultables est vérifiée. Le passage unique est engagé le 11 décembre. Le score portera sur la chaîne complète, modèle et décodeur : sur le développement, même une liste parfaite de 1 000 gènes passe sous la référence. Un score négatif ne prouvera donc pas, à lui seul, que CellGemma prédit mal. |
| Q5 — Références | AlphaMissense et ClinVar divergent pour HbS et concordent en catégorie pour PAH. La référence « gène seul » produit la même requête Open Targets. Le gain de classement reste à mesurer. |
| Q6 — Ressources | PharmCAT traite un million de lignes supplémentaires en 39,52 s et atteint un pic de 1 392,9 Mio. CellGemma se charge sur CPU en 23,39 s avec un pic de 14,81 Gio. Une inférence tourne sur ce poste sans GPU ni dépense. Pour 2 400 jetons d’entrée : premier jeton en 180 à 224 s, décodage de 0,29 s par jeton, pic de 18,0 Gio. Une requête Q4 réelle compte 4 200 à 4 900 jetons d’entrée et prend environ 40 min sur le CPU, contre 1 à 5 min sur deux GPU T4 gratuits. |
| Q7 — Prototype | HbS passe de bout en bout avec sources, versions et statut de revue. PAH utilise une réponse VEP par rsID. Les deux génotypes manquants produisent le JSON « données insuffisantes » et le code 0. **Les moteurs 1 et 2 passent**, statut fixé le 11 décembre avant le score de Q4. Réserve : deux variants connus, choisis d’avance ; la traçabilité est montrée, pas la découverte de pistes nouvelles. |

Tahoe-100M et LINCS L1000 sont exclus du test puisqu’ils ont servi au réglage fin
de CellGemma. Exomiser est écarté de l’intégration à ce stade en raison des
conditions de sa licence AGPL-3.0. GenoSiS est écarté faute de licence déclarée.

La [règle du sprint](SPRINT-10J.md#q4--quelle-est-la-capacité-réelle-de-prédiction)
prévoit un go si les moteurs 1 et 2 passent et que la borne basse de l’intervalle
de confiance à 95 % de l’écart à la référence est positive sur un jeu admissible.
Elle prévoit un pivot si les deux moteurs passent et que Q4 est non mesurable
ou sous le seuil, et un stop si les deux moteurs échouent aux critères.

En cas de pivot, la priorité jusqu’au 31 janvier 2027 va aux moteurs 1 et 2,
à l’alignement du parcours PAH sur les coordonnées du VCF et aux règles
d’abstention. Les quatre moteurs restent dans la feuille de route.
Les essais synthétiques existants tournent localement. La charge de travail
pour élargir la couverture reste à chiffrer.

Si la performance de CellGemma reste non mesurable ou se situe sous le seuil
sur un jeu admissible, le moteur 3 pourra être étudié avec d’autres modèles,
architectures ou sources de données après la décision. Leur évaluation
exigera une référence simple, un jeu indépendant et un protocole fixé avant
le test.

## Ce que la suite coûterait

| Poste | Ce qui est établi au 11 décembre |
| --- | --- |
| Argent | Aucune dépense engagée. Les moteurs 1 et 2 tournent sur le PC. |
| Calcul du moteur 3 | Environ 40 min par requête sur le PC, 5 min sur Kaggle, gratuit. |
| Temps de travail | À renseigner, en jours, une fois le verdict choisi. |

## Ce que nous ne savons toujours pas

- Si les moteurs 1 et 2 trouvent ou classent des pistes nouvelles : seuls deux
  variants connus ont été essayés.
- Si la chaîne tient sur un génome complet et plusieurs analyses biologiques.
- Si un mauvais score de Q4 viendrait du modèle ou du décodeur.
- Si CellGemma a pu voir une copie interne de GSE345058 pendant son entraînement.
- Ce que donneraient les modèles PK/PD/PBPK du moteur 4, non essayés.
- L’utilité pour un patient, que ce sprint ne mesure pas.

[Point de sprint](POINT-SPRINT.md) · [Audit CellGemma](../CONTAMINATION.md) ·
[Revue des technologies](../REVUE-TECHNOLOGIES.md)
