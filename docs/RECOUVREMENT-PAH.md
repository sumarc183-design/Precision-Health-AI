# PAH — contrôle de provenance du 21 décembre 2026

**Quatre publications communes** au variant UniProt et à l’entrée ClinVar.
PAH est un témoin de développement déjà étudié, exclu du tirage de classement.
Le [contrôle](../src/recouvrement_pah.py) n’utilise aucun des 120 cas.

| Source | Périmètre du relevé | Résultat |
|---|---|---|
| [UniProt P00439](https://www.uniprot.org/uniprotkb/P00439/entry) | Éléments de preuve PubMed de VAR_001035, R408W | 10 identifiants distincts |
| [ClinVar 577](https://www.ncbi.nlm.nih.gov/clinvar/variation/577/) | Liens ClinVar vers PubMed fournis par NCBI ELink | 67 identifiants distincts |
| [Open Targets](https://platform.opentargets.org/target/ENSG00000171759/associations) | Association PAH–MONDO_0009861 | Contributions positives de `uniprot_variants` et `uniprot_literature` |

Les identifiants communs sont [1355066](https://pubmed.ncbi.nlm.nih.gov/1355066/),
[18538294](https://pubmed.ncbi.nlm.nih.gov/18538294/),
[22513348](https://pubmed.ncbi.nlm.nih.gov/22513348/) et
[8889590](https://pubmed.ncbi.nlm.nih.gov/8889590/). Le contrôle exclut
la substitution R408Q située au même résidu. ClinVar désigne explicitement
`P00439#VAR_001035` et `rs5030858`.

ELink recense des références liées à l’entrée. Il ne prouve pas que chaque
publication a servi à la classification. Le score Open Targets est agrégé
au niveau gène–maladie. Il ne désigne pas le variant ayant contribué au
score. Les organismes primaires et les publications sous-jacentes à ce
score restent à établir. La provenance demeure incomplète sur les trois
sources. Même une intersection vide n’aurait pas établi leur indépendance.

Les deux réponses de décembre du [registre](SOURCES.md) sont complétées
par les instantanés UniProt et ELink du 21 décembre. Les placer sous
`data/controle-pah/P00439.json` et `data/controle-pah/elink-577.json`.
La commande `python -B -m src.recouvrement_pah` vérifie les quatre
empreintes avant analyse. Elle ne modifie aucun registre d’évaluation.
