# Provenance des expériences fonctionnelles de développement

## Périmètre du 24 décembre 2026

Comparer les trois fiches [MaveDB](EXTENSION-FONCTION.md) aux archives
ClinVar et Open Targets des deux gènes historiques CBL et KCNQ1.
Les deux positions historiques restent exclues de la mesure fonctionnelle.
Cette revue de métadonnées ne relance aucun ancien cas et n'utilise ni
les scores fonctionnels ni les cas réservés. Elle porte sur la traçabilité
des sources disponibles. Aucun calcul de performance.

## Sources complémentaires

[NCBI ELink](https://www.ncbi.nlm.nih.gov/books/NBK25499/), JSON 0.3,
instantanés du 24 décembre 2026. [Politique de réutilisation NCBI](https://www.ncbi.nlm.nih.gov/home/about/policies/).
Périmètre limité aux identifiants et liens bibliographiques publics.
Empreintes SHA-256 des octets locaux avant décodage sous
`data/extension-fonction/`, hors Git.

| Source | Fichier | SHA-256 |
|---|---|---|
| [ClinVar 4825177 vers PubMed](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=clinvar&db=pubmed&id=4825177&retmode=json) | `elink-4825177.json` | `39dfb5c86b8e9a3f7079dee2b113f2632bddb41f20a4aa74fe2a8185627c195e` |
| [ClinVar 3113 vers PubMed](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=clinvar&db=pubmed&id=3113&retmode=json) | `elink-3113.json` | `8a82f1b2f44aa16576e2c61ba139a2366c3f32ebeb777be3dd1eff4a9aa302b5` |

Les autres empreintes proviennent du [manifeste historique](sources/locus-non-prepare.json)
et du registre des trois jeux. Distinguer une source non couverte d'une
intersection vide. Exiger un même référentiel pour comparer deux identifiants.

[UniProtKB](https://www.uniprot.org/help/license), version 2026_04,
CC BY 4.0, 24 décembre 2026, même répertoire. Champs accession et variants
uniquement. Le contrôle utilise les identifiants de publications et distingue
les citations au niveau du gène de celles de la substitution historique.

| Source | Fichier | SHA-256 |
|---|---|---|
| [CBL](https://rest.uniprot.org/uniprotkb/P22681.json?fields=accession,ft_variant) | `P22681.json` | `41d06bf56a4a0410f5cd18efb2dd28200fb191ba94ae52c26d6f42898724bfae` |
| [KCNQ1](https://rest.uniprot.org/uniprotkb/P51787.json?fields=accession,ft_variant) | `P51787.json` | `a9d20297c246e36871df229eda78329eb3e4707e29fa6c80057af69dc59d33c2` |

## Résultat de développement

**Indépendance non établie.** Pour KCNQ1, les jeux MaveDB 1319 et 1320
partagent leur publication principale ([PMID 42899351](https://pubmed.ncbi.nlm.nih.gov/42899351/),
même DOI) et un identifiant ORCID de contributeur. Compter une publication
et deux jeux. Le contributeur renseigné par MaveDB peut être un déposant.
Son identifiant ne tient pas lieu de preuve de cohorte ou d'organisme primaire.

| Contrôle bibliographique | CBL | KCNQ1 |
|---|---:|---:|
| PMID distincts cités pour les variants du gène dans UniProt | 3 | 47 |
| Annotations UniProt de la substitution historique exacte | 0 | 1 |
| PMID liés à la fiche ClinVar par ELink | 0 | 12 |
| PMID communs à la substitution UniProt et à ClinVar | Indéterminé | 1 |
| PMID primaire MaveDB retrouvé dans les citations UniProt du gène | Indéterminé | 0 |
| PMID primaire MaveDB retrouvé dans ELink | Indéterminé | 0 |

KCNQ1 présente un recoupement entre la référence et le comparateur.
[VAR_001518](https://www.uniprot.org/uniprotkb/P51787/entry) cite le
[PMID 9323054](https://pubmed.ncbi.nlm.nih.gov/9323054/), également relié
à ClinVar 3113. Ce lien ne précise pas le rôle de l'article dans la
classification. Le PMID primaire des expériences MaveDB est différent.
L'absence de correspondance directe ne permet pas d'exclure une autre
version de la publication, une reprise indirecte ou des cohortes communes.

Pour CBL, la référence MaveDB est une prépublication bioRxiv. La fiche du
jeu ne fournit aucun PMID primaire ni identifiant ORCID de contributeur.
ELink ne renvoie aucun lien PubMed pour ClinVar 4825177. Impossible de
déduire une indépendance de ces lacunes.

Les deux archives Open Targets contiennent chacune trois associations
avec scores par source. Elles ne donnent pas les publications, les
organismes primaires ni les cohortes nécessaires pour ce rapprochement.
Il reste à obtenir ces éléments au niveau de chaque preuve. Les témoins
sont hors tirage et ne remplissent aucune ligne de son registre.

Reproduction hors réseau avec `python -B -m src.provenance_fonction`.
Le [module](../src/provenance_fonction.py) ne publie aucun identifiant
de personne. Les [tests](../tests/test_provenance_fonction.py) portent
sur les contrôles d'identité, les données manquantes et les recoupements.
