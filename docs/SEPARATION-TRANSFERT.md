# Transfert DP7 vers REP1M — contrôle préalable du 31 décembre 2026

**Le verdict reste « données insuffisantes ».** Les métadonnées permettent
de borner les effectifs d'une future étude sur de nouvelles origines et de
nouveaux composés. Aucun sujet ni composé n'a été sélectionné. Aucun score,
aucune réponse réservée et aucune matrice brute n'ont été consultés.

## Combien d'entrées restent envisageables ?

| Premier motif applicable | DP7 | REP1M |
|---|---:|---:|
| Famille présente dans les deux séries | 49 | 44 |
| Plusieurs entrées de la série dans la même famille | 400 | 4 |
| Nom ou structure manquante ou illisible | 4 | 8 |
| Clé absente ou conflit dans la famille | 817 | 29 |
| Plafond après ces contrôles | 2 869 | 1 193 |
| Total initial | 4 139 | 1 278 |

Chaque famille est une composante connexe reliant les noms normalisés,
synonymes, anciens identifiants, chaînes de structure et premiers blocs
des clés InChIKey. Conserver les chemins indirects par les identifiants
hors panel et les entrées litigieuses avant de compter les exclusions.
Une famille partagée est une alerte de contamination possible. Elle peut
aussi refléter un nom ambigu. Les 44 alertes REP1M recouvrent en partie
les [alertes de connectivité](STRUCTURES-DP7.md). Ne pas les additionner.

Le premier lecteur de structures simples laissait 251 entrées REP1M
incomplètes et un plafond de 962 entrées. Le Hub utilise aussi le format
CXSMILES pour 260 identifiants du panel. Le second contrôle lit les
extensions en mode strict, sans accepter du texte libre. Le plafond
passe à 1 193, soit 231 de plus. Si on exclut tous les identifiants avec
extension après construction du graphe, il reste au maximum **962** entrées.
Conserver ce chiffre prudent tant que la représentation des particularités
stéréochimiques n'est pas vérifiée. Aucun plafond ne garantit une mesure
exploitable ni une généralisation à des familles chimiques inédites.

## Ce qui bloque encore le passage

Le [contrôle des origines](FAISABILITE-PRISM-24Q2.md) donne au maximum
324 familles du lot B après exclusion des parentés historiques et des
familles communes à A et B. Ce nombre et les plafonds chimiques portent
sur deux axes distincts. Leur produit ne donne pas un nombre d'observations.

1. Vérifier la comparabilité des mesures entre DP7 et REP1M. Les quatre
   plaques communes concernent A et B de REP1M. Elles ne prouvent aucun
   partage avec DP7. Documenter les corrections et les témoins utilisés,
   sans ajustement sur la réserve.
2. Prévoir un nouvel apprentissage DP7 excluant en amont toute famille
   litigieuse, y compris pour le calcul des indicateurs de rang. Les
   anciens modèles ayant vu le panel entier ne conviennent pas.
3. Figer les descripteurs, les restrictions chimiques et les familles
   d'origine, publier le plan et la référence simple avant calcul. Définir
   les seuils d'abstention et la gestion des absences avant le passage unique.
   Un résultat sur lignées restera distinct du gain face à Open Targets.

## Reproduction

Utiliser le [même environnement RDKit](STRUCTURES-DP7.md), les métadonnées
HTS et [24Q2](FAISABILITE-PRISM-24Q2.md), les [listes d'origines](plans/LISTES-PRISM.md)
et les [catalogues Hub 2020 et 2024](IDENTITE-TRANSFERT.md) déjà enregistrés.
La version 2025 est exclue. Exécuter `python -B -m src.separation_transfert`.
Le [module](../src/separation_transfert.py) ne restitue que les effectifs.
Les [tests](../tests/test_separation_transfert.py) utilisent des entrées fictives.

## Répétitions et témoins du lot B

La [règle HTS historique](plans/QUALITE-HTS.md) exige trois répétitions à
position fixe. **Aucun triplet de B ne garde la même position.** Le premier
contrôle renvoie donc zéro. Le protocole ne se transpose pas tel quel.

Pour décrire cette différence, un second contrôle rapproche les répétitions
par identifiant Broad complet, même support et condition renseignée identique,
une occurrence par plaque et trois étiquettes X1, X2 et X3. Les puits doivent
rester uniques dans chaque plaque. Cette alternative a été examinée après
le constat de position variable. Elle ne modifie pas le protocole historique.

| Compatibilité structurelle B | Avant filtres chimiques | Avec filtres prudents |
|---|---:|---:|
| Inventaire | 1 278 | 962 |
| Triplets par identifiant | 1 260 | 953 |
| Triplets dont chaque plaque a 32 témoins de chaque type | 317 | 245 |

Seules 5 des 12 plaques satisfont ce décompte. Les 245 entrées représentent
un plafond exploratoire pour une nouvelle étude. La restriction aux plaques
conformes peut sélectionner des familles particulières. Ne pas généraliser à
l'ensemble du catalogue. Évaluer le biais de couverture avant tout protocole.
Le comptage des témoins ne renseigne ni leur qualité ni leurs valeurs.

Les notices vérifiées 46630975 et 46631143 décrivent trois plaques de
détection par couple support et culture. Le champ `rep` distingue les trois
répétitions, `perturbation_well` situe le puits sur sa plaque et `broad_id`
désigne un composé. Cette définition justifie le rapprochement par identifiant
à condition et support constants. Plusieurs identifiants peuvent néanmoins
désigner le même composé, d’où le contrôle séparé des familles.
