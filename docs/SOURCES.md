# Registre des sources

Chaque source est enregistrée ici **avant** d'être utilisée : version, licence, date de
récupération, empreinte. Une source sans ligne dans ce tableau ne doit pas servir.

Registre ouvert le 8 décembre 2026 ; chaque ligne porte sa date de vérification.

## Contrôle bibliographique de développement sur PAH, 21 décembre 2026

| Source | Version | Licence | Vérifié le | Empreinte SHA-256 brute |
|---|---|---|---|---|
| [UniProt P00439](https://rest.uniprot.org/uniprotkb/P00439.json?fields=accession,ft_variant), accession et variants | 2026_04 | CC BY 4.0 | 2026-12-21 | `943f76fbbfc16605106ff873b344c3b51d90842e735950a5b8d828eb3317c8fb` |
| [NCBI ELink, ClinVar 577 vers PubMed](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=clinvar&db=pubmed&id=577&retmode=json) | ELink JSON 0.3, instantané du 21 décembre | [Politique NCBI](https://www.ncbi.nlm.nih.gov/home/about/policies/), identifiants et liens publics du NCBI uniquement | 2026-12-21 | `f705ddf8927c81ed601cce0f3309092943f011da723dc253dd03bbcd8b7afc07` |

## Présélection des preuves du 18 décembre

| Source | Version | Licence indiquée | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| [MaveDB OTC, métadonnées](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000112-a-1) | urn:mavedb:00000112-a-1, modification 2026-12-04 | CC BY-NC-SA 4.0 pour le jeu | 2026-12-18 | Réponse JSON brute SHA-256 `a747c4337c9a84cb018731b62126712b6f30c2858f94aa8730bdf5a10848be18` |

Fiche consultée pour la présélection uniquement, sans import des tables
de scores dans les moteurs. Les autres liens de la [revue de faisabilité](plans/REVUE-PREUVES-AVAL.md)
sont bibliographiques. Aucun jeu de ces publications n’est utilisé.

**Version commerciale (note du 23 décembre 2026)** : MaveDB OTC (CC BY-NC-SA) n'entre pas dans le
produit. Seules les sources dont la licence permet la vente y sont reprises.

## Modèles

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| [CellGemma (`google/cellgemma-e4b`)](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) | révision de publication du 2026-12-01, base Gemma 4 E4B | Apache 2.0 | 2026-12-08, poids récupérés le 2026-12-09 | Git `6212145e0131d3744171739ea5232afc6aaa7c76` ; trois SHA-256 bruts vérifiés |

Notes CellGemma :

Pour l’essai de chargement Q6 autorisé le 9 décembre 2026, l’API du
[dépôt à la révision fixée](https://huggingface.co/api/models/google/cellgemma-e4b/revision/6212145e0131d3744171739ea5232afc6aaa7c76?blobs=true)
annonce les SHA-256 LFS suivants pour les poids Apache 2.0. Les trois empreintes
brutes ont été vérifiées avant chargement.

| Fichier | SHA-256 attendu |
| --- | --- |
| `model-00001-of-00003.safetensors` | `d32c67754e1bf17fe98d5905fe069f31e4d713dd22851bb8e45ee54ff8bbe5b9` |
| `model-00002-of-00003.safetensors` | `1169c1e380b2058920ef491f7d2ce07349d29ff0d7e8b7d628b65a287eeed088` |
| `model-00003-of-00003.safetensors` | `8ca25d2f8050af10a6837ff7b281f2e7a890b800f39284ec2c50687eeb5bae37` |

Fichiers annexes récupérés le 10 décembre 2026 à la même révision, conservés
hors du dépôt dans le dossier du snapshot. Ils ont été enregistrés ici après
une première lecture le même jour. Les deux fichiers LFS concordent avec
l’empreinte annoncée par l’API du dépôt.

| Fichier | SHA-256 |
| --- | --- |
| `tokenizer.json` | `5a30584f1062c75d8817ebf2abc46f94293ecd38d0ad2de2b6a8fc9df8879bfe` (LFS, concordant) |
| `kg_sentences.json` | `789851c4a58e60f2affce93b10bcafddb6b30000aeba1f62714a02afd1e697d3` (LFS, concordant) |
| `tokenizer_config.json` | `089594a3924fcfd4cb1c596a7906fbf476193519e5198f780912eed02b177e42` |
| `generation_config.json` | `d3624decedd1d0d6eb94a14435aec476554266ab65672a5b9eff1c03920ec072` |
| `README.md` (fiche du modèle) | `e78ea820377cfb6546257212ff3fbdad346fdb17fe35ede575d5e2573e489663` |
| `decoders/<nom>/config.json`, identique pour les six décodeurs génétiques | `d424d3f4e6637258a8dc82788c0d508d5cda845ce1c8eb2e77f368205a9714ce` |
| `decoders/k562/model.safetensors` | `1e1b1eb065444018a47fad38250bac63d53dce702c07e5893fd8bd10d2791b67` (LFS, concordant) |
| `decoders/rpe1/model.safetensors` | `6c04c412989662fe90b385107e3dc8e949a7f21e42d9c7f8be5abb7d51686061` (LFS, concordant) |
| `decoders/hepg2/model.safetensors` | `7ff107be9436426fe3ccd0c30aa08a8964ae292b5043cb00d63ac17e8426a7ae` (LFS, concordant) |
| `decoders/jurkat/model.safetensors` | `864dcab3d313cba95322fcf98a1f3f08b1e661ffdb894a7770edfc2ec74034ae` (LFS, concordant) |
| `decoders/norman/model.safetensors` | `62db24f80bdbce448273bd8d7bde81b95b4b26db0e37c8e40189379bb253146c` (LFS, concordant) |
| `decoders/vcc/model.safetensors` | `932aa16f3afadb9a5498d41fb8b4b87f398cfa9750488df62916e4657bfc4036` (LFS, concordant) |

Empreintes Git des deux fichiers de métadonnées, vérifiées sur les octets
d’origine avec `git hash-object --no-filters` le 9 décembre.

| Fichier | Empreinte du blob Git |
| --- | --- |
| `config.json` | `98e347f419e933d9605994d74bef6db96c7d1784` |
| `model.safetensors.index.json` | `fe082014f13b75b8e7d65ee3419fc615cf70db39` |
- 8 milliards de paramètres au total, 4,5 milliards effectifs. Contexte 16K.
- Modèle non conversationnel. Entrée textuelle, sortie = liste ordonnée de gènes.
- Deux étages : le modèle produit des gènes classés, puis un décodeur propre à chaque
  jeu de données reconstruit des valeurs continues.
- Les décodeurs ne se transfèrent pas entre technologies de mesure différentes.

## Outils

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| PharmCAT (`pharmcat-3.4.0-all.jar`) | 3.4.0 (2026-07-14) | MPL-2.0 | 2026-12-08 | SHA-256 publié : `9317ef632bf6c9786ff0d9d455d4c9f6d2882ebd66ad7256b4ae958ddf454741` |
| Positions de référence PharmCAT (`pharmcat_positions_3.4.0.vcf`) | 3.4.0 (2026-07-14) | MPL-2.0 du dépôt amont | 2026-12-08 | SHA-256 publié : `63f49b9004b6a5ca921deebe8ec59f8e45f6990543e07b7890c0d6201f5e69fc` |
| [COBRApy](https://github.com/opencobra/cobrapy) | `cobra` 0.32.1 sur PyPI ; fichier `LICENSE` de la branche `devel` | **double licence** : `LGPL-2.0-or-later OR GPL-2.0-or-later` (`setup.cfg`) ; le fichier porte les textes GPL-2.0 **et** LGPL-2.1 | 2026-12-17 | `LICENSE`, SHA-256 `f545869994ddac0ef10e761fe5d2c061e483c040216d29dd81ab5ce1d2a41645` |
| [Human-GEM](https://github.com/SysBioChalmers/Human-GEM) | **v2.2.0**, publiée le 2026-12-16 | CC BY 4.0, `LICENSE.md` | 2026-12-17 | `Human-GEM.yml` SHA-256 `f93cab9335f919fb6a9125392191f558706eca4cbe44403508db94f8dde0a495` ; `genes.tsv` SHA-256 `fef873bc00b86b254ee3ecd72270c52be7f2e5ba4dc8b8e2ce44f40462be74ab` ; `LICENSE.md` SHA Git `d7244c0d623e` |
| Eclipse Temurin JRE Windows x64 | 21.0.13.1+2 | GPL-2.0 avec exception Classpath | 2026-12-08 | SHA-256 publié : `e15ee1e54a5a3b38027a09cedfa87bc3348d7dd3ce50866dd3d9671d7fffc6c1` |

Notes PharmCAT :
- Entrée VCF, référence GRCh38 uniquement.
- Le préprocesseur fourni est à utiliser avant l'outil principal.
- La documentation du projet **déconseille** de déterminer CYP2D6 à partir d'un VCF.
  Ce gène est donc marqué « non couvert » dans notre périmètre.
- Les positions attendues sont livrées avec chaque version (`pharmcat_positions`).
- [Publication officielle v3.4.0](https://github.com/PharmGKB/PharmCAT/releases/tag/v3.4.0).
  Le JAR et le VCF des positions ont été récupérés le 8 décembre 2026 dans
  `data/`. Les empreintes ont été vérifiées avant usage.
- COBRApy et Human-GEM sont recensés pour la première brique mécanistique du
  moteur 3. Au 17 décembre 2026, **aucun des deux n'a été installé ni exécuté** :
  seules leurs licences ont été lues, parce que le cadre demande de les vérifier
  avant toute distribution. La conséquence de la double licence de COBRApy est
  écrite dans [ARCHITECTURE.md](ARCHITECTURE.md#51-première-brique--contraintes-du-moteur-1-vers-le-moteur-3),
  et les cas retenus dans
  [PROTOCOLE-MOTEUR-1-VERS-3.md](plans/PROTOCOLE-MOTEUR-1-VERS-3.md). Le modèle a
  été **lu** le 17 décembre 2026 pour relever les réactions des six cas ; aucun
  flux n'a été calculé.
- [Eclipse Temurin 21.0.13.1+2](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2).
  L'archive a été récupérée et vérifiée le 8 décembre 2026, puis extraite sous
  `data/temurin/` pour une exécution locale.

## Bases de connaissances

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/variation/15333/) | VCV000015333.185 | domaine public (NCBI) | 2026-12-08 | Réponse ESummary 15333, SHA-256 `9c13cc426d011c201bd63d487b1bb4565dd167782a3902a235fb0a041bc608e0` |
| [ClinVar, cas PAH](https://www.ncbi.nlm.nih.gov/clinvar/variation/577/) | VCV000000577.156 | domaine public (NCBI) | 2026-12-08 | Réponse ESummary 577, SHA-256 `a187393397c39801201711907dfad36744645bebe274712b22eb0253aa0f22ab` |
| [ClinPGx](https://www.clinpgx.org/page/dataUsagePolicy) | API v1, fiche variant `PA166157267` v7 | CC BY-SA 4.0 pour les données ClinPGx ; [conditions propres au contenu CPIC](https://www.clinpgx.org/page/cpicLicensing) | 2026-12-09 | [Réponse publique rs776746](https://api.clinpgx.org/v1/data/variant/PA166157267?view=max), SHA-256 `ce22592b8f837c8413964901bf6cf4f6ba1ca74ae847975d5d0d5ad9621bb5a8` |
| Open Targets Platform | 26.09 | conditions par source selon le [catalogue](https://platform-docs.opentargets.org/licence) | 2026-12-08 | Réponses HBB pour les deux parcours, SHA-256 identique `306f8d30fd1705d5413b10a1b70b49589a9bdf06c86c0406ed5d500395a8332e` |
| [Open Targets Platform, scores par source](https://platform-docs.opentargets.org/data-access/graphql-api) | 26.09, version renvoyée par l'API | conditions par source selon le [catalogue](https://platform-docs.opentargets.org/licence) | 2026-12-08 | Réponse HBB, SHA-256 `3338d575605a36c80a8266907f803cdd4a4fe3f4287c64af166e0f11f8a8798a` |
| Open Targets Platform, cas PAH | 26.09, version renvoyée par l'API | conditions par source selon le [catalogue](https://platform-docs.opentargets.org/licence) | 2026-12-08 | Réponse PAH, SHA-256 `afadf0d69644f4a266b454115459e40e01657ccfdc205d1e34d5bc44466c433a` |
| [Ensembl VEP + prédictions AlphaMissense](https://rest.ensembl.org/documentation/info/vep_id_get) | Ensembl 116 ; révision du fichier AlphaMissense servi non exposée par le point d'accès | prédictions CC BY 4.0 | 2026-12-08 | Réponse rs334, SHA-256 brut `f40aab25ac6ac2bec47f649a8d77bd219968c4e7f7db5da6c1806c24794d5ab0`. [Empreinte normalisée](#contrôle-de-récupération-du-9-décembre-2026) |
| Ensembl VEP + AlphaMissense, cas PAH | Ensembl 116 ; option `AlphaMissense=1` | prédictions CC BY 4.0 | 2026-12-08 | Réponse rs5030858, SHA-256 brut `cbd3d1d26e893028c1b3f882eb57585f480114ea52353b3eb8f0a0b6638078ae`. [Empreinte normalisée](#contrôle-de-récupération-du-9-décembre-2026) |
| [Ensembl VEP, cas synthétique HbS](https://rest.ensembl.org/documentation/info/vep_region_post) | Ensembl 116 ; option `AlphaMissense=1` | prédictions CC BY 4.0 | 2026-12-08 | Réponse GRCh38 11:5227002 T>A, SHA-256 brut `8c2717e7cc1aa8eabc5c091042af1c33e2ffe7d2f5a637222241a6546de59d10`. [Empreinte normalisée](#contrôle-de-récupération-du-9-décembre-2026) |
| [Ensembl VEP, cas synthétique PAH](https://rest.ensembl.org/documentation/info/vep_region_post) | Ensembl 116 ; option `AlphaMissense=1` | prédictions CC BY 4.0 | 2026-12-15 | Réponse GRCh38 12:102840493 G>A, SHA-256 brut `3ee6658751cc46b7e0862e3a1fe4661f5d3cca4904ac2b6adaa87c2337604740`, SHA-256 du JSON normalisé `2118bf30036a8e01b2557722dc490fe1e48d6f612de2382f83c3d35169d09347` |
| [UniProt, six fiches enzymes](https://rest.uniprot.org/uniprotkb/P00439.json) | version du 2026-12-17 servie par l'interface publique | CC BY 4.0 | 2026-12-17 | Accessions `P00439`, `P16930`, `P07902`, `P00966`, `P00480`, `P11413` ; champs `cc_catalytic_activity` et `cc_disease` seulement |
| [UniProt ASL](https://rest.uniprot.org/uniprotkb/P04424.json) | 2026_04, fiche 251 | CC BY 4.0 | 2026-12-18 | JSON brut SHA-256 `f9d3f7e82c3930cb6a970a94f64563eba00e7bf5a8658fc2869315b9055f5742` |
| [UniProt ASS1](https://rest.uniprot.org/uniprotkb/P00966.json) | 2026_04, fiche 252 | CC BY 4.0 | 2026-12-18 | JSON brut SHA-256 `32876dfd623d27bd55c86e7a97a286b1c71b08ed9590514c5cc857d0b2a161f8` |
| [UniProt OTC](https://rest.uniprot.org/uniprotkb/P00480.json) | 2026_04, fiche 258 | CC BY 4.0 | 2026-12-18 | JSON brut SHA-256 `732d9901f51ae337083ef7af93e24c471f8eca0675b32691182de48fdef45903` |
| [UniProt `humsavar.txt`](https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/variants/humsavar.txt) | Release 2026_04 du 04-Nov-2026 | CC BY 4.0, déclarée dans le fichier | 2026-12-17 | Fichier entier, 8 728 306 octets, SHA-256 `ab4c690830d07798b862649da5e145a71450ba491309f10b016ed7eae27f1222` |
| [Correspondances MONDO (`mondo.sssom.tsv`)](https://purl.obolibrary.org/obo/mondo/mappings/mondo.sssom.tsv) | fichier servi le 2026-12-17 ; l'en-tête ne porte pas de numéro de version | en-tête : `license: unspecified` — MONDO est annoncé CC BY 4.0 sur son dépôt, **non confirmé par le fichier**, à vérifier avant toute distribution | 2026-12-17 | Fichier entier, 13 144 868 octets, SHA-256 `3e44d8d186d83ab44e3b2a5a62d57e46495e2bdf1dbec03302f9c82b70f3b30f` |

Les six fiches enzymes servent les conséquences attendues de la
[première brique mécanistique](plans/PROTOCOLE-MOTEUR-1-VERS-3.md#8-les-conséquences-attendues-écrites-avant-le-calcul) :
elles sont la source **indépendante de Human-GEM** à laquelle le modèle est
comparé. Elles ont été lues sans jeton ni adresse de contact.

Les deux lignes suivantes servent la vérité du jeu d'évaluation de l'objectif B
(voir la [section 13 du protocole](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md#13-amendement-du-17-décembre-2026-second--une-vérité-au-niveau-du-variant-sans-inscription)).
Aucun moteur ne les lit. Au 17 décembre 2026, seules leur accessibilité, leur
version et la taille du jeu disponible ont été contrôlées : aucune mesure n'a
été calculée dessus.

ClinPGx est recensé pour la pharmacogénomique. Le sprint a utilisé le matcher
de PharmCAT pour vérifier les appels CYP3A5, puis consulté une fiche variant
pour contrôler l'identité de l'allèle GRCh38. L'évaluation des annotations
ClinPGx et des recommandations CPIC reste hors de cet essai de concordance.

### Contrôle de récupération du 9 décembre 2026

Réponses publiques récupérées dans le dossier local ignoré
`data/reproduction-2026-12-09/`. Les réponses ClinVar avaient les mêmes
empreintes brutes que les archives. Pour Ensembl VEP 116 avec AlphaMissense
(prédictions CC BY 4.0), les nouvelles empreintes brutes sont :

| Réponse | SHA-256 brut du rejeu | SHA-256 du JSON normalisé, commun à l'archive et au rejeu |
| --- | --- | --- |
| rs334 | `02614952e17706849d5f4d690c6d71df1b0c5eb0c52fe2bbd92a95cede42a8d6` | `eca5fad061aa38e280f2733472f7bbbff707515c761b888ecc8dca846437ae67` |
| rs5030858 | `6914947e3cc5c6cf77788205ce84b5bdaee65a1a386e17bbd7ee23bea56f0d53` | `69c0439c1662b75c6683cc15700e99e5e2e4b8327f8a99d46a4f99f0c23fd95e` |
| HbS par coordonnées | `2ae3cbfc8f20d234233310eceb92b81934b78d76034cc966666e49cf8ca9f303` | `7ff04b2e043baef3f90cba122653561aa2943602b3cb27bdc18c2028a7d1e1f8` |

Pour ces trois réponses VEP, le contrôle peut vérifier le JSON encodé en
UTF-8, avec les clés triées et sans espaces de mise en forme. L'ordre des
listes est conservé. ClinVar et Open Targets ont reproduit leurs SHA-256
bruts et restent vérifiés octet pour octet.

## Jeux de données

| Source | Version | Licence | Vérifié le | Empreinte |
| --- | --- | --- | --- | --- |
| VCF synthétique (généré ici) | — | ce dépôt | — | généré par script versionné |
| VCF synthétique du contrôle HbS | GRCh38, un locus public et un génotype fictif | généré dans ce dépôt | 2026-12-08 | SHA-256 `9e59f3ce8b8cc5b02cdc2340611d5d447711388624e8f61914ea9170a8b4ee87` |
| VCF synthétique HbS incomplet | GRCh38, même locus avec génotype manquant | généré dans ce dépôt | 2026-12-09 | SHA-256 `6afa038dd08c2a2e5c90a29f0ffbd07e9ce469350bb86bda8dcdbaebea04f65b` |
| VCF synthétiques PAH | GRCh38, `rs5030858`, génotype fictif complet ou manquant | généré dans ce dépôt | 2026-12-09 | SHA-256 complet `cc68752c262785e58758a77907fd72156d5da0c40d5b4da9a711b445d8f12673`, incomplet `45bf32de766c797fcb119b6d279c57aa07372984ed739847fad95f3263eea484` |
| Observation biologique fictive HbS | schéma 1, fraction HbS fictive en pourcentage | généré dans ce dépôt | 2026-12-09 | SHA-256 `dcef0a5abd67c0345b189b523b3ad84bcf29253ff358ca538e34ab8700a8eeb6` |
| VCF synthétiques CYP3A5 / CYP2C19 | GRCh38, panneau PharmCAT 3.4.0 ; définitions CYP2C19 embarquées CLINPGX `2026-07-13-11-40` | VCF générés dans ce dépôt | 2026-12-09 | Partiel `217fc71f0b5a550f895167b5f1ceb913b9a77e54adb225605877133025b65cd1`, intermédiaire `87d85ce3f61d5247593ca86839c0be5c837882ce6c0b6c3ef995cb44aecebfba`, complet `8a1e57c80239fa4a5950878ab8a536423e568facb20595c36578ecfd844e3f36` (SHA-256) |
| VCF synthétiques de contrôle de phase | mêmes loci et génotypes que le cas complet ci-dessus | VCF générés dans ce dépôt | 2026-12-09 | Phase opposée `4b11c07fa30038d2133e9721e538cc3e907b3c772547cd80d9a311a10a08e96a`, non phasé `d05f44de159df7563853c6611fcfa54a03de5c37c2d3bf045787fab7ae686544` (SHA-256) |
| [scPerturb](https://www.nature.com/articles/s41592-023-02144-y) | catalogue candidat, jeu source à sélectionner | à vérifier pour le jeu retenu | 2026-12-08 | aucun fichier sélectionné |
| [AissaBenevolenskaya2021](https://www.ncbi.nlm.nih.gov/bioproject/628589) | GEO GSE149383 / PRJNA628589, candidate Q4 | conditions de réutilisation du fichier à vérifier | 2026-12-08 | métadonnées consultées, aucun fichier récupéré |
| [GSE345058](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE345058) | GEO public le 2026-08-26, PRJNA1483600 / SRP713562, runs SRA publics le 2026-07-01, candidate Q4 | politique NCBI : aucune restriction posée par NCBI sur l’usage ou la diffusion, et pas de dépôt accepté avec restriction de réutilisation ; aucune restriction déclarée par les déposants dans la notice ; tables Zenodo v2 sous CC BY 4.0 | 2026-12-10 | liste des 64 runs SRA, SHA-256 `f59e5620d7a4550f700242120166fe0192dd8c02e1b3fdb88bd4b47174a2cb82` ; matrice et annotations : lignes suivantes |
| Matrice brute GSE345058 (fichier supplémentaire GEO) | `GSE345058_raw_counts.mtx.gz`, 10 956 707 618 octets, déposée le 25 août 2026 ; taille conforme à l’en-tête du serveur | politique NCBI ci-dessus | 2026-12-10, enregistrée avant toute lecture du contenu | SHA-256 `abbcdd70f7de6f726c5ef6e0f63d28104f4a383fcda7502ff06d481287352189` |
| Annotations GSE345058 (fichiers supplémentaires GEO) | `cell_annotations.csv.gz` (38 Mo), `sgRNA.csv.gz`, `gene_annotations.csv.gz`, déposés les 25 et 26 août 2026 | politique NCBI ci-dessus | 2026-12-10, enregistrés après une première lecture le même jour | SHA-256 cellules `5561c19d1020b6bcb7bf7e9a6f7a875df00097d9674723063eb0928cbe849fdf`, guides `ec973d729a75407a091a5b363ebb8b286ef5acebfe421ede7dc042a469b4a72d`, gènes `7cbed598dcda0125bcc7aad1dbb79c23ac17f296368d2d4f2873535acf54d0e9` |
| [Catalogue scBaseCount](https://github.com/ArcInstitute/arc-virtual-cell-atlas/blob/main/scBaseCount/README.md) | version 2026-01-12, catalogue humain `sample_metadata.parquet` modifié le 2026-06-26 | non déclarée dans le README ; métadonnées consultées pour le contrôle de contamination, non redistribuées | 2026-12-10 | SHA-256 `0f2531e3243d5b31d00b6b8138164cffc8ce3eba63799dcdaee33a3d032991e4` |
| [Cribles Replogle 2022, K562 et RPE1](https://doi.org/10.25452/figshare.plus.20029387) | Figshare version 1 du 2022-06-09, fichiers bruts agrégés `K562_essential`, `rpe1` et `K562_gwps` ; seules les listes de gènes ciblés sont lues, pour le recouvrement de Q4 | CC BY 4.0 | 2026-12-11, enregistrés après un contrôle d’ouverture ; MD5 conformes à Figshare | SHA-256 `80de95e54fcbca0e0537d569b43ec92fde6bd0482801505504baebe3118dcadf`, `603c655f1cfa41d649baf3ae63fca224cc11f297e40d4ed59d390b1e8d2e2db2`, `7cec96b3b76169abbf6b6ab9d10bf00d71d942d89e63292351f745e130b154db` |
| [Crible Norman 2019](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE133344) | GEO GSE133344, `filtered_cell_identities.csv.gz` du 2019-06-26 ; seule la liste des guides est lue | politique NCBI ci-dessus | 2026-12-11, enregistré après un contrôle d’ouverture | SHA-256 `daf30337e7f6f07096d57e0d81db784bef00c87bd1fc927f018792c2f7af81e4` |
| [Collections CZ CELLxGENE](https://api.cellxgene.cziscience.com/curation/v1/collections) | état de l’API de curation au 2026-12-10, 414 collections | métadonnées publiques, non redistribuées | 2026-12-10 | SHA-256 `ca68527332e21628ac5d2fa4814b7c7250929f7bb42f1f0bce0ded5f3ca29ff1` |
| [Rapport CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf) | PDF du 2026-12-01 | lecture seule, non redistribué | 2026-12-10 | SHA-256 `2f2e085527f7a0a925aa0cc0222b9aecd1cfa3628cf0afda2b332fe3b2c801ff` |

La réponse du cas synthétique PAH a été récupérée le 15 décembre 2026, après
la décision d'aligner ce parcours sur les coordonnées du VCF. Elle remplace la
requête par identifiant `rs5030858` dans le parcours `--pah --hypothesis`
seulement. Les deux réponses portent dix annotations avec score et désignent
le même gène `ENSG00000171759`. Son empreinte normalisée sert de référence
dès la première récupération, sans rejeu : un écart brut ultérieur ne sera
accepté que si ce SHA-256 normalisé correspond.

### Tirage du jeu de l'objectif B, 17 décembre 2026

Scellé **avant** qu'aucun moteur n'ait lu un cas, selon la
[section 14 du protocole](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md#14-amendement-du-17-décembre-2026-troisième--la-règle-de-tirage-fixée-avant-toute-mesure).
Le fichier reste sous `data/`, hors du dépôt.

| Élément | Version | Vérifié le | Empreinte |
| --- | --- | --- | --- |
| Tirage, graine 42, **remplacé** | mêmes 120 cas, sans l'identifiant dbSNP | 2026-12-17 | `tirage-120-graine-42.json`, SHA-256 `8bde965130180dcb934b2ae2e7a20cc028760dd9529b5c0e74b13e2d1174c9af` |
| Tirage, graine 42 | 120 cas sur 120 gènes, un variant par gène, tirés parmi 16 560 cas et 818 gènes ; 89 portent un identifiant dbSNP | 2026-12-17 | `tirage-120-graine-42.json`, SHA-256 `5a0ec78e4542db0ccea8a2a2d2df4d1ab4b49b3405849783555de18b6c3e1c52` |

Le tirage a été rejoué et rend **la même empreinte**, ce qui est la seule preuve
utile qu'il ne dépend ni de l'ordre de lecture des fichiers ni de l'instant où il
a été exécuté. Aucune requête n'a été faite sur ces cas : les moteurs ne les ont
pas encore lus.

La première empreinte est conservée ci-dessus et marquée **remplacée**. Le
fichier a été refait pour y porter l'identifiant dbSNP de chaque variant, devenu
nécessaire après la correction de la
[section 15 du protocole](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md#15-amendement-du-17-décembre-2026-quatrième--comment-clinvar-est-interrogé).
**Les 120 couples gène–variant sont identiques**, comparaison faite avant de
remplacer le fichier : seul le contenu de chaque ligne s'est enrichi.

### Tirage du locus non préparé, 15 décembre 2026

Enregistré avant toute lecture du contenu des fiches, selon la
[section 5 du protocole](plans/PROTOCOLE-LOCUS-NON-PREPARE.md). Les réponses
restent sous `data/`, hors du dépôt. ClinVar est dans le domaine public (NCBI).

| Élément | Version | Vérifié le | Empreinte |
| --- | --- | --- | --- |
| Population admissible | requête E-utilities figée au protocole, 2 512 092 variants | 2026-12-15 | `clinvar-population-locus.json`, SHA-256 `2a38ec4e85c183cce775bb61c58174dd1bfb301a722bc842bc4e379c8c558c5e` |
| Tirage, graine 42 | rangs 104 902, 466 956, 936 213, 1 027 150 et 1 153 556 | 2026-12-15 | `clinvar-tirage-locus.json`, SHA-256 `21796db9e525034ff958424a236593882fcb36a44fd92909d7a6baf9b2bb1c8d` |
| Population admissible, second tirage | même requête, **2 513 090 variants** | 2026-12-16 | `clinvar-population-locus-2.json`, SHA-256 `65e731dec620a216a4e0cd1344744c958558a594bc9758b18e8b0d1450b0820f` |
| Tirage, graine 43 | rangs 80 350, 161 698, 403 846, 603 699, 1 199 924, 1 551 377, 1 900 813, 1 940 000, 2 089 905 et 2 511 582 | 2026-12-16 | `clinvar-tirage-locus-2.json`, SHA-256 `ac8a204d1dab548ae9d862c67c7fdd8dafd6513ebe5bd86d385cd15798109da5` |

**Fiches du second tirage, scellées le 16 décembre 2026 avant lecture.**

**Annotations des dix loci du second tirage, 16 décembre 2026.** Chaque réponse
est écrite et son empreinte inscrite au registre **avant** d'être lue. Les dix ont
été annotées à la révision `15ed50b` avec `src/` modifié : l'option `--suffixe`
de `annotate_locus.py` n'était pas encore commitée au moment de la récupération,
et le registre porte donc `15ed50b+modifié` pour chacun.

| Cas | Source | Fichier | SHA-256 |
| --- | --- | --- | --- |
| `tire-4863042` | vep | `ensembl-locus-tire-4863042.json` | `520de64220449d76d90c2616b9841d369d6563dc172ac0131b2e0ee8ce90b43a` |
| `tire-4863042` | opentargets | `opentargets-locus-tire-4863042.json` | `91bf4a3fcbbf7df1b4ab60b22bbe0b8c571e6768d948cfb16929d42c5a79dd30` |
| `tire-4675180` | vep | `ensembl-locus-tire-4675180.json` | `a8c3d9065eefb426756e4d773e24c3e32549ef2a4891cdcf6adf0bcdbe491b04` |
| `tire-4675180` | opentargets | `opentargets-locus-tire-4675180.json` | `5146444ca6929bbcdca0ec8fcb36958dafdbd5c368332327a6065eb170bc9e6e` |
| `tire-4171064` | vep | `ensembl-locus-tire-4171064.json` | `2857efcdc8dd1a13863b65859efe2a3e7df237ca93e90a829d48a50c417b8301` |
| `tire-4171064` | opentargets | `opentargets-locus-tire-4171064.json` | `ae437ee739f39a101cd828090b48c3d0188d43ef71faf61c481c67593d618ad3` |
| `tire-3948839` | vep | `ensembl-locus-tire-3948839.json` | `10e6471cd50e8b462fd9253da23b7ffc391cbd78accbfbc4e55943e7be9a4b95` |
| `tire-3948839` | opentargets | `opentargets-locus-tire-3948839.json` | `0d1b34cb1a10c053a0a5af74b15396276f14e5777bdcb0f3032ddf152070cbe2` |
| `tire-3115863` | vep | `ensembl-locus-tire-3115863.json` | `56144e15867fc0db6b753cf70dcedc61ed61379ca72d561d7951d17a51a41325` |
| `tire-3115863` | opentargets | `opentargets-locus-tire-3115863.json` | `1b12cceb0f90808f9eeaac57e288c538c230f2088b7c7bf3de3616e9ba7d78e5` |
| `tire-2397074` | vep | `ensembl-locus-tire-2397074.json` | `965b6bd8caec5ac7da51ceba8db8ec59ce763fa6dcf26504000bd38229c777bd` |
| `tire-2397074` | opentargets | `opentargets-locus-tire-2397074.json` | `366bdb3e2ed5b02b29f653485f740e8551f65151fb4be5f9638e71268bc68d7b` |
| `tire-1767973` | vep | `ensembl-locus-tire-1767973.json` | `ea068d085f06f64368090286726642d386968bb52882a2792ba505f97b348973` |
| `tire-1767973` | opentargets | `opentargets-locus-tire-1767973.json` | `64d9115f7ede151c974dac15aac2cbf9a7646eeda3d2770083ec6ce9400f8e6e` |
| `tire-1698420` | vep | `ensembl-locus-tire-1698420.json` | `8488ef50fc38f7fc4de4bc158a1d84734a5bc65a0288d761d41433339064aae2` |
| `tire-1698420` | opentargets | `opentargets-locus-tire-1698420.json` | `d317f3955366373fd4d572a081bbf05a56c03deeb51a7ee6b5905dc5016eaf09` |
| `tire-1344333` | vep | `ensembl-locus-tire-1344333.json` | `4b428aab2cec77bec5edc76395e8fb5f1d36b2c999b26d4b6ef623afe7ee0a65` |
| `tire-1344333` | opentargets | `opentargets-locus-tire-1344333.json` | `de1d9df4e6ddaa4aecfc893ed76b194b59d276b22bc2b8c948b4835fb3b77839` |
| `tire-3113` | vep | `ensembl-locus-tire-3113.json` | `d09fc28bb9c7b25770762a3f8e3e704884cee1389132026f7f49ea95470c40f0` |
| `tire-3113` | opentargets | `opentargets-locus-tire-3113.json` | `8dbe95a2b9a24e351f25b23bee35336b68abdd877819ccc756c3bf3546b100ea` |


| Fiche ClinVar tirée | Rang | Octets | SHA-256 |
| --- | ---: | ---: | --- |
| `clinvar-4863042.json` | 80 350 | 2 177 | `54481a964a37b0c53fca31b821d277490bdde6a48245b536b5e34fdf89223dfa` |
| `clinvar-4675180.json` | 161 698 | 2 179 | `d97308c2370080fb547ec46230f6709914019f785d3773bf65c09d1fb9c926a1` |
| `clinvar-4171064.json` | 403 846 | 2 328 | `41e9443a18a4b76e544602976478cc31f4d326ac1dbee8c7cc738e6edf33aadc` |
| `clinvar-3948839.json` | 603 699 | 2 247 | `b6d68137e1097270d7c72cd11bbc877f10078db9669aa2ae67a7ff9fb72c3663` |
| `clinvar-3115863.json` | 1 199 924 | 2 432 | `3aacdb16565116edab68eb9b84df8bf32833b539c80d8bc343896545dafe94b2` |
| `clinvar-2397074.json` | 1 551 377 | 2 563 | `b55a3f2c4bd524fad633e669a1c1660e9e4a940795a8ef9b43969b8d0df4f0b4` |
| `clinvar-1767973.json` | 1 900 813 | 2 374 | `f84ff28003df67320784db5dcc0cb2779e4806bc032546e475760dd86c65c67b` |
| `clinvar-1698420.json` | 1 940 000 | 2 651 | `139cd60e6276b6eea041e9b4563c6c3ea0db480aca6c9d81128488f759b1c5d4` |
| `clinvar-1344333.json` | 2 089 905 | 3 054 | `8d0ef36f9e510b0781d2bd4945c4f258d52721fd779cff6ecd390bd15d28352a` |
| `clinvar-3113.json` | 2 511 582 | 2 524 | `b9eb0ef9c716c6c89191803bd418716173ec8f59c7dd967d685dd42da91fce6c` |

| Fiche ClinVar tirée | Rang | Octets | SHA-256 |
| --- | ---: | ---: | --- |
| `clinvar-4825177.json` | 104 902 | 2 180 | `7f8c37d8ce08e963ec304248cd1cb6a32663906c257b7fe84b1400462907503e` |
| `clinvar-4104092.json` | 466 956 | 2 178 | `a88f08d5c1db0f733c62a6342d66588616e8c2033da9a382177b7b743bbe97d0` |
| `clinvar-3432147.json` | 936 213 | 2 653 | `bd98bd03260a4d4f69a4c33e73e6b9b04ee34d19e4e2b4c74ee1e39dede10cbb` |
| `clinvar-3313916.json` | 1 027 150 | 2 167 | `a5163add42479f3be32c095fbbd2a0d4419e8707354adf17b33c43cb5f4b5de7` |
| `clinvar-3162691.json` | 1 153 556 | 2 273 | `e2dd389dbdac87b2976e163a6227d949de454a7dd1ca4c8d7771503054bffd2e` |

#### Annotations des loci tirés, 15 décembre 2026

Récupérées par `python -m src.annotate_locus --annoter`, révision `c566c7d`,
`src/` non modifié. Chaque empreinte a été inscrite au
[manifeste](sources/locus-non-prepare.json) **avant** que la réponse soit lue.
Ensembl 116, point d'entrée par région avec `AlphaMissense=1&mane=1`, sous
CC BY 4.0. Open Targets Platform 26.09, conditions par source selon le
[catalogue](https://platform-docs.opentargets.org/licence). La longueur de
chaque chromosome vient du point d'entrée `/info/assembly/homo_sapiens`
d'Ensembl, et non d'une valeur écrite à la main.

| Locus | Réponse | SHA-256 |
| --- | --- | --- |
| CBL `p.Ser514Ala` | `ensembl-locus-tire-4825177.json` | `e948029b25ee1975778cd180c92d4d458911330324a14e903d004a16a45ca6d7` |
| CBL `p.Ser514Ala` | `opentargets-locus-tire-4825177.json` | `f856ef196ba8f224fc4985fbd55807dd8878ac5a1c6c47e1393b80f6d2d96b49` |
| MARF1 `p.Leu876Val` | `ensembl-locus-tire-4104092.json` | `9c89695680316c05c8b822f842903d0197bcbbbc163435d70ab96186c67fdfc1` |
| MARF1 `p.Leu876Val` | `opentargets-locus-tire-4104092.json` | `053266bf3a8acbbb1a3240d171c239d8a2f586f78e33f2195c69826b8ae53de9` |
| ABI2 `p.Pro434Leu` | `ensembl-locus-tire-3432147.json` | `26c88f11527da18e542e34b80e91d8239dff8ff2992f3f1095296fac5297a5a9` |
| ABI2 `p.Pro434Leu` | `opentargets-locus-tire-3432147.json` | `804777044cf88a936d0b6697a3a3e010285aa3c6ecda74ca686b8914e0b5286e` |
| RFX1 `p.Thr956Ile` | `ensembl-locus-tire-3313916.json`, première réponse, **archive non conservée** | `60fb497f92c8e98c34dd0afb86ef3527e067fa4e1a3eedd7536aaa8890e79f98` |
| RFX1 `p.Thr956Ile` | `ensembl-locus-tire-3313916.json`, réponse employée | `f0dd042047e28b676993c81468a5e68ebc434a2b16af8e67089c31ed2089000f` |
| RFX1 `p.Thr956Ile` | `opentargets-locus-tire-3313916.json` | `786bb701504d2d82cdad1d57eb61843792430b24f3374637753b9972d498693a` |
| SKP2 `p.Ile359Thr` | `ensembl-locus-tire-3162691.json` | `783d5dbb57710564c2b502113d3ecb89d68ee7bdc8e4226186e37071aa930d6e` |
| SKP2 `p.Ile359Thr` | `opentargets-locus-tire-3162691.json` | `cf7df0276122f7f2d1dfd75d53621103ce00a1b1a10815b6b00237281804ada3` |

#### RFX1 : une archive publiée que je ne détiens plus, 15 décembre 2026

Le registre a d'abord publié pour RFX1 la seule empreinte `60fb497f…`, celle de
la réponse VEP inscrite avant lecture, la lecture ayant ensuite montré deux
gènes portant chacun un transcrit MANE Select. Le locus a alors été rapporté
comme non exercé.

Après l'amendement qui tranche ce cas, la récupération de RFX1 a été relancée.
**Elle a retéléchargé sa réponse VEP et écrasé l'archive** : le fichier porte
désormais `f0dd0420…`. L'empreinte `60fb497f…` reste publiée et vérifiable dans
l'historique, mais **plus aucun fichier détenu ici ne lui correspond**.

Rien de faux n'a été publié : `60fb497f…` était bien l'empreinte de la réponse
récupérée à ce moment. Ce qui est perdu est la possibilité de la recontrôler.
Les deux lignes sont donc conservées ci-dessus, la première marquée comme non
conservée, et c'est la seconde qui a servi.

**Cause et correction.** Le garde-fou posé plus tôt dans la journée ne protégeait
que les loci *complets* : RFX1 n'ayant qu'une empreinte sur trois, il a été
traité comme non annoté. Le garde-fou est désormais à l'endroit où
l'engagement est pris — `record_fingerprint` refuse de remplacer une empreinte
déjà inscrite par une autre, quel que soit l'état du reste du locus. Un essai
reproduit ce cas précis.

Une première récupération, le même jour, a été interrompue par des réponses
`HTTP 500` d'Ensembl, puis relancée après correction. Les empreintes
ci-dessus sont celles de la passe unique qui a suivi ; aucune empreinte publiée
n'a été remplacée, le manifeste n'ayant jamais été commité dans un état annoté
avant celle-ci.

## Règles

1. Pas de compte, pas de signature, pas de formulaire d'accès sans accord explicite
   de Marc. Les sources en accès libre uniquement.
2. À la récupération, consigner le SHA-256 brut et vérifier l'empreinte attendue.
   Pour les réponses VEP avec une empreinte normalisée de référence, un écart brut
   est accepté seulement si le SHA-256 du JSON normalisé correspond. L'ordre des
   listes et les valeurs restent contrôlés. Pour ces réponses, le mode de
   vérification retenu est indiqué sur stderr. Un contenu différent doit être
   enregistré et vérifié avant usage. Les sources sans empreinte normalisée restent contrôlées octet pour octet.
3. Les jetons d'accès ne sont jamais écrits dans ce dépôt.

## Vérification de flux locale du 18 décembre 2026

Archives CPython 3.12 pour Windows x64 déjà présentes dans le cache local.
Empreintes des fichiers vérifiées contre les métadonnées PyPI avant installation.
La colonne des licences décrit les métadonnées des paquets. Les notifications
des bibliothèques embarquées restent à examiner avant toute redistribution.

| Paquet | Version | Licence | Date | SHA-256 du fichier wheel |
| --- | --- | --- | --- | --- |
| [SciPy](https://pypi.org/pypi/scipy/1.18.1/json) | 1.18.1 | BSD à trois clauses pour SciPy, notices des composants incluses | 2026-12-18 | `5e4d44984abc0020154ea81b247adeddcc3ac5527b975ff798bd1ba0adc513c2` |
| [NumPy](https://pypi.org/pypi/numpy/2.5.5/json) | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | 2026-12-18 | `919eb420662b0b4ba34889df503f3d5329775b0c1d5f7e5f5af4fba8315b1e30` |
