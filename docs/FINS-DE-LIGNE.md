# Fins de ligne et empreinte du manifeste des loci

## Pourquoi cette note

Jusqu'au 26 décembre 2026, la suite de tests réussissait sur le poste de développement
et échouait dans un clone neuf du même commit. Un état Git propre ne garantissait donc
pas que le programme vérifiait les mêmes octets. Cette note fixe le contrat et conserve
la trace des deux représentations.

## Le constat

`.gitattributes` impose `* text=auto eol=lf`. Sept fichiers suivis étaient néanmoins
présents en CRLF dans la copie de travail et en LF dans Git :

| Fichier |
|---|
| `docs/RESULTAT-FLUX-AVAL-UREE.md` |
| `docs/RESULTAT-INTEGRATION-FLUX.md` |
| `docs/REVUE-TECHNOLOGIES.md` |
| `docs/plans/DECISION-18-DECEMBRE-2026.md` |
| `docs/sources/locus-non-prepare.json` |
| `src/moteur3_etalonnage.py` |
| `tests/test_fusion_preuves.py` |

Un seul de ces fichiers est vérifié par une empreinte : `docs/sources/locus-non-prepare.json`.
Ses 369 lignes donnaient 14 468 octets dans la copie de travail et 14 099 octets dans le
commit. `src/barriere_abstention.py` et `src/precontrole_metabolique.py` attendaient
l'empreinte de la copie CRLF.

| Représentation | Taille | SHA-256 |
|---|---:|---|
| Octets du dépôt, LF | 14 099 | `9eb8a1a05c6ace95781a93a1c38d2eccdeb812405252860be6615a020778b1ef` |
| Copie de travail historique, CRLF | 14 468 | `fe7508daf9deed3c3852ee3fd153e2c6e67f0b8caca9005f68b78a6688e98bbc` |

Les deux contenus sont identiques après conversion des seules fins de ligne. L'égalité
est vérifiée par `tests/test_manifeste_locus.py`, qui reconstruit la représentation CRLF
depuis les octets du dépôt, compare les documents décodés et retrouve l'empreinte
historique ci-dessus.

## Effet mesuré

Mesures faites sur un clone jetable de `98d4a65`, puis sur ce même clone après y avoir
reporté le correctif et commité localement, enfin sur une copie de ce clone privée de son
dossier `.git`. Les chiffres « après » seront à confirmer sur le commit réel.

| Environnement | Avant | Après |
|---|---|---|
| Clone Git neuf de la révision | 627 tests, 28 erreurs | 634 tests, aucune erreur |
| Copie sans métadonnées Git | 29 erreurs et un test ignoré | 634 tests, 3 ignorés, aucune erreur |

Les sept tests supplémentaires sont les six contrôles du manifeste et le contrôle
d'intégration de la révision Git.

Les 28 erreurs provenaient toutes de la même cause, `ValueError: Le manifeste des
contrôles historiques a changé.` La vingt-neuvième, propre à l'archive, venait de
`tests/test_aval_uree.py`, qui appelait réellement `git rev-parse HEAD`.

## Le contrat retenu

1. Les octets **LF du dépôt** font foi. Ce sont les seuls qu'un clone neuf ou une
   archive produise, donc les seuls qu'un tiers puisse reproduire.
2. L'empreinte est définie **une seule fois**, dans `src/manifeste_locus.py`.
   `src/barriere_abstention.py` et `src/precontrole_metabolique.py` l'importent et ne
   recopient plus de valeur littérale.
3. L'empreinte de la copie CRLF est conservée comme preuve d'origine, dans la note et
   dans le module. Elle n'est **jamais** acceptée par une vérification d'intégrité.
4. Une altération réelle du contenu reste refusée. Ce point est testé, de même que le
   refus de la représentation CRLF.
5. Aucune empreinte n'est remplacée sur simple constat d'échec d'un test. Tout
   changement d'empreinte suppose d'établir d'abord d'où vient la différence d'octets.

## Contrôles qui supposent Git

Ces contrôles lisent l'inventaire ou l'historique du dépôt. Ils sont ignorés, et non
échoués, hors d'un dépôt Git.

| Contrôle | Ce qu'il suppose |
|---|---|
| `tests/test_liens_documentation.py` | `git ls-files` pour l'inventaire des fichiers suivis |
| `tests/test_manifeste_locus.py` | `git ls-files --eol` pour comparer index et copie de travail |
| `tests/test_aval_uree.py`, contrôle d'intégration | `git rev-parse HEAD` pour la révision |

Le contrôle unitaire du refus d'une source altérée n'appelle plus Git : il utilise une
révision fictive.

## Vérification à refaire après tout changement d'empreinte

- Suite complète depuis **deux clones neufs**, Windows et Linux.
- Suite complète depuis une **archive** sans métadonnées Git.
- Contrôle qu'une altération du contenu est toujours refusée.
- `git ls-files --eol` ne doit plus signaler aucun écart entre index et copie de travail.
