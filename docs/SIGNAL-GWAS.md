# Signal par allèle hors ClinVar, développement du 23 décembre 2026

Règle écrite avant lecture des réponses, limitée aux deux témoins connus.
Le passage unique et le protocole principal restent inchangés.

Interroger le catalogue par rsID seul. Conserver les associations simples
avec allèle d’effet A explicite sur le rsID exact et publication identifiable.
Exclure les interactions et haplotypes multiples. Ne pas résoudre les allèles
inconnus, les changements de brin ou les synonymes par déduction. Utiliser
les identifiants de traits directement associés après normalisation du
séparateur, sans expansion ni recherche par nom. Conserver les 20 candidates
Open Targets dans leur ensemble. Placer les correspondances en tête et
préserver l’ordre initial dans chaque groupe. Aucune entrée ClinVar.

Mesure descriptive prévue par témoin, rang initial moins rang après ajout.
Si la réponse est incomplète ou sans correspondance exploitable, restituer
« données insuffisantes » et conserver le rang initial à part. Aucun réglage
du seuil, aucun choix de témoin après lecture. La réponse attendue ne sert
qu’après le classement.

## Registre

[NHGRI-EBI GWAS Catalog](https://www.ebi.ac.uk/gwas/docs/programmatic-access/rest-api/),
API v2.0, associations publiées sous les [conditions des services EMBL-EBI](https://www.ebi.ac.uk/gwas/docs/faq/).
Aucune statistique individuelle ni fichier de statistiques complètes.
Les instantanés sont identifiés par date et SHA-256, hors Git sous
`data/controle-gwas/`. Les [candidates](SOURCES-CANDIDATES-OT.md) sont
les deux listes déjà archivées. Les requêtes commencent à page=0 avec size=100 et suivent la pagination annoncée.

- [rs5030858](https://www.ebi.ac.uk/gwas/rest/api/v2/associations?rs_id=rs5030858&page=0&size=100) le 2026-12-23, SHA-256 `6f0500d7e7e736512faf877885359823598839abbfaddf0d463578205cc9a654`
- [rs334](https://www.ebi.ac.uk/gwas/rest/api/v2/associations?rs_id=rs334&page=0&size=100) le 2026-12-23, SHA-256 `105785ba16518311ed4a703619d7e9a1b555d8c3cf044c31419c15919547654e`
- [rs334 page suivante](https://www.ebi.ac.uk/gwas/rest/api/v2/associations?rs_id=rs334&page=1&size=100) le 2026-12-23, SHA-256 `79ddf8e834355ea18ba47525039c1b1dd24b3f9b7c16d9cbf5c6a3a5bd100ed7`

## Résultats de développement

| Témoin | Associations | Retenues | Traits distincts | Correspondances sur 20 | Rang initial | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| HBB | 134 | 15 | 10 | 0 | 2 | Non mesurable |
| PAH | 1 | 0 | 0 | 0 | 1 | Non mesurable |

HBB exige deux pages. L’unique association PAH déclare G comme allèle
d’effet. Elle ne satisfait pas le filtre A. Il s’agit d’une convention
restrictive du contrôle, qui peut écarter des associations pertinentes.
Dans les deux cas, la sortie est « données insuffisantes ». Une abstention
ne reçoit ni rang final ni gain nul. Le cas fictif positif vérifie seulement
que la règle peut promouvoir une candidate sans mention ClinVar.

La requête ne dépend pas du nom de la maladie attendue. Les publications
et cohortes peuvent néanmoins recouper les preuves utilisées par Open
Targets ou UniProt. L’indépendance scientifique n’est pas établie.
Même une association retrouvée serait une restitution de connaissance
publiée. Ne pas intégrer ce comparateur au passage scellé.

Rejeu local avec `python -B -m src.signal_gwas`. Les fichiers bruts restent
hors Git. Un nouveau relevé nécessiterait de nouvelles empreintes.
