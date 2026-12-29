# PRISM 24Q2 — peut-on évaluer le modèle sur d’autres origines ?

Contrôle de faisabilité du 24 décembre 2026 après le [passage DP8](RESULTAT-DP8.md).
Aucune lecture des réponses, des prédictions ou des scores de qualité.
Utiliser les métadonnées des deux collections uniquement pour déterminer
la possibilité d’un transfert, sans sélectionner de cas sur la performance.

## Registre complémentaire avant lecture

Broad Institute, [Repurposing Public 24Q2 v1](https://doi.org/10.6084/m9.figshare.25917643.v1).
Le [registre DataCite du DOI versionné](https://api.datacite.org/dois/10.6084/m9.figshare.25917643.v1)
indique [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Le champ licence de [l’API Figshare](https://api.figshare.com/v2/articles/25917643/versions/1)
est vide. Limiter cette étude au contrôle interne de métadonnées et clarifier
la redistribution avant diffusion des fichiers. Les cinq fichiers sont
conservés hors Git dans `data/controle-prism/24q2/`. Dates de réception
et de vérification des tailles et empreintes de l’éditeur, 24 décembre 2026.

| Source | Fichier local | SHA-256 |
|---|---|---|
| [Notice](https://ndownloader.figshare.com/files/46630975) | `46630975.txt` | `1ae0f2cb4e23903593f10d2182214363392498f2185d2520c06962ffb156f340` |
| [Notice 24Q2](https://ndownloader.figshare.com/files/46631143) | `46631143.txt` | `008d6d204f033dcb2e9dc558f3b371087370de341e334a456a762bb0768d717b` |
| [Lignées](https://ndownloader.figshare.com/files/46630978) | `46630978.csv` | `13a85da9e45656c455d3911a4491f3636d7d0975a9d2333dc3d0a3e2cd3b0526` |
| [Liste étendue des composés](https://ndownloader.figshare.com/files/46630981) | `46630981.csv` | `7e78f5901c1a97d2baab0789ab89832e716388da4eacaa9f094e7d2f2f5a3463` |
| [Métadonnées des mesures](https://ndownloader.figshare.com/files/46631146) | `46631146.csv` | `6be6422ba804ad0775e78b457677bdf088707b9354746a03e110ae63f5eb2061` |

Réutiliser les [listes historiques](plans/LISTES-PRISM.md), les liens
d’origine et le [panel](plans/QUALITE-HTS.md) vérifiés. Comparer les
identifiants complets, sans assimiler deux lots par un nom ou un préfixe.
Exclure les parentés directes et indirectes connues avec les deux lots
historiques. Conserver séparément les identifiants non résolus. Aucun
nouveau test ne sera défini à partir des mesures.

### Matrice brute conservée sous réserve

Même version v1 et déclaration CC BY 4.0 ci-dessus. Le 24 décembre 2026,
téléchargement autorisé de [Repurposing_Public_24Q2_LMFI_matrix.csv](https://ndownloader.figshare.com/files/46631125)
sous le nom local `46631125.csv` hors Git. Taille de 109 220 121 octets et
MD5 `066fa5115c4e337df3881aff36bb7b65` conformes à Figshare.
SHA-256 local `94b8fa5b12a8857e56c56a870dbd2393dd384515c3de64c6909abff676c51123`.
Vérification binaire uniquement, sans décodage ni lecture de l’en-tête.
Le programme de faisabilité ne dépend pas de ce fichier.

## Verdict sur le transfert direct de DP7

Reproduire avec `python -m src.faisabilite_prism_24q2` depuis la racine.
Les effectifs proviennent des deux inventaires croisés par identifiant
complet. Les notices divergent sur le total, donc le comptage distingue
les séries et isole les libellés portant le suffixe « - QC Failure ».

| Série | Identifiants dans la nouvelle série | En commun avec les 4 139 sorties DP7 |
|---|---:|---:|
| REP.PRIMARY, historique réintégré | sans objet | 4 138 |
| REP1M | 1 278 | 0 |
| REP300 | 241 | 0 |

REP300 comporte également 78 libellés distincts exclus pour contrôle
qualité. Le chevauchement historique ne fournit aucune validation nouvelle.
**Données insuffisantes pour évaluer directement le modèle figé.**
Un identifiant de lot différent ne prouve pas que le composé est nouveau.

Sur les deux séries, 40 lignes sans identifiant de modèle sont comptées
à part. Parmi 905 modèles distincts, 540 figuraient dans les listes DP7
ou DP8 et cinq autres leur sont apparentés. Huit restent non résolus.
Le regroupement laisse 346 familles distinctes, dont 329 avec au moins
un profil ARN par défaut référencé. La présence de valeurs ARN utilisables
reste à vérifier.

### Possibilité de séparer les collections

Dans les deux tables de métadonnées réunissant REP1M et REP300, les
1 898 clés `row_id` et les 11 502 clés `profile_id` sont toutes renseignées
et uniques sur leurs axes respectifs. La notice 46631143 place la matrice
brute avant la normalisation et la correction des lots. Les clés permettent
donc de préparer une séparation avant tout ajustement. La conformité des
axes du fichier réel reste inconnue, car seule son empreinte a été vérifiée.

## Autre question possible pour le moteur 3

La méthode réentraînée sur PR500A peut-elle prédire les réponses sur
d’autres origines de PR500B dans REP1M ? Cette piste a été choisie après
inspection des métadonnées. Elle ne modifie aucun résultat DP7 ou DP8.

| Contrôle REP1M | PR500A, développement envisagé | PR500B, réserve envisagée |
|---|---:|---:|
| Groupes de mesure hors témoins | 20 | 19 |
| Identifiants de répétition | 12 | 12 |
| Familles au maximum | 256 | 324 |

Les deux collections visent les mêmes 1 278 sorties. On compte 9 198
identifiants de profil de mesure distincts. Aucun groupe biologique
ni identifiant de répétition commun. Les dix témoins invariants communs
sont exclus des sujets. Les 32 familles présentes des deux côtés et une
famille avec une ligne ambiguë sont écartées. Les liens indirects via des
modèles hors collection comptent aussi. Exclure DP8 des deux côtés et DP7
de B. Exiger une correspondance d’origine unique par modèle et un profil
ARN de référence dont la condition concorde pour au moins un membre.
Ces plafonds ne garantissent aucune réponse exploitable.

**Limite d’indépendance.** Les quatre identifiants de plaques de composés
sont communs. La notice 46631143 décrit une normalisation par plaque et
une correction ComBat par condition. Les métadonnées seules ne prouvent
pas que la correction sépare A et B. Écarter toute transformation ajustée
sur les deux collections ensemble. Même après vérification, cette étude
porterait sur un transfert interne à PRISM et ne fournirait aucune preuve
de supériorité thérapeutique ni de gain face à Open Targets.

## Suite proposée avant tout calcul

1. Vérifier la séparation du prétraitement et la possibilité d’isoler A
   sans consulter les valeurs de B. Suspendre si cette séparation échoue.
2. Figer les listes par famille et les règles de données manquantes avant
   l’apprentissage. Publier les effectifs initiaux, observables et manquants,
   avec leur répartition par groupe. Aucun remplacement.
3. Préenregistrer la variation d’erreur absolue moyenne face à la médiane
   de A par sortie, à poids égal par origine et sur les mêmes observations.
   Fixer les seuils de couverture et la règle de non-mesurabilité avant
   toute lecture. Publier aussi les résultats défavorables.
4. Commiter le plan, développer exclusivement sur A, puis sceller les
   prédictions avant le passage unique sur B. Aucun passage lancé.
