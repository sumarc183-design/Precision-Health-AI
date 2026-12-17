# Décision du 18 décembre 2026

**Brouillon, état au 17 décembre 2026.**

**Verdict** ____________________________________

*La règle fixée d'avance donne **pivot**, et on a décidé le 17 décembre de le
confirmer. La ligne reste à signer le 18.*

Precision Health AI est une collaboration autour d’une plateforme de médecine
de précision. Le sprint évalue la faisabilité du rapprochement des données
génomiques et biologiques avec des preuves versionnées.

L’[architecture cible](../../README.md#architecture-visée) conserve les
quatre moteurs **Comprendre**, **Sélectionner**, **Simuler** et **Optimiser**.
Le sprint a vérifié l’interopérabilité des outils sur cas synthétiques,
la traçabilité des preuves, les contrastes PharmCAT et le chargement CPU de
CellGemma. Le verdict fixe les priorités du prototype jusqu’au 31 janvier.

| Question | Résultat et limite |
| --- | --- |
| Q1 — Compatibilité | Le VCF synthétique HbS alimente VEP, puis l’identifiant HBB alimente Open Targets sans ressaisie. Ce parcours atteint le seuil du sprint. |
| Q2 — Données minimales | Les retraits champ par champ documentent les entrées requises pour HbS et pour le contexte HBB/PAH. La couverture se limite aux formats et cas vérifiés. |
| Q3 — Intégration | CYP3A5 conserve son appel avec un million de lignes hors panneau. CYP2C19 reste sans appel dans les cas partiel, intermédiaire et en phase opposée. Une observation biologique fictive a été rattachée à l’échantillon HbS. |
| Q4 — Prédiction expérimentale | **Sous le seuil.** Sur 40 perturbations, la corrélation de CellGemma est inférieure de 0,32 en moyenne à celle de la référence simple (IC à 95 % : −0,36 à −0,28). La signature sans décodeur est nulle (0,00 ; −0,03 à 0,04). Le jeu GSE345058 est admissible sous réserve : son absence des corpus d’entraînement consultables est vérifiée. Le score porte sur la chaîne complète, modèle et décodeur : sur le développement, même une liste parfaite de 1 000 gènes passe sous la référence, à −0,15. Les 80 sorties sont coupées à 2 000 jetons. [Détail](POINT-SPRINT.md#résultat-de-q4-sur-le-test-13-décembre). |
| Q5 — Références | AlphaMissense et ClinVar divergent pour HbS et concordent en catégorie pour PAH. La référence « gène seul » produit la même requête Open Targets. **Le gain de classement n'est pas mesuré, et le 17 décembre a montré pourquoi : il n'y a pas de gain à mesurer, il y a un gain à construire.** La requête restitue les trois premières maladies d'Open Targets dans l'ordre d'Open Targets, et ne porte que le gène : deux variants différents du même gène reçoivent les mêmes maladies dans le même ordre. Comparer ce classement à Open Targets seul reviendrait à comparer une chose à elle-même. [Protocole](PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md). |
| Q6 — Ressources | PharmCAT traite un million de lignes supplémentaires en 39,52 s et atteint un pic de 1 392,9 Mio. CellGemma se charge sur CPU en 23,39 s avec un pic de 14,81 Gio. Une inférence tourne sur ce poste sans GPU ni dépense. Pour 2 400 jetons d’entrée : premier jeton en 180 à 224 s, décodage de 0,29 s par jeton, pic de 18,0 Gio. Une requête Q4 réelle compte 4 200 à 4 900 jetons d’entrée et prend environ 40 min sur le CPU, contre 1 à 5 min sur deux GPU T4 gratuits. |
| Q7 — Prototype | HbS passe de bout en bout avec sources, versions et statut de revue. PAH utilise une réponse VEP par rsID. Les deux génotypes manquants produisent le JSON « données insuffisantes » et le code 0. **Les moteurs 1 et 2 passent**, statut fixé le 11 décembre avant le score de Q4. Réserve : deux variants connus, choisis d’avance ; la traçabilité est montrée, pas la découverte de pistes nouvelles. **Mise à jour du 15 décembre** : le parcours PAH part désormais des coordonnées de son VCF, le [dossier de validation](../VALIDATION-MOTEURS-1-2.md) consigne entrées, sorties, temps et mémoire, et la chaîne accepte un allèle déclaré par ses coordonnées dans un manifeste, à condition que son transcrit et sa maladie y soient nommés. Le tirage du [protocole](PROTOCOLE-LOCUS-NON-PREPARE.md) a eu lieu : le [premier passage](../RESULTAT-LOCUS-NON-PREPARE.md) est négatif, la chaîne n'a démarré sur aucun des cinq loci faute de ces deux éléments. **La réserve sur les deux variants connus est donc confirmée, pas levée.** Le second passage, après trois amendements datés, obtient quatre abstentions nommées sur cinq loci et aucune piste : la chaîne se tait correctement, mais rien n'établit qu'elle trouve. |

Tahoe-100M et LINCS L1000 sont exclus du test puisqu’ils ont servi au réglage fin
de CellGemma. Exomiser est écarté de l’intégration à ce stade en raison des
conditions de sa licence AGPL-3.0. GenoSiS est écarté faute de licence déclarée.

La [règle du sprint](SPRINT-10J.md#q4--quelle-est-la-capacité-réelle-de-prédiction-)
prévoit un go si les moteurs 1 et 2 passent et que la borne basse de l’intervalle
de confiance à 95 % de l’écart à la référence est positive sur un jeu admissible.
Elle prévoit un pivot si les deux moteurs passent et que Q4 est non mesurable
ou sous le seuil, et un stop si les deux moteurs échouent aux critères.

**Application de la règle** : les moteurs 1 et 2 passent et Q4 est sous le seuil.
La règle conduit à un **pivot**. Le verdict reste à arrêter le 18 décembre.

### Ce que « pivot » veut dire, et ce qu'il voulait dire

Les deux formulations sont écrites côte à côte, avec leurs dates, parce qu'une
règle fixée avant le calcul ne doit pas être réécrite après coup sans que cela
se voie. C'est elle qui rend le résultat de Q4 crédible ; l'effacer coûterait
plus que ce qu'elle contraint.

| Date | Pivot signifie | État |
| --- | --- | --- |
| 8 décembre, à l'écriture du sprint | Abandonner le moteur 3 et poursuivre sur les moteurs 1, 2 et 4 | Règle d'origine, fixée avant tout calcul |
| 16 décembre, après réexamen | **Reconstruire le moteur 3** sur une autre architecture, les quatre moteurs étant conservés | Réexamen décidé après le chiffre de Q4 |

**Ce que le réexamen ne change pas.** Le moteur 3 a bien échoué à son critère de
décembre : −0,3231 d'écart à la référence simple, intervalle ne touchant pas
zéro, un seul passage sur le test. Reconstruire n'annule pas cet échec, et la
note ne le présente pas comme un succès différé. CellGemma est écarté comme
modèle ; c'est la **fonction** du moteur 3 qui est reprise, pas son résultat.

**Ce qu'il change.** La priorité jusqu'au 31 janvier ne va plus seulement aux
moteurs 1 et 2 : elle va d'abord à la **mesure de décision du moteur
reconstruit**, qui doit être fixée avant le premier test. Le travail
« mesurer un gain de classement », d'abord proposé au report, remonte en tête
pour cette raison.

**Précision écrite le 16 décembre, après relecture du point de sprint.** Ce
paragraphe affirmait d'abord qu'aucun modèle de remplacement ne pourrait être
validé ni invalidé tant que le montage rend −0,15 pour une liste parfaite.
C'était faux : le biais de −0,15 ne touche que la mesure principale, celle qui
passe par le décodeur. La **signature sans décodeur**, calculée sur les mêmes
sorties et prévue au protocole depuis le 11 décembre, donne **+0,86 pour une
liste parfaite** et **0,00 pour CellGemma sur le test**, intervalle −0,03 à
0,04. Une mesure capable de juger existe donc déjà, et elle a déjà jugé.

Deux conséquences. D'abord, **le verdict en sort renforcé** : CellGemma échoue
sur les deux mesures, pas seulement sur celle qui a un biais connu. Ensuite, la
reconstruction ne consiste pas à réparer une mesure aveugle mais à **promouvoir
celle qui voit** — déclarer la signature principale pour le moteur reconstruit,
avant le premier test, avec son étalonnage d'oracle comme repère publié.

C'est fait : le [protocole de la mesure du moteur 3](PROTOCOLE-MOTEUR-3-MESURE.md)
promeut la signature en mesure principale et fixe le seuil de stratification à
**+0,720**, lu sur les 885 perturbations de développement, avant le premier test
et quel que soit le modèle retenu le 17 décembre.

Les technologies candidates et leurs licences, vérifiées aux dépôts, sont dans
la [revue du moteur 3](../REVUE-MOTEUR-3.md). Le choix a été arrêté le
17 décembre, et il est consigné ci-dessous.

## Décisions du 17 décembre 2026

Écrit le 17 décembre, la veille du verdict. Ces décisions ne changent ni la règle
du sprint, ni la mesure de Q4, ni le verdict qu'elles produisent.

**Le verdict.** On a décidé de confirmer **pivot** le 18 décembre, avec
publication intégrale des résultats négatifs, des biais identifiés et de la règle
fixée d'avance. La signature du verdict reste à Marc.

**Ce que pivot veut dire.** Il porte sur l'**architecture** du moteur 3, pas sur
son abandon. Les quatre moteurs et l'ambition initiale restent intacts.

**Deux évaluations, jamais confondues.** La capacité du moteur 3 à prédire une
réponse biologique ou métabolique d'un côté ; la capacité des moteurs 1 et 2 à
produire et hiérarchiser des pistes avec une valeur ajoutée sur les outils
existants de l'autre. Les deux protocoles existent désormais :
[moteur 3](PROTOCOLE-MOTEUR-3-MESURE.md) et
[moteurs 1 et 2](PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md).

**Le gain de classement devient prioritaire**, et les trois travaux ne sont plus
reportés en bloc. Le tableau ci-dessous, qui proposait de les repousser tous
après le 31 janvier, est donc caduc sur ce point ; l'ordre retenu est en fin de
section.

**Extension à d'autres types de variants, après le verdict** : perte de
fonction, épissage, petites insertions et délétions. Il ne s'agit pas de tout
couvrir, mais de vérifier que l'architecture n'est pas réservée aux faux-sens
germinaux — ce qui est précisément l'inconnue que les quinze loci ont laissée
ouverte.

### Ordre des briques du moteur 3 reconstruit

| Rang | Brique | Statut décidé |
| ---: | --- | --- |
| 1 | Human-GEM + COBRApy, avec une communication moteurs 1 ↔ 3 | Retenue comme première brique mécanistique |
| 2 | MAP, pour les perturbations chimiques et les combinaisons | Retenu comme premier candidat |
| 3 | Tahoe-x1 70M | Gardé en feuille de route |
| — | Zo-1, STATE, CPA, chemCPA | Non abandonnés, mais aucun travail d'intégration simultané |

Trois réserves attachées à la première brique : les cas métaboliques servant à
vérifier la cohérence doivent être **bien documentés** et choisis avant tout
calcul ; l'**incertitude sur l'activité enzymatique résiduelle** doit être portée
dans le résultat et non écartée ; les **implications des licences** doivent être
vérifiées avant toute distribution, COBRApy étant en GPL-2.0 alors que le dépôt
est en « tous droits réservés ».

### Les cinq objectifs du 31 janvier, et ce que j'en tiens

| Objectif | Mon engagement |
| --- | --- |
| Protocole d'évaluation robuste du moteur 3 | **Déjà fait**, 16 et 17 décembre |
| Première mesure de la valeur ajoutée des moteurs 1 et 2 | Atteignable, sous réserve d'un jeu admissible |
| Première intégration mécanistique 1 ↔ 3 | Peut être **commencée**, pas finie |
| Première évaluation de MAP | **Je ne la promets pas** |
| Architecture documentée des quatre moteurs et de leurs composantes | Atteignable |

**L'ensemble ne passe pas, et il faut le dire avant de s'y engager.** Le total du
travail demandé qui porte une date est de **24 jours**, et l'ensemble de ce qui a
été décrit, échéances indéfinies comprises, d'environ **37 jours**. La fenêtre
est de 22 jours d'entreprise partagés entre trois projets. Même si Precision
Health AI prenait la totalité de la fenêtre, la partie datée déborderait.

**L'ordre retenu**, soit onze jours :

1. Architecture documentée — 2 jours. C'est elle qui rend le reste plaçable.
2. Le classement propre des moteurs 1 et 2, puis sa mesure — 5 jours.
3. Commencer l'intégration mécanistique 1 ↔ 3 — 4 des 5 jours.

**Pourquoi le classement avant la brique mécanistique.** C'est l'application du
principe retenu le 17 décembre : reconstruire la capacité d'évaluation avant
d'empiler de nouveaux modèles. Ajouter une brique au-dessus de deux moteurs dont
la valeur n'est pas mesurée serait empiler avant d'évaluer. Et sur quinze loci
tirés au hasard, ces deux moteurs n'ont produit aucune piste : savoir s'ils
valent quelque chose est la question qui décide du projet.

**Ce qui n'est pas promis au 31 janvier** : l'évaluation de MAP, la
généralisation des données minimales, le génome complet, et un premier nouveau
type de variant. Ils restent à la feuille de route, pas à l'échéance.

### Ce que l'après-midi du 17 décembre a établi

Trois faits acquis le jour même, qui changent l'estimation ci-dessus sans la
rendre fausse.

**Le jeu d'évaluation de l'objectif B n'est plus suspendu à une inscription.**
`humsavar.txt` d'UniProt donne la maladie **par variant**, sans compte, et
MONDO convertit ses identifiants. Après exclusion des gènes déjà lus, le jeu
compte **16 560 cas sur 818 gènes**, pour un minimum requis de 30. L'inscription
à OMIM reste une décision ouverte, mais ce n'est plus elle qui décide si
l'objectif B est mesurable. La règle de tirage — un cas par gène, 120 gènes,
graine 42, aucun cas remplacé — a été fixée et commitée **avant** toute mesure.

**La réserve de licence sur COBRApy a été corrigée deux fois, et il faut les
deux.** La première version était trop sévère et fondée sur une lecture
incomplète : COBRApy est **à double licence**, GPL-2.0 **ou** LGPL-2.1, et la
branche LGPL lève le verrou sur une distribution. Mais lire la licence d'une
bibliothèque ne suffit pas : `cobra` exige **`swiglpk`**, en **GPL-3.0**,
directement et via `optlang`. La contrainte existe donc bien pour une
distribution — simplement, elle ne vient pas de COBRApy. Usage recherche local :
rien n'est déclenché. Une voie sans GPL existe, l'analyse de flux étant un
programme linéaire ordinaire, et son coût n'a pas été évalué. **C'est un
arbitrage à prendre, pas un fait acquis.** Human-GEM est bien en CC BY 4.0.
Le détail est daté dans [ARCHITECTURE.md](../ARCHITECTURE.md).

**Sur les six cas d’intégration, la référence simple détecte une perte pour
G6PD.** Sur Human-GEM v2.2.0, aucun métabolite ne devient inatteignable pour
PAH, FAH, GALT, ASS1 et OTC. Sur trente gènes tirés, douze perdent au moins
un métabolite. Les six cas servent à tester l’intégration des moteurs. Un
résultat de flux sur ces cas ne suffira pas à établir un gain prédictif.
Les vingt comparateurs ont déjà été sélectionnés et consignés dans le
[protocole mécanistique](PROTOCOLE-MOTEUR-1-VERS-3.md) avant le calcul des flux.

Ce troisième point ne retarde pas l'objectif ; il empêche de le déclarer atteint
à tort, ce qui est précisément ce que le cadre demande.

### Le cadre, qui est la demande de fond

On a décidé de passer progressivement d'une démonstration de **faisabilité
technique** à une démonstration de **supériorité mesurable** — scientifique,
technologique ou d'utilité — par des comparaisons chiffrées sur des jeux
indépendants, reproductibles, avec la contribution de chaque moteur mesurée
séparément puis leur valeur ajoutée une fois associés.

Avec une limite posée en même temps, et qu'il faut garder écrite : **ne rien
précipiter et ne jamais démontrer artificiellement une supériorité qui n'existe
pas.** Les huit façons dont la mesure des moteurs 1 et 2 pourrait être truquée,
et le garde-fou de chacune, sont listées dans
[son protocole](PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md#11-ce-qui-produirait-une-supériorité-artificielle-et-ce-qui-lempêche).

Une conséquence déjà acquise, et désagréable : la valeur ajoutée des **quatre**
moteurs associés ne peut pas être démontrée aujourd'hui. Le moteur 3 est en
reconstruction et n'a pas de sortie à classer ; le moteur 4 ne s'applique qu'aux
variants porteurs d'annotations pharmacogénomiques, qui sont une autre
population. Il faudra un jeu où les quatre ont quelque chose à dire sur le même
cas, et ce jeu n'existe pas encore.


En cas de pivot, la priorité jusqu’au 31 janvier 2027 va à la mesure, puis aux
moteurs 1 et 2.
Les quatre moteurs restent dans la feuille de route et les essais synthétiques
existants tournent localement, sans dépense. Les travaux ci-dessous reprennent
les limites consignées plus haut. Du 21 décembre au 31 janvier, il reste
22 jours d’entreprise, les lundis de formation, le 25 décembre et le 1er janvier
déduits. Ces jours sont partagés avec les deux autres projets. Les quatre
premiers travaux étaient retenus pour le 31 janvier ; ils ont été faits le
15 décembre, avant l'ouverture de cette fenêtre. L'emploi de ces 22 jours est
arrêté par les décisions du 17 décembre ci-dessus, et non par le tableau qui suit :
celui-ci garde les estimations travail par travail, mais son échéance « après »
pour les trois derniers travaux est caduque.

| Travail | Ce qui reste à faire | Jours | Échéance | État au 15 décembre |
| --- | --- | --- | --- | --- |
| Aligner le parcours PAH | Une requête VEP par région sur `rs5030858`, construite sur les coordonnées du VCF et enregistrée dans le [registre](../SOURCES.md) avant usage, pour que les deux parcours couvrent la même longueur de chaîne. | 1 | 31 janvier | **Fait**, `ce3f4f9`. |
| Traiter la sortie muette de PharmCAT | Dans le cas partiel, le matcher ne renvoie ni diplotype, ni position manquante, ni avertissement. Le code en aval doit produire « données insuffisantes » sans inférer de cause, avec un essai qui fixe ce comportement. | 1,5 | 31 janvier | **Fait**, `9a20b44`. |
| Sortir des deux variants connus | HbS et PAH ont été choisis d’avance. Ajouter au moins un locus non préparé, pour vérifier que le parcours tient sans réglage. Cette tâche est la seule qui porte sur la réserve centrale de la note. | 2 | 31 janvier | **Fait**, avec réserve : tirage exécuté (`b5356d8`), [premier passage](../RESULTAT-LOCUS-NON-PREPARE.md) négatif, second passage rendu après trois amendements datés. Un **second tirage de dix loci** le 16 décembre (`4be33d1`, `30eb3dc`), grille de lecture fixée d'avance : dix abstentions nommées, aucun échec, et **aucun amendement nécessaire**. Sur quinze loci, la chaîne se tait proprement et n'a produit aucune piste. |
| Constituer le dossier de validation des moteurs 1 et 2 | Consigner les entrées, les sorties attendues et observées, le temps, la mémoire et les limites de couverture, comme le demande le [critère Q7](SPRINT-10J.md#q7--quels-critères-doit-franchir-le-prototype-au-31-janvier-). Les mesures de temps et de mémoire de Q6 sont déjà faites. | 2 | 31 janvier | **Fait**, `35c874f` : [dossier](../VALIDATION-MOTEURS-1-2.md). |
| Généraliser les données minimales | Les retraits champ par champ portent sur deux exemples et un format de sortie. Les étendre à la chaîne elle-même demande de déclarer les champs requis par moteur et de les valider à l’entrée. | 3 | après | À faire. |
| Mesurer un gain de classement | Q5 compare des exemples et ne mesure ni taux d’erreur ni gain. Fixer la référence simple et la mesure avant tout calcul. Ce chiffre ne suffira pas si aucun jeu d’évaluation admissible n’est trouvé, comme pour Q4. | 4 | après | À faire. |
| Tenir sur un génome complet | La charge n’a été essayée que sur un million de lignes hors panneau et un champ biologique fictif. | 2 | après | À faire. |
| **Total** | | **15,5** | dont **6,5** au 31 janvier, tous consommés | 4 travaux sur 7 faits : les 4 du 31 janvier. Les 3 reports restent entiers. |

**Les estimations sont à revoir à la baisse.** Les quatre travaux prévus au
31 janvier étaient chiffrés à 6,5 jours ensemble et ont tenu dans la journée du
15 décembre. Pour les trois premiers, les mécanismes nécessaires existaient déjà
pour un autre allèle ou un autre gène. Le quatrième, « sortir des deux variants
connus », portait l'incertitude réelle, puisque son coût dépendait de ce que les
loci tirés révéleraient : il a demandé un tirage, deux passages et trois
amendements datés du protocole, tous écrits dans la journée. **Cette estimation
révisée porte sur le coût d'écriture, pas sur le résultat** : la chaîne a tenu,
elle n'a produit aucune piste sur les loci tirés.

La performance de CellGemma étant sous le seuil, le moteur 3 pourra être étudié avec d’autres modèles,
architectures ou sources de données après la décision. Leur évaluation
exigera une référence simple, un jeu indépendant et un protocole fixé avant
le test.

## Ce que la suite coûterait

| Poste | Ce qui est établi au 11 décembre |
| --- | --- |
| Argent | Aucune dépense engagée. Les moteurs 1 et 2 tournent sur le PC. |
| Calcul du moteur 3 | Environ 40 min par requête sur le PC, 5 min sur Kaggle, gratuit. |
| Temps de travail | **24 jours** pour le travail demandé qui porte une date, et environ **37** pour tout ce qui a été décrit, échéances indéfinies comprises. La fenêtre est de 22 jours d'entreprise partagés entre trois projets : l'ensemble ne passe pas, et l'ordre retenu en tient onze. Le détail est dans les décisions du 17 décembre. |

## Ce qui a été anticipé avant le verdict, et pourquoi

La consigne du sprint était de ne pas engager le travail du pivot avant la
décision du 18 décembre. Quatre travaux du tableau ci-dessus ont pourtant été
faits les 14 et 15 décembre, sur décision de Marc prise travail par
travail, parce que l'instruction des sept questions était terminée et que le
sprint laissait du temps. C'est écrit ici plutôt que laissé à déduire des dates
de commit.

| Travail anticipé | Quand | Pourquoi il n'a pas attendu |
| --- | --- | --- |
| Aligner le parcours PAH | 15 décembre, `ce3f4f9` | Corrige une asymétrie entre les deux parcours relevée pendant l'instruction de Q7 : la réserve de Q7 est mal formulée tant que PAH part d'un rsID et HbS de coordonnées. |
| Traiter la sortie muette de PharmCAT | 15 décembre, `9a20b44` | Le moteur 4 affirmait une cause que PharmCAT ne fournit pas. Laisser cela jusqu'au 18 aurait signifié rendre la note avec un énoncé faux sur le moteur 4. |
| Dossier de validation des moteurs 1 et 2 | 15 décembre, `35c874f` | Le critère Q7 exige ce dossier : sans lui, « les moteurs 1 et 2 passent » n'est pas vérifiable par un tiers. |
| Sortir des deux variants connus | 15 décembre, `5da6a56` à `98d7cc7` | Seul travail portant sur la réserve centrale de cette note. Son résultat change ce que la note peut affirmer, donc il relève de la décision et non du pivot. |

Les trois premiers relèvent bien du pivot et auraient pu attendre : l'argument
« cela rendrait la note fausse » vaut pour PharmCAT, moins pour les deux autres.
Le quatrième porte sur la décision elle-même. **Aucun des trois travaux reportés
après le 31 janvier n'a été entamé.**

## Ce que vaut le chiffre de Q4, et ce qu'il ne prouve pas

Le score archivé porte la mention `src_modifie: true` : au moment du calcul, le
dossier `src/` contenait des modifications non commitées. Le chiffre de Q4 n'est
donc pas rattaché à un état du code figé par un commit, ce qui est le contraire
de ce que la méthode du sprint demande.

Ce que la vérification du 15 décembre établit, et qui est refaisable :

- Les trois fichiers de calcul — `src/q4_cellgemma.py`, `src/q4_read_counts.py`,
  `src/q4_run.py` — sont **identiques** entre la révision du score
  (`3554fb47b3d95007c6faab8024ccc3a875ae209f`) et l'état actuel :
  `git diff 3554fb4 HEAD -- src/q4_*.py` est vide. Les modifications non
  commitées portaient sur les modules d'annotation et de PharmCAT, en cours de
  correction ces jours-là.
- Les empreintes des sorties, des requêtes, des agrégats de test, de la
  préparation, de l'échantillon et du décodeur sont enregistrées dans le score.

Ce que cela n'établit pas : une modification des fichiers Q4 faite au moment du
calcul puis défaite resterait invisible à cette comparaison. Le score
n'enregistre pas l'empreinte du code exécuté, seulement le commit et un
indicateur binaire. **Le chiffre de Q4 est donc un constat d'archive, pas une
preuve d'exécution sur une copie propre**, et la note le présente comme tel.
Pour une évaluation future, l'empreinte du code exécuté doit figurer dans le
score au même titre que celle des entrées.

## Ce que nous ne savons toujours pas

- Si les moteurs 1 et 2 trouvent ou classent des pistes nouvelles. **Quinze loci
  tirés au hasard**, cinq le 15 décembre et dix le 16 : la chaîne s'y abstient
  correctement, sans produire **une seule piste sur quinze**. Treize des quinze
  s'arrêtent sur une classification de signification incertaine ou sur l'absence
  de maladie interrogeable — ce qui est le contenu de ClinVar, pas un défaut de
  la chaîne.
- ~~Combien d'hypothèses non écrites le contrat d'entrée contient encore~~ —
  **mesuré le 16 décembre, et ce n'est plus une inconnue** : dix loci de plus
  n'en ont brisé **aucune** de nouvelle. Les quatre hypothèses brisées par les
  cinq premiers loci étaient donc les quatre principales, et non le début d'une
  série. Ce que l'on ne sait toujours pas : s'il en reste sur une autre classe
  de variants que les faux-sens germinaux.
- Si AlphaMissense couvre les faux-sens qui l'intéressent : deux loci sur quinze
  n'ont aucune prédiction, pour deux causes différentes — un faux-sens
  ordinaire (ABI2) et une perte du codon d'initiation que ClinVar range parmi
  les faux-sens (SPR `c.1A>C`).
- Si la chaîne tient sur un génome complet et plusieurs analyses biologiques.
- Quelle part du mauvais score de Q4 vient de la **coupure des sorties**. Les deux
  autres parts ne sont plus inconnues : le décodeur porte un biais mesuré de
  −0,15 sur une liste parfaite, et la signature sans décodeur, qui ne le subit
  pas, rend 0,00 pour CellGemma contre +0,86 pour une liste parfaite. L'échec est
  donc établi sur un chemin qui ne dépend pas du décodeur.
- Si CellGemma a pu voir une copie interne de GSE345058 pendant son entraînement.
- Ce que donneraient les modèles PK/PD/PBPK du moteur 4, non essayés.
- L’utilité pour un patient, que ce sprint ne mesure pas.
- Si le code exécuté le 13 décembre pour Q4 était exactement celui du commit
  enregistré : la comparaison ne peut écarter une modification faite puis défaite.

[Point de sprint](POINT-SPRINT.md) · [Audit CellGemma](../CONTAMINATION.md) ·
[Revue des technologies](../REVUE-TECHNOLOGIES.md)
