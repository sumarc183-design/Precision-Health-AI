# Extension fonctionnelle du développement, 23 décembre 2026

## Sélection fixée avant interrogation des jeux

Partir des symboles explicitement exclus du tirage par le manifeste
historique, sauf HBB et PAH, et des sept comparateurs indiqués comme
hors test au [précontrôle](plans/PRECONTROLE-STRATE-METABOLIQUE.md).
Ces gènes sont destinés au développement et ne fourniront pas de preuve
indépendante de performance. Ne relancer aucun ancien cas et ne lire ni
le tirage ni les réponses attendues.

Croiser les symboles exacts avec l’index public MaveDB. Examiner les jeux
à cible unique par symbole puis par URN croissants, au plus trois par gène.
Exiger une expérience fonctionnelle humaine ou sur protéine humaine, un
jeu public sous CC0 ou CC BY sans restriction additionnelle, une publication
et une cible identifiée. Exclure les données de patients, les prédictions,
les méta-analyses et les jeux de calibration clinique. Conserver les refus.
Ne choisir ni variant ni gène sur la valeur des scores.

Le premier contrôle porte sur l’existence de mesures par substitution,
hors des anciennes positions. Ne pas convertir de score en activité résiduelle
et ne pas modifier le classement. Tout fichier de scores supérieur à 2 Mo
reste exclu de ce relevé léger.

## Registre

[API MaveDB v1](https://api.mavedb.org/docs), schéma 0.1.0, métadonnées
publiques. [Licences propres aux jeux](https://www.mavedb.org/docs/mavedb/submitting-data/metadata-guide.html).
Les empreintes SHA-256 portent sur les réponses brutes locales sous
`data/extension-fonction/`. Aucun fichier de données sous Git.

- [Index](https://api.mavedb.org/api/v1/score-sets/mapped-genes) le 2026-12-23, `74e202c14a83c0995dcbc17a79ad65d99459821b1e2563d81d6e1219b2ef9425`

L’index ne renvoie que sept entrées au total. Avant de conclure sur la
couverture, vérifier chaque symbole de la même liste par la fiche de gène.
Conserver uniquement les jeux confirmés par leur fiche détaillée.

- [ABI2](https://api.mavedb.org/api/v1/genes/ABI2?limit=100&offset=0) le 2026-12-23, `92f58a04d7f5c8894ff242b42f3c2daeeb494c8b888594503fcfb0a9acf22aa7`
- [ARRB2](https://api.mavedb.org/api/v1/genes/ARRB2?limit=100&offset=0) le 2026-12-23, `e4e7c06c8e6d1cf52d285d79c60f05f815e5ad6d27a4d7722575348b0c6497e0`
- [C1GALT1C1](https://api.mavedb.org/api/v1/genes/C1GALT1C1?limit=100&offset=0) le 2026-12-23, `7ddcc5a54c843023b33b17d77939afe86f0a80289e2aee1337f839e8d1bffddf`
- [CBL](https://api.mavedb.org/api/v1/genes/CBL?limit=100&offset=0) le 2026-12-23, `e7393bb5c2c03ccef52ee91e4bb01b441ced40ae28b34cfc8796d2fe2fd3076e`
- [CHST14](https://api.mavedb.org/api/v1/genes/CHST14?limit=100&offset=0) le 2026-12-23, `a121f9ebe89d85726ae5df711cbdfa48105e1c60e7fde77088bc707a063b685f`
- [COQ2](https://api.mavedb.org/api/v1/genes/COQ2?limit=100&offset=0) le 2026-12-23, `c3e615262ce1fdcfa244a368c97c1a012766be92b2ead61d7160abdf1529afa8`
- [FA2H](https://api.mavedb.org/api/v1/genes/FA2H?limit=100&offset=0) le 2026-12-23, `dbec554b62d3a1073ff1852d40e58e9854ab7278a851d8345acd674c93e7773e`
- [GLE1](https://api.mavedb.org/api/v1/genes/GLE1?limit=100&offset=0) le 2026-12-23, `340dc10f83ca842d021ee2764753582d6bd86a5c2b9322f5202e7e7d8b097bd8`
- [GUCY2C](https://api.mavedb.org/api/v1/genes/GUCY2C?limit=100&offset=0) le 2026-12-23, `0a062621ca3501cee811d2d28e6dfd885fbeed588b7bc8861958c373f92155d3`
- [HDAC5](https://api.mavedb.org/api/v1/genes/HDAC5?limit=100&offset=0) le 2026-12-23, `c83c13bb4415299742cadc09e3c15e25168b8aeb1c12720fc78d43f8d1f00ce9`
- [HOXA2](https://api.mavedb.org/api/v1/genes/HOXA2?limit=100&offset=0) le 2026-12-23, `ebc5cd91cf40120af4acabe230971f1755f08a84a08f23654e517611600b3fa7`
- [HPDL](https://api.mavedb.org/api/v1/genes/HPDL?limit=100&offset=0) le 2026-12-23, `0d322054f288cff9231871f1d6d965441497fc0f54a4c47f13e2eb43977ecd16`
- [KCNQ1](https://api.mavedb.org/api/v1/genes/KCNQ1?limit=100&offset=0) le 2026-12-23, `ed04074582df25d8a50b486669d067983c6884b18f9ee7a66a61f4214d0b9615`
- [KLK5](https://api.mavedb.org/api/v1/genes/KLK5?limit=100&offset=0) le 2026-12-23, `9cd5de4639846c67441b944de9581eb10095d6c9e39d73acc4a97ea61183c59c`
- [MARF1](https://api.mavedb.org/api/v1/genes/MARF1?limit=100&offset=0) le 2026-12-23, `5e04ae38f8fa4883f429cb49c6eb96f1fd816a481829d3c503867ff003fa61e5`
- [PRPS1](https://api.mavedb.org/api/v1/genes/PRPS1?limit=100&offset=0) le 2026-12-23, `2545c78408f1bc65b9fc7e7636d30fff9ee855a1e1924ca77fc4737afdd054b3`
- [RBBP5](https://api.mavedb.org/api/v1/genes/RBBP5?limit=100&offset=0) le 2026-12-23, `64271d9168a61c82b819d52b295b182a8073a4baf62fefdf98f1ab429fba3dc3`
- [RFX1](https://api.mavedb.org/api/v1/genes/RFX1?limit=100&offset=0) le 2026-12-23, `b57e5ad4785f87fc1c567dbdc6f3e30317a3465309621e1a012eedab4b637c4a`
- [SKP2](https://api.mavedb.org/api/v1/genes/SKP2?limit=100&offset=0) le 2026-12-23, `7f7910573882ef8fcc4d500315cdffc92e4f7c546f5a13e3707f66271778b2f8`
- [SLC39A14](https://api.mavedb.org/api/v1/genes/SLC39A14?limit=100&offset=0) le 2026-12-23, `4561f2ed493b81127cde3fd1be07565221c6824988d51d156357c3aa8bd2b354`
- [SNCAIP](https://api.mavedb.org/api/v1/genes/SNCAIP?limit=100&offset=0) le 2026-12-23, `62ef6f281d9f602767718b1d9461426b9ee57241dfec3da1f5af70ff04b0c1eb`
- [SPR](https://api.mavedb.org/api/v1/genes/SPR?limit=100&offset=0) le 2026-12-23, `444d1ee97dd2a1cd768cd6bc795e29a464c513bf923d02c2a0f5ff6b0f8c3e6b`
- [00000716-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000716-a-1) le 2026-12-23, `19cce16a4069d22275cf8d76cf490df9e114393d9ca19ee3984326248c0808fd`
- [00000094-a-15](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000094-a-15) le 2026-12-23, `5111a5e0338a57a78f0fd91da7ad524bce0a955a3253babe5e1006fb10e930a9`
- [00001319-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00001319-a-1) le 2026-12-23, `e71348fd4acac2445f23f384114130bb6c532fb79aed1303eec04ecb9c3aa958`
- [00001320-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00001320-a-1) le 2026-12-23, `f4ea33ff56bbbd802459ba2338c890d62a05fd534062a07bf2a0ed3f4032d296`
- [Scores 00000716-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000716-a-1/scores), version du 2026-12-17, CC0 1.0, le 2026-12-23, `1f237b434a8a0b514798e77bf3f64ad500c296aa1dd133995b89f1e87a5677ec`
- [Scores 00001319-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00001319-a-1/scores), version du 2026-12-22, CC0 1.0, le 2026-12-23, `1bf31a1c40f4703f38ab65087530e1b3fa355f44ae7fd11ef523c7716d91822d`
- [Scores 00001320-a-1](https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00001320-a-1/scores), version du 2026-12-10, CC0 1.0, le 2026-12-23, `0c22cfcce0fa7283fda5005d732acff86409beeedd2af48865819c34eccc0790`

## Bilan hors classement

Les 22 fiches renvoient six jeux pour deux gènes. L’index général ne
contenait aucun des deux symboles. Les vingt autres fiches vides ne
permettent pas d’exclure des mesures disponibles ailleurs.

| Cible | Jeu | Substitutions avec score fini |
| --- | --- | ---: |
| CBL, stabilité du domaine | [716](https://www.mavedb.org/score-sets/urn:mavedb:00000716-a-1) | 850 |
| KCNQ1, fonction avec coexpression | [1319](https://www.mavedb.org/score-sets/urn:mavedb:00001319-a-1) | 11 464 |
| KCNQ1, fonction du variant seul | [1320](https://www.mavedb.org/score-sets/urn:mavedb:00001320-a-1) | 10 951 |

Le jeu 94-a-15 n’a pas de publication primaire dans la fiche du jeu.
Les deux jeux suivants d’abondance de surface restent hors du plafond de
trois fiches KCNQ1. La référence primaire CBL est une
[prépublication](https://doi.org/10.1101/2024.04.26.591310).
Les deux jeux KCNQ1 renvoient au [même article](https://pubmed.ncbi.nlm.nih.gov/42899351/).
Ils partagent 10 630 substitutions, sans présumer l’équivalence des échelles.

Le [relevé](../src/extension_fonction.py) contrôle les empreintes, la cible,
la licence et le résidu de référence. Il exclut les positions historiques
514 de CBL et 178 de KCNQ1. Le domaine CBL utilise le décalage UniProt
de 853 de sa fiche. KCNQ1 utilise les coordonnées de la cible de 676 résidus,
avec alanine en position 178. La comparaison porte sur les substitutions
protéiques simples, sans égalités, arrêts ni scores absents ou non finis.

Après dédoublonnage par gène, position et substitution, CBL couvre 850
substitutions sur 46 positions et KCNQ1 en couvre 11 785 sur 664 positions.
Ces 12 635 observations distinctes concernent deux gènes. Ce ne sont pas
12 635 cas indépendants pour la mesure de classement.

Rejeu local avec `python -B -m src.extension_fonction`. La comparaison
des cohortes, des références et des contributeurs avec les sources de
classement reste à faire. Une mesure fonctionnelle ne désigne pas à elle
seule la maladie attendue. Aucune fusion avec le classement à ce stade.
