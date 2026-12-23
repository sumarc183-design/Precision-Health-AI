# CellMiner et moteur 3

Le 23 décembre 2026, après la rédaction du [plan du pilote](plans/PILOTE-REPONSE-LIGNEES.md),
les deux archives de réponses ont été téléchargées depuis le [catalogue du NCI](https://discover.nci.nih.gov/cellminer/loadDownload.do).
La mention « Aucune archive téléchargée » décrit donc l’état initial.

| Instantané local du 23 décembre 2026 | Octets | SHA-256 local |
| --- | ---: | --- |
| [DTP_HTS384_NCI60_RAW.zip](https://discover.nci.nih.gov/cellminer/download/rawdataset/DTP_HTS384_NCI60_RAW.zip) | 501279 | `7418306bb117154fcd554fd72ee70dc514fadce8faa5c101cdc12ebb69a38a45` |
| [DTP_NCI60_RAW.zip](https://discover.nci.nih.gov/cellminer/download/rawdataset/DTP_NCI60_RAW.zip) | 24409979 | `2a3618c1ee6d535ae603dea3fa57c1b6e22e267306274ba350c872e84fb9a5ab` |

Aucune version propre aux archives ni empreinte officielle confirmée.
Accès public, licence de réutilisation et de redistribution à confirmer
avant exploitation. Les fichiers et leurs fiches locales restent dans
`data/cellminer/`, hors Git.

Depuis la racine, `python -B -m src.inventaire_cellminer` vérifie les
empreintes avant de consulter le répertoire de chaque ZIP. Les deux
archives contiennent chacune un classeur de réponses et deux fichiers
de documentation. Aucun classeur ouvert. Ce contrôle détecte une dérive
locale, sans certifier le contenu scientifique.

## Conditions avant toute évaluation

Les [deux séries NCI-60](https://discover.nci.nih.gov/cellminer/datasets.do)
portent sur le même panel. Un changement de méthode de mesure ne garantit
aucune indépendance. Vérifier les origines communes et les unités, puis
identifier les profils basaux sans normalisation sur le panel complet.
En cas de recouvrement, exclure de l’apprentissage chaque origine réservée
à la validation, y compris ses synonymes. Si les échelles sont incompatibles,
déclarer la comparaison inter-séries non mesurable. Figer et commiter le
protocole avant le passage unique. Le gain de classement face à Open Targets
reste une question distincte.
