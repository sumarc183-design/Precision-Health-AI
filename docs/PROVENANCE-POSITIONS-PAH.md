# Provenance du classement au 23 décembre 2026

**Passage suspendu.** Retirer la position étudiée ne suffit pas à séparer
les publications sur le témoin de développement PAH. Aucun tirage lu,
aucune mesure de rang, aucun seuil modifié.

## Les deux dossiers à distinguer

- Le [passage généraliste](../src/passage_objectif_b.py) attend un registre
  par couple gène–variant pour UniProt, ClinVar et Open Targets, ainsi que
  le panel négatif et ses sorties. Ces trois fichiers sont absents de
  `data/objectif-b/` au contrôle. Les [règles de provenance](VALIDATION-MOTEURS-1-2.md)
  exigent aussi les organismes primaires. Un contrôle sur PAH ne remplit
  aucune ligne du registre des cas réservés.
- Le [bras D](plans/CONTROLE-CLASSEMENT-METABOLIQUE.md) attend des directions
  par maladie. Les signes de [l’ablation](../src/ablation_signal_capacite.py)
  proviennent de combinaisons fictives. Les capacités simulées pour un gène
  ne fournissent pas les profils des maladies candidates. Aucune source
  indépendante de ces profils n’est établie dans ce parcours.

## Contrôle bibliographique de développement

Le [contrôle](../src/provenance_positions_pah.py) reprend les trois archives
du [registre](SOURCES.md) vérifiées par empreinte avant lecture, P00439
(variants), ClinVar 577 et ELink 577. Lancer depuis la racine
`python -B -m src.provenance_positions_pah` après le découpage du module
[recouvrement PAH](../src/recouvrement_pah.py) qui expose `publications`.

Le [contrôle initial](RECOUVREMENT-PAH.md) trouvait quatre publications
communes à R408W dans UniProt et à ClinVar 577. On écarte ici toutes les
annotations dont l’intervalle contient le résidu 408, soit deux sur 212.
Les 210 restantes citent toutes au moins une publication.

| Publications distinctes des autres positions | Nombre |
| --- | ---: |
| Ensemble après dédoublonnage | 45 |
| Aussi citées par UniProt pour R408W | 9 |
| Aussi reliées à ClinVar 577 | 5 |
| Communes aux trois ensembles | 3 |

Les trois PMID communs sont `18538294`, `22513348` et `8889590`.
Les intersections se chevauchent. ELink établit un lien bibliographique,
sans indiquer si une publication a déterminé la classification. Ce contrôle
ne démontre ni une fuite de réponse ni la contamination de tous les gènes.

**Conséquence.** Ne pas retenir une agrégation des autres variants de PAH
comme preuve indépendante sur ce témoin. Pour chaque future direction,
documenter la source primaire, le passage justifiant le signe, les cohortes
et contributeurs, puis comparer ces références à celles du cas et des
comparateurs. Une intersection vide reste insuffisante. Garder les 178
gènes hors réglage selon le [précontrôle](plans/PRECONTROLE-STRATE-METABOLIQUE.md).
