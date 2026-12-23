# Moteur 3 — quelles lignées conserver pour une évaluation indépendante ?

**23 décembre 2026. Décision de faisabilité.** Les 481 identifiants DepMap
retenus dans le secondaire PRISM sont tous dans le primaire. Entraîner sur
tout le primaire puis tester sur le secondaire réutiliserait les lignées.
Aucune mesure de réponse lue, aucun découpage effectué.

## Registre PRISM

Broad Institute, [PRISM Repurposing 19Q4, version 4](https://doi.org/10.6084/m9.figshare.9393293.v4),
métadonnées et notices téléchargées le 23 décembre 2026. [DataCite](https://api.datacite.org/dois/10.6084/m9.figshare.9393293.v4)
indique CC BY 4.0 pour ce DOI. Le champ licence de [Figshare](https://api.figshare.com/v2/articles/9393293/versions/4)
est vide. Conserver l’attribution et vérifier séparément les droits sur les
autres sources avant diffusion. Fichiers hors Git dans `data/controle-prism/`.

| Fichier sans extension | SHA-256 |
| --- | --- |
| [primary-screen-cell-line-info](https://ndownloader.figshare.com/files/20237718) | `c17174f48264fea0adb3eb4b2b1f2daf61b83999b0db6e4965338e3bd6a9fde2` |
| [primary-screen-pooling-info](https://ndownloader.figshare.com/files/20237721) | `e25f81ebd90d01f7f770fb5ea5ce3115c4e2a71e80a437449c92f7c5d53b8a85` |
| [primary-screen-readme](https://ndownloader.figshare.com/files/20237700) | `309310719fd96580d8f211ca12d501f6624c245b268aa29d8a5286b411f0c63f` |
| [primary-screen-replicate-collapsed-treatment-info](https://ndownloader.figshare.com/files/20237715) | `d649f207a437c9e9910572c5023d02f68a77c946f6e972c998b057160a3505e6` |
| [secondary-screen-cell-line-info](https://ndownloader.figshare.com/files/20237769) | `b93436b5f4bcf5fd14589697be4ca8f99ffd99d639223080380bc514c3718d27` |
| [secondary-screen-pooling-info](https://ndownloader.figshare.com/files/20237766) | `73c4aa555eef63b277a3badbc7ea4dcba05c9c12e2190e373c5a1fda322377f1` |
| [secondary-screen-readme](https://ndownloader.figshare.com/files/20238123) | `ed453e2bbaecff26cf923d8a69290f2c18fd7488d5a7d6903821980e6d49c99d` |
| [secondary-screen-replicate-collapsed-treatment-info](https://ndownloader.figshare.com/files/20237763) | `9d0d1fb4faa87a63cd84965ec5e2b55a9df5680520a41b029abb679cfd4384f7` |

## Contrôle reproductible

Lancer `python -B -m src.recouvrement_prism` depuis la racine.
Le [code](../src/recouvrement_prism.py) vérifie les empreintes des six CSV.
Les deux notices décrivent le traitement des mesures. Les tables de groupes
contiennent des séries communes aux deux exports. Restreindre chacune aux
`screen_id` de sa table de traitements. Joindre par `row_name` unique, exiger
`passed_str_profiling=TRUE` des deux côtés et retenir les identifiants
`ACH-` suivis de six chiffres, concordants lorsque les deux tables les fournissent.
Dédupliquer par identifiant dans chaque série puis dans chaque criblage.

| Criblage | Identifiants par série | Union |
| --- | --- | ---: |
| Primaire | HTS 568, MTS004 554 | 568 |
| Secondaire | HTS002 481, MTS005 481, MTS006 481, MTS010 480 | 481 |

87 identifiants propres au primaire, aucun propre au secondaire. Ce décompte
porte sur les métadonnées filtrées. Il ne garantit ni matrice complète, ni
indépendance des origines, ni disponibilité d'un profil basal par lignée.

## Choix pour le pilote

- **PRISM** est le premier candidat au développement sur une seule série.
  Les notices documentent une correction ComBat entre lots et des mesures
  en groupes. Avant tout découpage, vérifier les dépendances entre groupes,
  les lignées dérivées et la possibilité d’isoler le prétraitement. Bloquer
  toute conclusion indépendante si des paramètres sont appris sur les deux
  ensembles. Ne pas traiter les 87 identifiants comme des origines validées.
- **GDSC2** recense 969 lignées et 297 composés selon [Sanger](https://depmap.sanger.ac.uk/documentation/datasets/drug-sensitivity/).
  Les courbes sont ajustées conjointement et les identifiants de composé
  peuvent être multiples. La [politique d’usage](https://depmap.sanger.ac.uk/documentation/data-usage-policy/)
  du portail impose un accord préalable pour l’usage commercial. Aucun
  fichier récupéré. Ne pas intégrer à ce stade.
- **CellMiner** reste en réserve. Les [séries NCI-60](https://discover.nci.nih.gov/cellminer/datasets.do)
  se rapportent au même panel avec des méthodes différentes. Les conditions
  de réutilisation des archives restent à clarifier. Ne pas assimiler leurs
  mesures aux variations relatives de viabilité de PRISM.

Avant d’appliquer le [pilote](plans/PILOTE-REPONSE-LIGNEES.md), identifier
une source de profils basaux sans standardisation sur le panel complet,
établir une table d’origines et vérifier quelles unités restent séparables.
Conserver le test scellé. Une mesure de réponse sur lignées ne démontre
aucun gain de classement thérapeutique face à Open Targets.
