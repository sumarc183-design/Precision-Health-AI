# Peut-on valider le transfert de DP7 vers REP1M ?

**Décision du 30 décembre 2026 — validation suspendue.** Les métadonnées
permettent de détecter des recoupements de noms. Le catalogue complémentaire révèle des recoupements
qui échappent aux noms. La couverture reste partielle.

## Contrôle sur les métadonnées

| Indicateur | Effectif |
|---|---:|
| Identifiants DP7 avec une structure SMILES renseignée | 4 137 sur 4 139 |
| Identifiants DP7 avec plusieurs chaînes SMILES distinctes | 0 |
| Entrées REP1M partageant un nom direct avec DP7 | 27 sur 1 278 |
| Entrées supplémentaires reliées par synonymes ou par REP.PRIMARY | 0 |
| Entrées REP1M reliées à au moins une autre entrée REP1M | 4 |

La dernière ligne compte les entrées concernées, sans les soustraire
du panel. Les catégories peuvent se chevaucher. La recherche relie les
identifiants complets, noms et synonymes sans distinction de casse, y compris
par un chemin indirect. La séparation des synonymes sur virgule suivie d’une
espace peut fractionner certains noms. Les chaînes SMILES ont été comptées
sans validation chimique. Le catalogue REP1M ne fournit pas cette colonne.
Les 1 251 entrées sans nom commun ne constituent donc pas un test indépendant.

## Barrière avant calcul

Le [contrôle](../src/identite_transfert.py) expose `classer_si_separe` pour
le [prototype](TRANSFERT-COMPOSES.md). Il exige une seule entrée par famille
sur chaque axe, des tables complètes et des lots, pools et témoins distincts
entre apprentissage et réserve. Si un contrôle échoue, il renvoie
« données insuffisantes » avant d’appeler le classement. Les
[tests synthétiques](../tests/test_identite_transfert.py) vérifient ce refus.

Cette vérification suppose des identifiants de famille fiables. Il reste à
obtenir une table versionnée reliant les identifiants complets aux structures,
à vérifier les familles chimiques et d’origine, puis à documenter la séparation
du prétraitement. Des clés distinctes attribuées arbitrairement ne suffisent pas.
Le contrôle ne démontre aucun gain de classement.

Exécuter `python -B -m src.identite_transfert` pour reproduire les agrégats
avec les métadonnées vérifiées du [panel HTS](plans/QUALITE-HTS.md) et du
[catalogue 24Q2](FAISABILITE-PRISM-24Q2.md), fichier 46630981.
Aucune matrice de réponses n’est lue. Le [contrôle des cibles](RECOUVREMENT-REP1M.md)
reste distinct de cette vérification d’identité.

## Registre complémentaire avant usage

Broad Institute, [Drug Repurposing Hub](https://repo-hub.broadinstitute.org/repurposing),
[annotations des échantillons du 10 juin 2024](https://storage.googleapis.com/cdot-general-storage/repurposing_samples_20240610.txt),
version contemporaine de 24Q2, reçue et vérifiée le 30 décembre 2026.
Métadonnées annoncées sous CC BY 4.0. Le portail indique aussi des restrictions
sur la redistribution commerciale et les usages cliniques ou marketing.
Limiter ce contrôle à la recherche interne. Clarifier avant toute distribution.
Fichier hors Git `data/controle-prism/repurposing_samples_20240610.txt`,
3 692 988 octets, MD5 du serveur en base64 `VsR0TfOPe3SvHh31tnW5bQ==` vérifié,
SHA-256 `f0bff0ce9a049e08b6728adb2beb65583f9bf225b4fc49960dc3193196ba5ebb`.

## Recoupements après jointure au Hub

Sur identifiant Broad complet, 3 612 entrées DP7 et 1 268 entrées REP1M
sont retrouvées. Une clé InChIKey unique au format attendu existe pour
3 612 entrées DP7 et 1 262 entrées REP1M. Ni les identifiants dépréciés
ni les rapprochements par nom ne servent à cette jointure.

Parmi les entrées REP1M, 21 ont une clé complète déjà présente côté DP7.
En comparant le premier bloc de 14 lettres, 30 entrées partagent une
connectivité avec DP7, dont 10 sans alerte de nom. Les 21 sont incluses
dans les 30. L’union des alertes de nom et de connectivité représente donc
37 entrées distinctes. Un bloc commun constitue une alerte, sans établir
une identité exacte. Aucune entrée n’est retirée du panel par ce contrôle.

Restent 527 entrées DP7 et 16 REP1M sans clé unique vérifiée par cette
méthode. Leur absence peut masquer d’autres recoupements. La validation
reste suspendue. La procédure ne consulte ni réponse ni score de performance.

## Contrôle des identités entre versions du Hub

Registre avant usage du 30 décembre 2026. Même éditeur Broad Institute,
même périmètre interne et mêmes réserves que pour le Hub 2024 ci-dessus.
Métadonnées CC BY 4.0, fichiers conservés hors Git dans `data/controle-prism/`.

| Version des échantillons | Octets | SHA-256 local |
|---|---:|---|
| [24 mars 2020](https://s3.amazonaws.com/data.clue.io/repurposing/downloads/repurposing_samples_20200324.txt) | 2 459 986 | `3324dfac93d19ceaeafbe7d9e466127709328777cb2f6c5a465740cd327088e9` |
| [18 août 2025](https://repo-hub.broadinstitute.org/public/data/repo-sample-annotation-20250818.txt) | 4 072 927 | `06eb19ad48f0e3301dbead3e184c14fd37b31c220151d5cd87fa487483db73fd` |

Le MD5 de 2020 concorde avec l’ETag. Pour 2025, seule la taille a pu être
comparée au serveur. Réserver la version postérieure à 24Q2 au contrôle
rétrospectif des identités. Exclure les données de cette version des prédicteurs. Le code applique
ce refus : `lire_hub` lève une erreur pour une version postérieure tant que
le contrôle rétrospectif n'est pas demandé explicitement, avant même
d'ouvrir le fichier.

### Résultat de la vérification des anciens identifiants

Les liens entre identifiants Broad complets proviennent uniquement du champ
`deprecated_broad_id`. Suivre aussi les chemins indirects par des lots hors
panel. Compter une clé unique par entrée si toutes les clés au format attendu
de sa famille concordent. Aucune priorité à la version la plus récente.

| Versions réunies | Série | Clé unique | Conflit | Sans clé |
|---|---|---:|---:|---:|
| 2020 et 2024 | DP7 | 3 618 | 1 | 520 |
| 2020 et 2024 | REP1M | 1 266 | 0 | 12 |
| Avec 2025 | DP7 | 3 618 | 1 | 520 |
| Avec 2025 | REP1M | 1 265 | 1 | 12 |

Dès 2024, 31 entrées REP1M présentent une connectivité possible commune
avec DP7, dont 11 sans alerte de nom. L’union avec les 27 alertes de nom
atteint **38 entrées**, une de plus que la jointure directe de 2024.
Les clés en conflit sont toutes conservées pour signaler le risque.
La version 2025 révèle un conflit de plus sans changer ces effectifs
de recouvrement. Ses 109 lignes sans identifiant Broad sont ignorées.

Le nombre d’alertes ne mesure pas un biais de performance. Même en excluant
les alertes, l’absence de clé pour 520 entrées DP7 peut masquer des
recoupements. Ne pas modifier le panel réservé. Pour la suite, vérifier
les structures DP7 déjà enregistrées avec une méthode de normalisation
versionnée avant de définir tout nouveau découpage.
