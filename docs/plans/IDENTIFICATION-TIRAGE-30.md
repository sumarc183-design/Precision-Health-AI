# Plan — les quatre ordres candidats reproduisent-ils les deux chiffres du §13 ?

Plan fixé et commité le 29 décembre 2026, **avant tout calcul**. Il ne réserve ni
ne libère aucun gène, n'ouvre aucun des 120 cas réservés et ne produit aucun rang.

## La question

La [section 13](PROTOCOLE-MOTEUR-1-VERS-3.md) rapporte un tirage historique :
« sur trente gènes tirés au sort parmi les 2 859 avec la graine 42, **douze**
perdent au moins un métabolite, l'un d'eux **jusqu'à 97** ». La liste brute de ces
trente gènes est introuvable, et le contrôle de sensibilité du tirage, tenu hors Git,
établit que quatre ordres d'identifiants plausibles donnent 119 gènes distincts,
aucun commun aux quatre.

Cet audit s'est volontairement arrêté avant tout calcul de perte. Les deux chiffres
du §13 n'ont donc jamais été confrontés aux quatre ordres. C'est ce que fait ce
contrôle, et rien d'autre.

## Le critère, fixé avant de calculer

Pour chaque ordre, on calcule sur ses trente gènes :

1. le nombre de gènes dont la coupure rend au moins un métabolite inatteignable ;
2. le maximum de métabolites perdus par un seul gène.

| Issue | Lecture retenue |
|---|---|
| Un seul ordre donne exactement 12 et 97 | Ordre **compatible**. Indice, pas preuve. |
| Plusieurs ordres donnent 12 et 97 | **Indéterminé** : les chiffres ne départagent pas. |
| Aucun ordre ne donne 12 et 97 | Le tirage historique **n'est pas** parmi ces quatre ordres. |

Les deux nombres doivent concorder **tous les deux**. Une concordance sur un seul
ne vaut rien et ne sera pas présentée comme un demi-succès. Aucun seuil ne sera
assoupli après lecture, aucun cinquième ordre ne sera ajouté après coup pour
rattraper un échec : un ordre supplémentaire relancerait ce plan à zéro.

## Ce qui est publié, et ce qui ne l'est pas

**Seuls les deux nombres agrégés par ordre sont publiés.** Les pertes gène par
gène ne sont ni affichées, ni écrites, ni conservées — le programme les agrège
sans les rendre.

C'est la condition pour que ce contrôle ne contredise pas la
[décision du 29 décembre](../FAISABILITE-CLINGEN-TEMPOREL.md) : un cas reste
admissible seulement si ses pertes n'ont pas servi à le sélectionner. Un comptage
agrégé ne sélectionne aucun gène. Publier les pertes individuelles des 119 gènes
exposerait en revanche les 89 qui ne figuraient pas dans les trente historiques, et
les disqualifierait sans raison.

## Ce que le résultat établira, et ce qu'il n'établira pas

- Un ordre compatible rend la liste historique **plausible**, ce qui permettrait
  de retrouver quels gènes ont été exposés et donc d'en exclure proprement.
- Il ne l'authentifie pas. L'audit du tirage le dit déjà : « une concordance avec
  les deux chiffres du §13 ne suffirait pas à authentifier les identités ».
  D'autres ordres restent possibles, et deux listes différentes peuvent donner les
  mêmes deux nombres.
- Aucune issue n'autorise un passage sur les cas réservés, ni ne lève la
  suspension des 178 gènes. Elle informe cette décision, elle ne la prend pas.
- Aucune issue ne mesure un gain de classement ni une valeur ajoutée.

## Reproduction

Depuis la racine, `python -B -m src.identification_tirage_30`, Python 3.12,
bibliothèque standard seule. Les deux sources sont celles déjà inscrites au
[registre](../SOURCES.md), Human-GEM v2.2.0 sous CC BY 4.0, vérifiées par leur
empreinte avant tout décodage :

| Fichier | SHA-256 |
|---|---|
| `data/audit-graphe/Human-GEM.yml` | `f93cab9335f919fb6a9125392191f558706eca4cbe44403508db94f8dde0a495` |
| `data/audit-graphe/genes.tsv` | `fef873bc00b86b254ee3ecd72270c52be7f2e5ba4dc8b8e2ce44f40462be74ab` |

Les quatre ordres sont repris sans modification de
[`src/audit_controle_graphe.py`](../../src/audit_controle_graphe.py) : tri des
identifiants Ensembl, première apparition dans les règles, ordre de la table des
gènes, tri par symbole. La population reste 2 859 et la graine 42.

Le réseau intact et la perte par coupure sont ceux de
[`src/moteur3_reference_graphe.py`](../../src/moteur3_reference_graphe.py), déjà
utilisés par la référence de la section 6. Toutes les réactions associées au gène
sont coupées ensemble, comme pour les deux réactions de G6PD au §13. Un métabolite
déjà inatteignable sur le réseau intact n'est pas compté comme une perte.
