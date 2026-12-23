# PRISM HTS — disponibilité des profils et séparation des lots

**23 décembre 2026.** Les métadonnées permettent de relier 558 lignées HTS
à un profil ARN. La séparation stricte des origines et des deux niveaux de
lots laisse un seul bloc. Ne pas lancer le [pilote](plans/PILOTE-REPONSE-LIGNEES.md)
sur les réponses corrigées comme validation indépendante.

## Registre complémentaire

Les sources PRISM sont celles du [contrôle de recouvrement](RECOUVREMENT-PRISM.md).
L’étude porte sur HTS, la série du primaire couvrant les 568 identifiants
retenus. Fichiers complémentaires récupérés le 23 décembre 2026 dans
`data/controle-depmap/`, hors Git. Les quatre entrées ci-dessous sont sous
CC BY 4.0. Les requêtes et empreintes locales précèdent la lecture.

| Source et version | Fichier | SHA-256 |
| --- | --- | --- |
| [DepMap Broad 24Q2 v1](https://doi.org/10.25452/figshare.plus.25880521.v1) | [OmicsDefaultModelProfiles.csv](https://ndownloader.figshare.com/files/46489831) | `1be4a67ee7ad7fb88ac2dbc467eb53cdd94806f7458433ced3331641756be321` |
| DepMap Broad 24Q2 v1 | [OmicsProfiles.csv](https://ndownloader.figshare.com/files/46500358) | `e0125eebaca48c4f084218e372ca2da70a2de3ab3f6756462f3daecc258ea4aa` |
| DepMap Broad 24Q2 v1 | [README.txt](https://ndownloader.figshare.com/files/46500415) | `e0538d922dcee4e9f85241b622f0a984cc004fffa37f9fd1f7847d9ce42d323c` |
| [Cellosaurus, SIB](https://www.cellosaurus.org/faq), version 57, instantané API | [liens.tsv](https://api.cellosaurus.org/search/cell-line?q=dr%3ADepMap&fields=ac%2Cdr%2Chi%2Coi&format=tsv&rows=2000) | `18975a985bb02533e76dd4c82da089423309e46fc35b502d924e3e12dbdd85d3` |

## Contrôle hors ligne

Lancer `python -B -m src.origines_prism`. Le [module](../src/origines_prism.py)
vérifie les empreintes des tables, reprend les règles STR et les clés ACH
du primaire puis exige un profil ARN par défaut confirmé par le même couple
ModelID et ProfileID dans la table détaillée. Les lignées sont reliées par
les [champs Cellosaurus](https://api.cellosaurus.org/api-fields) de référence
DepMap, de parenté hi et d’origine commune oi. Les connexions transitives
sont conservées, y compris via des identifiants exclus des décomptes.

| Vérification | Résultat |
| --- | ---: |
| Identifiants HTS | 568 |
| Profil ARN par défaut | 558 |
| Sans accession Cellosaurus parmi les 568 | 4 |
| Plusieurs accessions parmi les 568 | 0 |
| Profil ARN et accession unique | 558 |
| Composantes selon les origines connues | 550 dont 8 paires |
| En ajoutant les liens de groupe de mesure (pool_id) | 17 blocs de 22 à 97 lignées |
| En conservant également les lots de détection (detection_pool) | 1 bloc de 558 |

Les quatre identifiants sans accession font partie des dix sans profil ARN.
La requête Cellosaurus couvre les 1 894 fiches renvoyées pour DepMap.
Une relation non renseignée ou indirecte via des fiches hors requête peut
manquer. Les 550 composantes ne prouvent donc pas 550 origines indépendantes.

## Prétraitement et décision

Le fichier candidat de DepMap est `OmicsExpressionProteinCodingGenesTPMLogp1.csv`
(460 868 099 octets, non téléchargé). La notice décrit log2(TPM+1) et
distingue la variante corrigée par ComBat. Les tables d’identifiants ne
garantissent ni la présence effective de chaque vecteur ni une condition
basale compatible. Vérifier ces deux points avant utilisation.

La [notice PRISM primaire](https://ndownloader.figshare.com/files/20237700)
décrit un filtrage entre puits du criblage et une correction ComBat entre
lots avant agrégation. Un découpage après ce traitement ne garantit pas
l’isolement des réponses. Le bloc unique est le résultat d’un scénario
conservateur, sans démonstration de fuite effective. Les 17 blocs supposent
que les lots de détection peuvent être séparés sans dépendance résiduelle.

Le [fichier de métadonnées des répétitions](https://ndownloader.figshare.com/files/20237712)
de PRISM 19Q4 v4, CC BY 4.0, archivé le 23 décembre 2026 dans
`data/controle-prism/`, SHA-256
`00a6021d06c28c18035fbea9539499c8032b89c80fc2a9aef544e83114600fdf`,
répertorie les contrôles positifs et véhicule sur chacune des 39 plaques HTS.
La notice prévoit une jointure par `column_name` avec la matrice MFI.
Sa complétude effective et la possibilité de refaire les prétraitements
séparément restent à vérifier. Si cette séparation ne peut être démontrée,
réserver PRISM au développement et chercher une validation externe. Aucun
tirage, apprentissage ou calcul de performance réalisé ici.
