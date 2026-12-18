# Preuves externes et phénotypes — présélection du 18 décembre 2026

**Décision.** Aucune des pistes examinées ne permet de valider les deux
[capacités simulées](../RESULTAT-FLUX-AVAL-UREE.md) ou de fournir un
phénotype indépendant au classement des variants. La recherche est ciblée,
sans prétention d’exhaustivité. Le jeu scellé reste fermé.

## Moteur 3

La question concerne la capacité maximale d’ASS1 après perte d’OTC et
celle d’ASL après perte d’ASS1. Il faudrait une référence intacte appariée,
le même sens de réaction, une perturbation comparable et un contexte
documenté. Les échanges libres du réseau actuel compliquent cette comparaison.
Un flux observé dans un milieu particulier ne mesure pas à lui seul un maximum.

| Piste examinée | Observation disponible | Décision |
|---|---|---|
| [Lo et coll., 2023](https://pubmed.ncbi.nlm.nih.gov/37146589/), [MaveDB OTC](https://mavedb.org/score-sets/urn%3Amavedb%3A00000112-a-1) | Croissance de levures pour 1 570 substitutions d’OTC humaine | Signal fonctionnel sur OTC. Aucune conversion en activité résiduelle ou capacité d’ASS1. Jeu sous CC BY-NC-SA 4.0, écarté de l’intégration. |
| [Rabinovich et coll., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4655447/) | Redistribution de l’aspartate et synthèse des pyrimidines en contexte de déficit en ASS1 | Hypothèse distincte. Ne fournit pas la capacité maximale d’ASL recherchée. |
| [UniProt ASL](https://www.uniprot.org/uniprotkb/P04424/entry), [ASS1](https://www.uniprot.org/uniprotkb/P00966/entry), [OTC](https://www.uniprot.org/uniprotkb/P00480/entry) | Réactions et substrats | Déjà utilisés pour choisir les observations. Inadmissibles comme validation indépendante. |

Recherche bibliographique ciblée sur PubMed, PMC, MaveDB et MetaboLights
avec les deux paires de gènes, *knockout*, *isotope tracing*, *citrulline*,
*argininosuccinate* et *flux*. Seules les métadonnées MaveDB ont été
archivées pour cette présélection, voir le [registre](../SOURCES.md).

## Moteurs 1 et 2

| Piste | Décision pour l’entrée du cas |
|---|---|
| [Monarch HPOA](https://monarch-initiative.github.io/monarch-ingest/Sources/hpoa/) | Chercher les symptômes via la maladie de référence révélerait la réponse. Une annotation au gène ne distingue pas deux variants. |
| [Phenopacket Store](https://monarch-initiative.github.io/phenopacket-store/) | Cas individuels réels. Exclus sans téléchargement. |
| [IMPC](https://www.mousephenotype.org/help/data-visualization/phenotype-pages/) | Phénotypes expérimentaux murins. Une association au gène ne constitue pas un phénotype observé pour le variant humain. |
| MaveDB OTC | Un score fonctionnel par substitution ne documente pas les symptômes du cas. |

Le [contrôle de présélection](../../src/preselection_preuves.py) traite des
métadonnées déclarées, sans consulter de résultat. Il exige les références
du modèle et du choix des réactions pour le moteur 3, celles d’UniProt,
ClinVar et Open Targets pour le classement. Les publications et organismes
communs ou la provenance incomplète bloquent la présélection. Une absence
de recouvrement déclaré impose encore une revue manuelle des données
primaires, de la licence, des identifiants et des dépendances entre sources.
Les [tests](../../tests/test_preselection_preuves.py) sont fictifs.
Ce contrôle ne modifie aucun rang et ne certifie aucune source réelle.

## Suite proposée

Pour le moteur 3, chercher d’abord un jeu ouvert de lignées non cliniques
avec conditions, témoins et flux mesurés. Si seule une autre grandeur est
disponible, en faire une expérience distincte, figer le modèle, la référence
simple et la mesure avant le calcul, puis réserver des observations inédites.
Conserver les deux résultats actuels en développement. Pour le classement,
laisser la similarité phénotypique désactivée tant que la provenance de
l’observation au variant ne peut pas être établie.
