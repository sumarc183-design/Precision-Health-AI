# PRISM HTS — listes d’origines et statut basal

23 décembre 2026. Complément au [plan de qualité](QUALITE-HTS.md).
Listes techniques construites avant lecture des valeurs. DP7 est destiné
au développement. DP8 reste fermé. Ces listes ne constituent ni une
réservation confirmatoire ni une autorisation de passage sur le test.

## Vérification de la condition ARN

DepMap décrit les mesures ARN comme basales, antérieures au traitement
dans les [précisions de 2023](https://forum.depmap.org/t/how-to-download-all-gene-expression-data-before-and-after-drug-treatment/2528)
et [de 2025](https://forum.depmap.org/t/availability-of-rna-seq-data-after-drug-treatment/4099).
C’est une déclaration sur la collection. Elle ne garantit pas une mesure
sur le même échantillon ou dans les mêmes conditions que PRISM.

Le [contrôle](../../src/listes_prism.py) recoupe les tables de profils
[déjà inventoriées](../ORIGINES-PRISM.md) avec deux fichiers supplémentaires
de [DepMap Broad 24Q2 v1](https://doi.org/10.25452/figshare.plus.25880521.v1),
CC BY 4.0, reçus le 23 décembre 2026. Empreintes avant lecture.

| Métadonnées de lignées | SHA-256 |
| --- | --- |
| [ModelCondition.csv](https://ndownloader.figshare.com/files/46489738) | `8f391dd630679bebc996ad985dc788457ef90797dc7d32703dacce01170796f6` |
| [OmicsDefaultModelConditionProfiles.csv](https://ndownloader.figshare.com/files/46489828) | `8bc5495f4ee864e8224b141d706ff7b411a0e6aa3323ed38fe9e3f881747c187` |

Les 558 profils HTS ont une source BROAD et le même identifiant de profil
ARN par défaut au niveau du modèle et de sa condition. Aucune condition
parente renseignée sur ces profils. Les trois champs de traitement sont
vides sur les 2 603 lignes de la table. Leur silence ne constitue donc
aucune preuve individuelle supplémentaire. Retenir la qualification
basale de la collection pour le développement avec cette réserve.

## Affectations reproductibles

Reprendre les [règles de séparation](../SEPARATION-PRISM.md). Relier
les 568 modèles avant sélection, exclure toute composante commune aux
deux lots, conserver le premier modèle admissible par ordre lexical
dans chaque autre composante. Aucun remplacement après contrôle qualité.
Une origine est ici une composante des liens connus, sans garantie
d’exhaustivité. Les deux lots restent confondus avec leur rôle expérimental.

| Liste hors Git dans `data/controle-depmap/` | Origines | SHA-256 des octets JSON |
| --- | ---: | --- |
| `liste-DP7.json` | 284 | `e4fe32f70b9a199a8a482d0fa30cc8560bc33254d36b4c934c815f6533fd67e6` |
| `liste-DP8.json` | 265 | `e2314ed36462a5a3201239596d431515d5ac174fb7435bf3f418d6434c356ac1` |

Chaque entrée relie modèle, composante HTS, groupe de mesure, profil
et condition. Depuis la racine, `python -B -m src.listes_prism` reconstruit
les correspondances et vérifie les fichiers. L’option `--creer` permet
de recréer les fichiers absents après vérification des empreintes attendues.
Elle ne remplace aucun fichier existant.

Avant l’analyse réelle, commiter le plan de qualité et ce complément
avec leurs dépendances. Le premier calcul prévu porte uniquement sur
la complétude et la qualité de DP7, sans prédiction ni lecture des valeurs DP8.
