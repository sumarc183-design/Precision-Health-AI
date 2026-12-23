# Moteur 3 — qualité HTS et comparaison de développement

Proposition du 23 décembre 2026 à commiter avant le passage de développement.
Aucun tirage scellé modifié. Aucune valeur PRISM ou DepMap interprétée ici.
Ce plan complète le [pilote](PILOTE-REPONSE-LIGNEES.md). Il ne réserve
aucune origine pour une évaluation confirmatoire.

## Périmètre vérifié

Le [module](../../src/qualite_hts.py) reçoit des données en mémoire. Sur la
table de métadonnées des [répétitions HTS](../ORIGINES-PRISM.md), il retrouve
13 supports et 4 155 positions, chacune sur trois plaques distinctes.
L'identifiant et l'annotation de condition doivent être identiques sur les
trois répétitions. Les huit identifiants Broad associés à deux positions
sont écartés intégralement, soit seize positions. Ce choix préalable évite
le double comptage. Les 4 139 sorties restantes désignent des identifiants
Broad. Plusieurs identifiants peuvent encore correspondre à une même molécule.

SHA-256 du plan des colonnes calculé par `panel`, incluant les affectations
et les positions exclues, après tri pour neutraliser l'ordre des lignes,
`28430734b6a3b661f5921298376715cbf90f7b9a52e29b30e1a9568726cf56ba`.
Cette empreinte ne couvre ni les origines ni les prédictions.

## Règles de qualité

1. Vérifier les [empreintes et axes](../AXES-MATRICES-PRISM.md) et les
   [témoins HTS](../CONTROLES-HTS.md). Exiger les colonnes HTS exactes,
   32 véhicules et 32 positifs par plaque. Une valeur non finie, absente
   ou non positive sur la ligne HTS entière entraîne une abstention,
   même pour une position non retenue. Cette règle stricte peut rendre
   le panel impossible à mesurer. Dans ce cas publier le constat.
2. Pour chaque lignée et support, réunir les témoins des trois plaques
   par rôle. Sur les log2, soustraire la médiane des positifs à celle
   des véhicules. Diviser par la norme euclidienne des deux écarts
   absolus médians, chacun multiplié par 1,4826. Exiger une dispersion
   combinée positive et un score fini supérieur ou égal à 2.
3. Centrer chaque log2 sur la médiane des log2 véhicule de sa plaque
   et de sa lignée. Prendre la médiane des trois répétitions centrées
   par position retenue. Conserver l’ordre trié des identifiants.
4. Le [script primaire du Broad](https://github.com/broadinstitute/repurposing/blob/8494cdc5876a7631afa6115a7263fda55e54e15d/primary_processing_script.R#L101-L136)
   motive le regroupement des témoins, le seuil et le centrage.
   Le pilote omet le filtre d’artefacts entre plaques et ComBat afin
   de ne pas apprendre de paramètres sur le bloc réservé. Un effet
   technique résiduel reste possible. La sortie est descriptive.

## Premier passage réel proposé, développement uniquement

- Utiliser DP7 pour le développement et laisser DP8 fermé. Appliquer le
  [scénario d’exclusion des origines communes](../SEPARATION-PRISM.md)
  avant lecture des valeurs. Conserver une seule lignée par origine,
  le premier identifiant admissible dans l'ordre lexical. Ne remplacer
  aucune lignée après contrôle qualité.
- Avant ce passage, vérifier la condition basale des profils ARN et figer
  la correspondance des origines aux identifiants, les groupes de mesure
  et leurs empreintes. Confirmer les 284 origines attendues pour DP7.
  Le script actuel ne construit pas ce manifeste et ne lit aucune matrice.
- Sur DP7 seul, dénombrer les lignes complètes et celles passant le contrôle
  des 13 supports. Signaler les motifs d’abstention. Aucun gain calculé sur
  un sous-ensemble sélectionné. Ne pas utiliser DP8 pour modifier le panel.
- Un protocole confirmatoire distinct devra figer les seuils d’effectif,
  de gain utile et d’incertitude, ainsi que l’empreinte des prédictions
  avant ouverture unique de la cible. Un seul lot par côté ne permet pas
  de distinguer généralisation et effet de lot.

## Vérification synthétique de bout en bout

Exécuter `python -B -m src.qualite_hts`. Quatre origines fictives servent
à l'apprentissage, deux à la comparaison, avec deux sorties. Les mêmes
prédictions sont comparées à deux jeux fictifs de réponses. La seule
mesure est l’erreur absolue moyenne à poids égaux par origine.

| Relation fictive | Régression | Moyenne | Voisin |
| --- | ---: | ---: | ---: |
| Stable | 0,10 | 0,50 | 0,50 |
| Inversée | 0,90 | 0,50 | 1,50 |

Le second scénario perd contre la moyenne. Ces nombres vérifient le
raccordement au pilote et ne mesurent aucune performance réelle.
Les [tests](../../tests/test_qualite_hts.py) vérifient notamment le refus
d’un changement de plan et d’une comparaison limitée aux survivants.
