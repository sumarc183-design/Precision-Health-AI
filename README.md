# Precision Health AI

Étude de faisabilité d'une plateforme de médecine de précision : croiser les données
génomiques et cliniques d'un patient pour produire des pistes de recherche documentées,
mesurables et reproductibles.

**Statut : étude de faisabilité.** Rien dans ce dépôt n'est un dispositif médical.

## Usage et limites

- Projet de **recherche** uniquement.
- Aucune prescription, aucune dose, aucun diagnostic n'est produit.
- Quand les données sont insuffisantes, le système répond « données insuffisantes ».
  C'est une sortie attendue, vérifiée par des tests.
- Les calculs et les règles de sécurité sont faits par du code testé, pas par un modèle
  de langage.

## Données

- Données publiques en accès libre, ou synthétiques générées dans ce dépôt.
- **Aucune donnée de patient réel**, nulle part : ni dépôt, ni notebook, ni API.
- Chaque source est enregistrée dans [docs/SOURCES.md](docs/SOURCES.md) avec sa version,
  sa licence, sa date et son empreinte, **avant** d'être utilisée.

## Architecture visée

Quatre moteurs, étudiés dans cet ordre :

| Moteur | Rôle | Statut |
| --- | --- | --- |
| 1 — Comprendre | Variants et mécanismes biologiques candidats | à l'étude |
| 2 — Sélectionner | Cibles et pistes thérapeutiques, classées par niveau de preuve | à l'étude |
| 3 — Simuler | Réponses transcriptionnelles prédites | à l'étude |
| 4 — Optimiser | Facteurs pharmacogénomiques et interactions | à l'étude |

## Méthode

- Plan écrit et commité **avant** tout calcul sur le jeu de test. Un seul passage.
- Découpage par patient, une seule mesure principale par expérience.
- Comparaison systématique à des modèles simples.
- Les résultats négatifs sont écrits et conservés.

## Démonstration locale

La démonstration locale du contrat de sortie utilise une règle fictive intégrée au
code. Depuis la racine du dépôt, avec Python 3.12 :

```powershell
python src/development_demo.py --synthetic-vcf appelé
python src/development_demo.py --synthetic-vcf manquant
python -m unittest discover -s tests -v
```

Les deux premières commandes génèrent chacune un VCF synthétique en mémoire. Un génotype appelé
produit une piste fictive documentée. Un génotype manquant déclenche l'abstention.
Les cas utilisent un contig fictif. La validation GRCh38 et l'intégration de
PharmCAT restent à réaliser.

## Organisation

- [docs/plans/SPRINT-10J.md](docs/plans/SPRINT-10J.md) — décision du 18 décembre 2026
  et échéance de travail au 31 janvier 2027
- [docs/SOURCES.md](docs/SOURCES.md) — registre des sources
- [docs/CONTAMINATION.md](docs/CONTAMINATION.md) — jeux de données exclus du test

## Licence

Tous droits réservés — Marc Su. Voir [LICENSE](LICENSE).
