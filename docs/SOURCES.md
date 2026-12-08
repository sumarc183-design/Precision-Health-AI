# Registre des sources

Chaque source est enregistrée ici **avant** d'être utilisée : version, licence, date de
récupération, empreinte. Une source sans ligne dans ce tableau ne doit pas servir.

Vérifié le 8 décembre 2026.

## Modèles

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| CellGemma (`google/cellgemma-e4b`) | base Gemma 4 E4B | Apache 2.0 | 2026-12-08 | non téléchargé |

Notes CellGemma :
- 8 milliards de paramètres au total, 4,5 milliards effectifs. Contexte 16K.
- Modèle non conversationnel. Entrée textuelle, sortie = liste ordonnée de gènes.
- Deux étages : le modèle produit des gènes classés, puis un décodeur propre à chaque
  jeu de données reconstruit des valeurs continues.
- Les décodeurs ne se transfèrent pas entre technologies de mesure différentes.

## Outils

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| PharmCAT | 3.4.0 (2026-07-14) | MPL-2.0 | 2026-12-08 | à calculer au téléchargement |

Notes PharmCAT :
- Entrée VCF, référence GRCh38 uniquement.
- Le préprocesseur fourni est à utiliser avant l'outil principal.
- La documentation du projet **déconseille** de déterminer CYP2D6 à partir d'un VCF.
  Ce gène est donc marqué « non couvert » dans notre périmètre.
- Les positions attendues sont livrées avec chaque version (`pharmcat_positions`).

## Bases de connaissances

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| ClinVar | à fixer | domaine public (NCBI) | — | — |
| ClinPGx | à fixer | à vérifier avant usage | — | — |
| Open Targets | à fixer | CC0 à confirmer | — | — |

## Jeux de données

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| VCF synthétique (généré ici) | — | ce dépôt | — | généré par script versionné |

Aucun jeu de données externe n'est téléchargé à ce stade.

## Règles

1. Pas de compte, pas de signature, pas de formulaire d'accès sans accord explicite
   de Marc. Les sources en accès libre uniquement.
2. L'empreinte est calculée à la récupération et ne change plus. Si elle change, la
   source est considérée comme une nouvelle version.
3. Les jetons d'accès ne sont jamais écrits dans ce dépôt.
