# Contrôle des matrices PRISM et DepMap du 23 décembre 2026

Les identifiants des deux matrices concordent avec les tables de métadonnées.
Les 558 modèles HTS avec un profil ARN annoncé ont bien une ligne dans
la matrice DepMap. La présence d'une ligne ne garantit ni un profil basal
adapté ni des mesures complètes.

## Registre

Les deux versions sont sous CC BY 4.0 selon leurs notices DataCite.
Les fichiers et reçus restent hors Git dans `data/matrices-prism/`.
Les tailles et empreintes MD5 ont été comparées au catalogue Figshare.
Les SHA-256 locaux ont été consignés avant le contrôle des axes.

| Source du Broad Institute | Fichier du 23 décembre 2026 | Octets | SHA-256 |
| --- | --- | ---: | --- |
| [DepMap 24Q2 v1](https://doi.org/10.25452/figshare.plus.25880521.v1) | [OmicsExpressionProteinCodingGenesTPMLogp1.csv](https://ndownloader.figshare.com/files/46490878) | 460 868 099 | `39eff342bbbbe0a40208545e93a69cc85a945899592f9d683f87e3b2bb121670` |
| [PRISM Repurposing 19Q4 v4](https://doi.org/10.6084/m9.figshare.9393293.v4) | [primary-screen-primary-mfi.csv](https://ndownloader.figshare.com/files/20237706) | 67 490 506 | `a97166f56122b417e2d658c324e2782bde29172144c9bc71b0bf1b25fb389a77` |

## Relecture hors ligne

Depuis la racine, lancer `python -B -m src.axes_matrices_prism`.
Le [contrôle](../src/axes_matrices_prism.py) vérifie chaque empreinte avant
lecture des en-têtes et identifiants de lignes. Il compte les séparateurs
sans décoder les valeurs. Il refuse les doublons, les largeurs incohérentes
et les écarts d'identifiants, même à effectif égal.

- DepMap contient 1 517 profils et 19 193 colonnes de gènes. Les identifiants
  de profils concordent avec tous les modèles ARN par défaut.
- PRISM contient 588 lignes, contrôles compris, et 17 058 colonnes.
  Les identifiants de lignes et de colonnes concordent avec les deux tables
  correspondantes. HTS représente 14 961 colonnes, contrôles compris.
- Sur 568 modèles HTS retenus, 558 ont une ligne ARN et 10 en sont dépourvus.

Le [contrôle des origines et des lots](ORIGINES-PRISM.md) reste applicable.
Aucune valeur de réponse interprétée, aucune sélection sur les résultats,
aucune réservation. Avant tout calcul, résoudre la séparation des lots
et figer le protocole. Les comparaisons de performance restent suspendues.
