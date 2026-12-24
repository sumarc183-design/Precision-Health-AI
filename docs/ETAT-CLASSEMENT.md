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

## Vérification des retraits sur données fictives, 24 décembre 2026

Le [générateur de contrôles](../src/controles_pah.py) accepte maintenant
un autre identifiant ClinVar que celui de PAH. Sur un témoin fictif,
il exécute la commande complète dans quatre répertoires isolés. Le témoin
intact doit produire une piste. Les trois autres essais retirent chacun
une preuve et doivent s'abstenir pour le motif prévu.

Chaque exécution conserve dans son résultat les empreintes des trois
réponses utilisées. Si une ligne de référence comporte ces empreintes,
le [contrôle](../src/barriere_abstention.py) les exige pour toutes les
références, témoin intact compris. Il rejette un retrait sans modification,
une modification sur la mauvaise source ou plusieurs sources modifiées.
La comparaison des empreintes ne garantit pas la nature exacte du changement
dans une source. Les anciens formats sans empreintes individuelles ne
bénéficient pas de ce contrôle supplémentaire.

Le test de bout en bout vérifie les quatre sorties et constate aussi que
les quinze lignes historiques manquent toujours. Les réponses archivées
des interfaces et les motifs publiés ne suffisent pas à reconstituer les
sorties originales. Aucun résultat historique simulé ne doit compléter
le panel réel. Le tirage des 120 cas et la validation DP8 restent fermés.
