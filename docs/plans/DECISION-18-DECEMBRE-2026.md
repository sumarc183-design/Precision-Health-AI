# Décision du 18 décembre 2026

**Brouillon, état au 15 décembre 2026.**

**Verdict** ____________________________________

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
| Q5 — Références | AlphaMissense et ClinVar divergent pour HbS et concordent en catégorie pour PAH. La référence « gène seul » produit la même requête Open Targets. Le gain de classement reste à mesurer. |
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
la [revue du moteur 3](../REVUE-MOTEUR-3.md). Le choix dépend du point du
17 décembre et n'est pas arrêté ici.

En cas de pivot, la priorité jusqu’au 31 janvier 2027 va à la mesure, puis aux
moteurs 1 et 2.
Les quatre moteurs restent dans la feuille de route et les essais synthétiques
existants tournent localement, sans dépense. Les travaux ci-dessous reprennent
les limites consignées plus haut. Du 21 décembre au 31 janvier, il reste
22 jours d’entreprise, les lundis de formation, le 25 décembre et le 1er janvier
déduits. Ces jours sont partagés avec les deux autres projets. Les quatre
premiers travaux étaient retenus pour le 31 janvier ; ils ont été faits le
15 décembre, avant l'ouverture de cette fenêtre. Les 22 jours restent donc
libres pour les trois travaux suivants, ou pour ce que le verdict du 18 décembre
décidera.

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
| Temps de travail | 9 jours, estimés travail par travail dans le tableau ci-dessus. Les 6,5 jours chiffrés jusqu’au 31 janvier ont été dépensés le 15 décembre ; il ne reste que les trois travaux reportés. |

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
- Quelle part du mauvais score de Q4 vient du modèle, du décodeur ou de la
  coupure des sorties.
- Si CellGemma a pu voir une copie interne de GSE345058 pendant son entraînement.
- Ce que donneraient les modèles PK/PD/PBPK du moteur 4, non essayés.
- L’utilité pour un patient, que ce sprint ne mesure pas.
- Si le code exécuté le 13 décembre pour Q4 était exactement celui du commit
  enregistré : la comparaison ne peut écarter une modification faite puis défaite.

[Point de sprint](POINT-SPRINT.md) · [Audit CellGemma](../CONTAMINATION.md) ·
[Revue des technologies](../REVUE-TECHNOLOGIES.md)
