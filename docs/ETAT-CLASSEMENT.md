# Vérifier les pièces du classement sans lancer le passage

Depuis la racine du dépôt, exécuter `python -B -m src.etat_classement`.
Sans argument, la [commande](../src/etat_classement.py) vérifie la présence
des fichiers sous `data/objectif-b` et du répertoire de réservation.
Elle ne décode aucun fichier sans empreinte attendue.

Le 21 décembre 2026, le répertoire de réservation était absent et les trois
pièces manquaient. Le résultat était « données insuffisantes ».

| Argument | Fichier à contrôler | Rôle |
|---|---|---|
| `--panel` | `panel-abstention.json` | Références fixées avant les essais |
| `--sorties` | `sorties-abstention.json` | Sorties historiques et essais par retrait |
| `--provenance` | `provenance-objectif-b.json` | Publications et organismes pour chaque couple gène–variant |

Utiliser les empreintes SHA-256 enregistrées séparément selon les
[règles du pilote](VALIDATION-MOTEURS-1-2.md). Une empreinte incorrecte
interrompt la commande. Une fausse piste détectée sur les contrôles
prime sur une provenance manquante. Les sorties agrégées ne contiennent
ni les variants ni les réponses attendues.

Une revue manuelle reste nécessaire même si tous les contrôles passent.
Le seuil de 30 couples déclarés est un minimum pour envisager cette revue.
Le nombre de gènes distincts, la couverture effective du tirage et le
nombre de cas mesurables ne se déduisent pas de ce seul compte.
Cette commande ne lit pas le tirage, ne réserve aucun passage, ne fait
aucune requête et ne rend jamais de verdict de gain.
