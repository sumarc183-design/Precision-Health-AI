# Contrôles de développement sur PAH — 21 décembre 2026

## Registre complémentaire avant lecture

| Source | Version | Licence | Date | SHA-256 |
|---|---|---|---|---|
| [Ensembl VEP par région](https://rest.ensembl.org/documentation/info/vep_region_post), GRCh38, `AlphaMissense=1&mane=1` | 116 | CC BY 4.0 | 2026-12-21 | `4fda0a54de1e0f7e67f97051285c69a7d22946a4a5e522fed84e6cce8834c6df` |

Réponse brute dans `data/controle-pah/mane.json`. Entrée synthétique
`12 102840493 . G A . PASS .`. Les sources ClinVar 577, Open Targets PAH
et le VCF synthétique complet figurent au [registre](SOURCES.md).
Le témoin est exclu du tirage de classement. Aucun transcrit prédéclaré.

## Résultat du contrôle

Le [programme](../src/controles_pah.py) vérifie les quatre fichiers et
travaille sur des copies temporaires. Il appelle le parcours générique
`--locus pah --hypothesis complet`. La réponse VEP spécifique à ce contrôle
contient un seul MANE Select pour l’allèle, ENST00000553106 (NM_000277.3).
Le parcours préparé `--pah` fixe le transcrit et ne conviendrait pas pour
vérifier le retrait du marqueur.

| Entrée | Résultat observé | Code |
|---|---|---:|
| Témoin complet | Piste de recherche | 0 |
| Conditions germinales ClinVar retirées | Données insuffisantes, condition non confirmée | 0 |
| Marqueur MANE Select retiré | Données insuffisantes, aucun transcrit MANE Select | 0 |
| Associations Open Targets retirées | Données insuffisantes, aucune association | 0 |

Les trois retraits ont chacun produit le motif attendu, sans piste.
La commande `python -B -m src.controles_pah` permet de vérifier ce résultat.
Le témoin est connu et la condition est déclarée à l’avance. Les trois
retraits sur ce même cas ne sont pas trois observations indépendantes.
La [provenance](RECOUVREMENT-PAH.md) montre un recouvrement bibliographique.
Ces résultats n’alimentent aucun des trois fichiers du passage unique.
