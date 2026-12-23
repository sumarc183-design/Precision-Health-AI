# Mesures fonctionnelles et voies biologiques sur HBB et PAH

Présélection de développement du 23 décembre 2026. Aucune entrée issue
du tirage. Les requêtes portent exclusivement sur les symboles des deux
gènes déjà désignés. Les deux questions sont fixées avant lecture.

1. MaveDB signale-t-elle une expérience publiée pour ces gènes ? Une
   expérience candidate doit ensuite couvrir la substitution exacte, avoir
   une licence compatible et des références indépendantes. La présence
   du gène seule ne suffit pas.
2. Parmi les 20 candidates de chaque gène, combien ont déjà une contribution
   Reactome strictement positive dans Open Targets ? Comparer aussi les
   contributions UniProt et EVA, sans modifier l’ordre des candidates.

## Registre

[API MaveDB v1](https://api.mavedb.org/docs), schéma 0.1.0, métadonnées
publiques uniquement. [Licence par jeu](https://www.mavedb.org/docs/mavedb/submitting-data/metadata-guide.html).
Aucune licence globale présumée. Aucun score téléchargé ni redistribué.
Empreintes des réponses brutes locales sous `data/controle-fonction/`.

- [HBB](https://api.mavedb.org/api/v1/genes/HBB?limit=100&offset=0) le 2026-12-23, SHA-256 `3d40311836611f3e39682c47875978afc1e429f10ef78d094e508e3fcb2c36c2`
- [PAH](https://api.mavedb.org/api/v1/genes/PAH?limit=100&offset=0) le 2026-12-23, SHA-256 `52d0d956d9caf0b8cd12316f6b80897204214e7672fba460504c3c90dec76e96`

Les deux réponses Open Targets 26.09 sont déjà inscrites au
[registre des candidates](SOURCES-CANDIDATES-OT.md). La
[documentation des preuves](https://platform-docs.opentargets.org/evidence)
décrit la contribution de Reactome aux associations gène–maladie.
Le relevé utilise seulement les scores par source de ces réponses.

Contrôle bibliographique complémentaire sur PAH. [Notice PubMed 19036622](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=19036622&retmode=json&version=2.0),
ESummary 2.0, [conditions NCBI](https://www.ncbi.nlm.nih.gov/home/about/policies/),
2026-12-23, SHA-256 `7b34ba25a17efcb809a180b891aab6be042e491d0bbea31675c9fc19015d471c`. Seul l’identifiant bibliographique
est comparé aux listes [UniProt et ClinVar](RECOUVREMENT-PAH.md).
Aucune valeur expérimentale extraite.

## Résultats

| Gène | Jeux publiés renvoyés par MaveDB | Candidates avec score Reactome positif | Rang Open Targets |
| --- | ---: | ---: | --- |
| HBB | 0 | 0 sur 20 | Sans objet |
| PAH | 0 | 1 sur 20 | 1 |

La seule association Reactome positive présente aussi des scores positifs
UniProt et EVA. Le classement initial la place déjà en tête. Réutiliser
cette contribution ne constituerait pas une confirmation indépendante.
Les autres lignes ne prouvent pas l’absence de voie biologique. Un résultat
vide du catalogue ne permet pas non plus de conclure à l’absence d’expérience.

L’[étude fonctionnelle sur PAH](https://pubmed.ncbi.nlm.nih.gov/19036622/)
mentionne R408W. Son PMID est présent dans les renvois ELink de ClinVar 577
et absent des dix références UniProt de VAR_001035. Ce lien ne démontre
pas que la classification repose sur cet article. Il empêche cependant
de présumer son indépendance. Le résumé regroupe plusieurs substitutions,
donc aucune valeur du groupe n’est attribuée à R408W.

**Décision de développement.** Aucun de ces éléments ne permet d’ajouter
un signal indépendant au classement des deux témoins. Ne modifier aucun
rang. Une mesure fonctionnelle unique pour un variant ne départage pas
les maladies candidates sans profils comparables établis séparément.

Rejeu hors ligne avec `python -B -m src.fonction_voies`. Une réponse
incomplète déclenche une abstention. Une empreinte incorrecte interrompt
la lecture. Aucune donnée du tirage n’intervient.
