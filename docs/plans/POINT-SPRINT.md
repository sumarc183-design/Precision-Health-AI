# Point d'avancement du sprint

Ce bilan décrit la situation au 15 décembre 2026. Le 18 décembre, le projet
a retenu le **pivot**. La [note de décision](DECISION-18-DECEMBRE-2026.md)
présente les travaux du 16 au 18 décembre et renvoie aux résultats détaillés.

Le criblage Q4 s’achève le 11 décembre avec un jeu admissible sous réserve,
GSE345058. Les 15, 16, 17 et 18 décembre sont
réservés à la préparation et à la finalisation de la note.

| Question | État observé | Limite pour la décision |
| --- | --- | --- |
| Q1 — Compatibilité | **Seuil atteint sur un cas synthétique.** Un VCF fictif a alimenté Ensembl VEP + AlphaMissense, puis l'identifiant HBB a alimenté Open Targets sans ressaisie. La jointure a aussi été rejouée sur PAH. | Deux gènes et un parcours synthétique vérifiés. La compatibilité des autres outils reste à établir. |
| Q2 — Données minimales | **Documentées pour les contrôles exécutés.** Retrait champ par champ sur HbS pour le moteur 1 et sur les réponses HBB/PAH pour le moteur 2. Les données indispensables manquantes déclenchent l'abstention. | Les contrôles portent sur deux exemples et ce format de sortie. Ils restent à étendre à une chaîne générale. |
| Q3 — Intégration de données | **Partielle.** CYP3A5 `*1/*3` reste stable avec un million de lignes hors panneau et avec l'ajout d'un second gène. Pour CYP2C19, le matcher renvoie `*2/*38` quand `rs3758581:G` est en phase avec les deux autres variants. Les cas partiel et intermédiaire ont zéro position manquante et aucun appel. Sur HbS, une observation biologique fictive est rattachée au même échantillon synthétique. | Dans le cas partiel, PharmCAT ne renvoie ni diplotype, ni position manquante, ni avertissement. En aval, le code doit traiter cette sortie comme « données insuffisantes », sans inférer une cause que le matcher ne fournit pas. Les essais couvrent deux gènes et un champ biologique fictif. |
| Q4 — Prédiction expérimentale | **Mesurée, sous le seuil.** Sur 40 perturbations, l’écart moyen à la référence est de −0,32 (IC à 95 % : −0,36 à −0,28). La règle du protocole donne **pivot**. [Détail](#résultat-de-q4-sur-le-test-13-décembre). Historique : au 9 décembre, Q4 était non mesurable. La révision CellGemma est fixée. Le criblage GEO élargi a examiné 38 titres, et l'examen des sous-séries PC9 n'a pas établi de contraste traitement–témoin apparié et répété. | Aucun jeu de test admis ni calcul effectué au 9 décembre. **Mise à jour du 10 décembre** : GSE345058 est admissible sous réserve ; son absence des corpus d’entraînement est vérifiée dans [CONTAMINATION.md](../CONTAMINATION.md). Il compte 4 lots, 1 000 perturbations et plus de 10 000 témoins par lot. Le protocole, l’échantillon et le décodeur sont fixés au 11 décembre ; le passage unique est terminé et son score calculé une fois, le 13 décembre. Le score porte sur le modèle et le décodeur ensemble. |
| Q5 — Comparaisons et limites | Le [tableau des benchmarks publiés](../REVUE-TECHNOLOGIES.md#q5--benchmarks-publiés-et-portée) indique ce qui a été mesuré par les sources. Localement, AlphaMissense est discordant avec ClinVar sur HbS et concordant en catégorie sur PAH. La référence « gène seul » produit la même requête Open Targets que le parcours enrichi. La fiche ClinPGx confirme l'identité GRCh38 du locus de l'essai PharmCAT. | Ces exemples vérifient les contrôles de sources. Ils ne mesurent ni un taux d'erreur ni un gain de classement attribuable au score. |
| Q6 — Ressources | Le matcher traite un million de lignes supplémentaires en 39,52 s, avec un pic résident de 1 392,9 Mio. CellGemma se charge sur CPU en 23,39 s, avec un pic résident de 14,81 Gio. | Une inférence tourne sur le poste sans GPU ni dépense. Pour 2 400 jetons d’entrée, mesurés le 10 décembre : premier jeton en 180 à 224 s, décodage de 0,29 s par jeton, pic de 18,0 Gio. Une requête Q4 réelle est deux fois plus longue et prend environ 40 min. Ordres de grandeur sur un portable, une série à 2 400 jetons. |
| Q7 — Prototype | **Deux gènes vérifiés.** Le point d'entrée produit une piste de recherche pour HbS et pour PAH, avec la classification et le statut de revue ClinVar ainsi qu'un contexte Open Targets versionné. Il renvoie « données insuffisantes » pour les deux génotypes manquants. | Le parcours accepte deux allèles configurés et utilise des réponses archivées. Seul HbS part des coordonnées du VCF synthétique ; pour PAH, le VCF ne sert que de contrôle d'entrée. Les mesures de temps et de mémoire portent sur HbS. Les moteurs 1 et 2 passent, avec la réserve écrite plus bas. |

## Vérification du cas synthétique Q7

Depuis la racine du dépôt, après avoir constitué les réponses archivées
décrites dans la [revue](../REVUE-TECHNOLOGIES.md).

```powershell
python -m src.check_annotation_demo --vep-query
python -m src.check_annotation_demo --hypothesis complet
python -m src.check_annotation_demo --hypothesis incomplet
```

Le niveau de preuve est le statut de revue déclaré dans ClinVar
(`VCV000015333.185`), avec plusieurs soumissions sans conflit. Le score
Open Targets décrit l'association gène–maladie et reste distinct de la
preuve sur l'allèle.

Le parcours PAH réutilise le même contrôle du VCF. Il donne une concordance
de catégorie avec ClinVar `VCV000000577.156`, revu par un panel d'experts, et
un contexte Open Targets `MONDO_0009861`. Le VCF incomplet provoque
l'abstention avant le chargement des archives.

**Mise à jour du 15 décembre 2026 : les deux cas couvrent la même longueur de
chaîne.** Jusqu'au 14 décembre, l'annotation PAH venait d'une requête par
identifiant `rs5030858`, le VCF ne servant que de contrôle d'entrée et
d'abstention. Une requête VEP par région a été construite sur les coordonnées
du VCF synthétique `12:102840493 G>A`, enregistrée dans le
[registre](../SOURCES.md) avant usage, puis substituée dans le seul parcours
`--pah --hypothesis`. Les requêtes par identifiant `rs334` et `rs5030858`
restent utilisées hors parcours synthétique.

La substitution ne change pas le résultat : les deux réponses portent dix
annotations avec score, désignent le même gène `ENSG00000171759` et donnent la
même prédiction AlphaMissense, `likely_pathogenic` à 0,9182. Ce qui change est
la provenance : l'annotation part désormais des coordonnées du VCF, et non
d'un identifiant saisi à côté. La couverture reste de deux variants connus,
choisis d'avance.

```powershell
python -m src.check_annotation_demo --pah --vep-query
python -m src.check_annotation_demo --pah --hypothesis complet
python -m src.check_annotation_demo --pah --hypothesis incomplet
```

Pour vérifier le rapprochement avec une observation biologique fictive,
lancer `python -m src.check_annotation_demo --hypothesis complet --include-synthetic-lab`.
Le générateur `--vep-query` crée aussi le fichier JSON de l'observation. Le
parcours vérifie l'identifiant de l'échantillon et l'unité, puis restitue
l'observation dans un champ distinct. Le niveau de preuve reste identique
à celui du parcours génomique seul.

Trois exécutions locales par cas, démarrage Python inclus. Les valeurs sont
les plages observées. La mémoire résidente a été échantillonnée toutes les
5 ms environ. Les requêtes réseau ne font pas partie de cette mesure.

| Cas | Temps écoulé | Pic mémoire observé |
| --- | ---: | ---: |
| Complet | 131,4 à 160,0 ms | 17,9 à 18,7 Mio |
| Incomplet | 118,8 à 119,8 ms | 18,3 à 18,5 Mio |

Les réponses publiques des parcours HBB et PAH ont été récupérées de nouveau le
9 décembre dans un dossier de données initialement vide. Les deux sorties de
preuve et les deux sorties Q7 ont été reproduites après comparaison du contenu
JSON. VEP a changé la sérialisation des réponses, avec un contenu normalisé
identique. Les règles de vérification des empreintes sont documentées dans le
[registre](../SOURCES.md#contrôle-de-récupération-du-9-décembre-2026).

## Vérification de chargement CellGemma pour Q6

L’essai autorisé le 9 décembre vise le chargement du modèle seul sur CPU
en bfloat16, hors réseau après téléchargement et contrôle des empreintes.
La mesure principale est la durée de chargement. Le pic de mémoire
résidente du processus est relevé en complément. Le poste dispose de
31,7 Gio de RAM et d’un circuit Intel Iris Xe. L’essai utilise les poids de la
[révision enregistrée](../SOURCES.md) et aucune donnée d’évaluation.

Le 9 décembre, le modèle s’est chargé en **23,39 s** avec PyTorch
2.15.0+cpu et Transformers 5.27.0, après contrôle des trois SHA-256.
Le pic de mémoire résidente Windows du processus était de **15 163,5 Mio**
(14,81 Gio), imports compris. Le chronomètre du chargement exclut le
téléchargement, les empreintes et les imports. Le chargement n’a signalé
aucun poids manquant ni incompatible.

## Protocole de mesure de l’inférence CellGemma pour Q6

Protocole fixé le 9 décembre 2026, avant tout appel au modèle, pour l’essai
d’inférence autorisé le même jour. L’essai reste local, sur CPU, en bfloat16,
hors réseau, avec les poids de la révision enregistrée dont les trois SHA-256
ont été vérifiés.

**Ce que la mesure établit** : le coût en temps et en mémoire d’une inférence
sur ce poste. Trois grandeurs sont relevées, la durée du passage avant sur la
séquence d’entrée, la durée moyenne d’un jeton généré ensuite, et le pic de
mémoire résidente du processus. La mesure principale est la durée du passage
avant.

**Ce que la mesure n’établit pas** : aucune capacité prédictive. Le snapshot
vérifié ne contient pas de tokenizer. Les identifiants de jetons sont donc
tirés au hasard avec la graine 42, dans l’intervalle autorisé par le
vocabulaire du modèle. Le coût d’un passage avant dépend de la longueur de la
séquence et non du contenu, ce qui rend la mesure de ressources valable, mais
la sortie du modèle n’a aucun sens biologique et ne sera pas interprétée.
Aucune donnée d’évaluation n’est utilisée, donc l’essai n’entame pas le
passage unique prévu pour Q4.

**Exécution** : `python -m src.measure_cellgemma --snapshot <chemin>` avec
`--prompt-tokens 64` puis `--prompt-tokens 256`, et seize jetons générés dans
les deux cas. Deux passages de chauffe précèdent tout chronomètre, un passage
avant court et une génération de deux jetons, et ne sont pas relevés. Chaque
durée est ensuite mesurée trois fois et la médiane est retenue. Les trois
relevés bruts sont publiés avec le résultat.

Trois grandeurs sont relevées séparément. Le **premier jeton** est chronométré
par une génération d’un seul jeton, répétée trois fois ; il est dominé par le
passage avant et décide du délai perçu. Le **décodage** est mesuré pas à pas,
avec le cache réutilisé explicitement, chaque pas chronométré, de sorte qu’une
dérive resterait visible au lieu d’être moyennée. Le **passage avant direct**
est relevé à part et ne doit pas être confondu avec le coût d’une inférence :
il calcule les logits sur toutes les positions du vocabulaire de 282 240
entrées, ce dont une inférence n’a pas besoin, et coûte de ce fait près du
double. La durée du passage avant utile se déduit du premier jeton, moins un
pas de décodage.

**Deux versions antérieures écartées.** Déduire le décodage d’un écart entre
deux générations a donné des valeurs incompatibles entre elles, 0,34 s puis
0,46 s par jeton sur quatre jetons, puis 3,05 s sur seize, dans la même
configuration à 256 jetons de contexte. Le chronométrage pas à pas a tranché :
le décodage est **plat**, seize pas entre 0,795 s et 0,898 s à 256 jetons de
contexte. Ce relevé a d’abord été attribué à un surcoût de `generate`,
estimé à environ 3,7 fois le décodage avec réutilisation directe du cache.
**Ce constat est retiré** : il ne se reproduit pas. Dans la série suivante,
`generate` décode à 0,48 s par jeton et le décodage pas à pas à 0,53 s. Les
deux voies coûtent donc autant. Les écarts venaient de la machine : un
portable sous charge continue sur quatorze threads voit ses durées varier
d’un facteur proche de deux d’une série à l’autre, par limitation thermique.
Les durées relevées sont des ordres de grandeur, pas un banc d’essai.
La chauffe se fait désormais à la longueur réelle du prompt : un premier
passage de 256 jetons après une chauffe de 8 jetons a coûté 110 s, soit cinq
fois la durée mesurée ensuite, et cette valeur n’est pas une mesure. Le circuit du poste n’offre que
l’AVX2, sans bfloat16 natif, donc les durées relevées valent pour ce matériel
et ne constituent pas une borne optimiste. Le script est commité ; les poids
restent hors du dépôt.

**Mesure écartée du 9 décembre.** La première version du protocole ne prévoyait
pas de passage de chauffe et déduisait la durée du passage avant d’un appel de
génération à un seul jeton. Le relevé est incohérent et n’est pas retenu :
10,70 s annoncées pour un jeton généré contre 7,46 s pour quatre, soit un
décodage de **−1,08 s par jeton**. Le premier appel payait l’initialisation
paresseuse, l’allocation et la mise en place des threads, que le second ne
payait plus. Le chargement, 22,63 s, et le pic de mémoire, 14 797,2 Mio,
concordent avec l’essai de chargement et ne sont pas en cause.

## Ressources d’inférence CellGemma mesurées pour Q6

Les valeurs ci-dessous sont les plages relevées sur toutes les séries du
protocole, avec seize jetons générés et la médiane de trois répétitions.

| Grandeur | Plage relevée |
| --- | --- |
| Pic de mémoire résidente | 14,8 à 15,4 Gio |
| Chargement du modèle | 17 à 23 s, une série à 45 s |
| Premier jeton, 64 jetons d’entrée | 5,5 à 6,5 s |
| Premier jeton, 256 jetons d’entrée | 21 à 28 s |
| Premier jeton, 2 400 jetons d’entrée | 180 à 224 s, une série |
| Décodage | 0,3 à 0,8 s par jeton ; 0,29 s à 2 400 jetons |
| Pic de mémoire à 2 400 jetons | 18,0 Gio |

**Lecture pour Q6** : une inférence CellGemma tourne sur le poste de travail,
un portable de 32 Gio de mémoire sans GPU, sans dépense. Aucune ressource
distante n’est nécessaire pour cet ordre de grandeur.

**Limites** : ce sont des ordres de grandeur sur un portable sous charge
continue, avec une variation proche d’un facteur deux entre séries. Les
entrées mesurées sont courtes. Une requête CellGemma réelle comporte une
cellule de référence et une prédiction de base, chacune sous forme d’une
liste classée de 1 000 gènes, plus la phrase de graphe de connaissances.
L’estimation de 2 350 jetons en médiane écrite le 10 décembre était fausse :
elle comptait un jeton par gène, le tokenizer en compte deux. Les requêtes de
l’essai à blanc vont d’environ 4 200 à 4 900 jetons. La mesure du 10 décembre,
une seule série à 2 400 jetons, ne couvre donc pas cette longueur.

**Budget d’une évaluation Q4 sur ce poste** : la sortie vise environ 1 000
gènes signés, soit 2 000 jetons, limite retenue le 10 décembre. Une requête
prend environ 40 min sur le poste, et non 8 à 14 min comme estimé d’abord :
80 requêtes demanderaient plus de 50 h. Décision du 10 décembre au soir : le
passage unique se fait sur Kaggle, avec deux GPU T4 gratuits, en gardant
l’échantillon de 40 perturbations. Le contrôle du 11 décembre y mesure 83 et
282 s par requête. L’intervalle de confiance sera plus large qu’avec toutes
les perturbations.

## Essai à blanc de Q4, 11 décembre

Dix perturbations de développement sur `batch1`, une requête chacune, selon le
[protocole Q4](PROTOCOLE-Q4.md). Les dix sorties sont lisibles : Q4 est donc
mesurable à ce stade. Aucun lot de test n’a été lu.

| Décodeur | Corrélation moyenne |
| --- | --- |
| `vcc` | **0,38** |
| `k562` | 0,34 |
| `rpe1` | 0,33 |
| `hepg2` | 0,32 |
| `jurkat` | 0,30 |
| `norman` | 0,28 |
| Référence simple | **0,80** |

**Décodeur retenu pour le passage unique : `vcc`**, selon la section 7 du
protocole.

| Perturbation | Jetons générés | r référence | r CellGemma (`vcc`) |
| --- | --- | --- | --- |
| MCRS1 | 2000 | 0,59 | 0,14 |
| SRP19 | 1103 | 0,81 | 0,52 |
| ARNT2 | 2000 | 0,84 | 0,55 |
| NR2F2 | 2000 | 0,84 | 0,38 |
| PPAT | 2000 | 0,85 | 0,45 |
| LARP7 | 2000 | 0,77 | 0,35 |
| ALG12 | 2000 | 0,89 | 0,38 |
| EIF2B2 | 2000 | 0,66 | 0,27 |
| HMGCR | 2000 | 0,87 | 0,40 |
| OR2T5 | 2000 | 0,89 | 0,32 |

**Résultat négatif sur le développement** : CellGemma est sous la référence
pour les dix perturbations.

**Contrôle du décodage**, exploratoire et sans valeur de décision : notre code
suit celui de la fiche du modèle. Le résidu prédit est environ trois fois trop
ample, mais réduire son amplitude ne suffit pas. Multiplié par 1, 0,25, 0,10
ou 0,05, il reste sous la référence pour les dix perturbations. Son signe est
juste dans 45 % des cas et sa corrélation avec l’écart réel à la référence est
de −0,04.

**Limites** : dix perturbations, un seul tirage, un seul lot. La référence est
avantagée ici, car elle est calculée avec le lot 1 et ces dix perturbations ;
ce ne sera pas le cas sur le test. La fiche du modèle prévient que les
décodeurs se transfèrent mal d’une technique de mesure à l’autre, et aucun ne
couvre A549.

## Résultat de Q4 sur le test, 13 décembre

Passage unique selon le [protocole Q4](PROTOCOLE-Q4.md) : 40 perturbations, deux
lots de test, 80 requêtes terminées sur 80, aucun échec. Le score a été calculé
une fois.

| Mesure | Valeur | IC à 95 % |
| --- | ---: | ---: |
| **Principale** : écart moyen de corrélation, CellGemma − référence | **−0,32** | −0,36 à −0,28 |
| Secondaire : signature sans décodeur | 0,00 | −0,03 à 0,04 |

La référence simple atteint une corrélation moyenne de 0,67, CellGemma environ
0,35. CellGemma dépasse la référence pour une perturbation sur 40, SLU7 (+0,14).

**Décision selon la section 9 du protocole : pivot.** Il aurait fallu une borne
basse au-dessus de zéro. Les moteurs 1 et 2 passent.

**Lecture** : la mesure principale a un biais connu. Sur le développement, une
liste parfaite de 1 000 gènes donne déjà −0,15. Ce biais ne suffit pas à
expliquer la signature, calculée sans décodeur : elle ne montre aucun lien
détectable avec l’écart réel à la référence.

**Limites** :

- les 80 sorties sont coupées à la limite de 2 000 jetons fixée d’avance ;
  toutes répètent au moins un gène et 13 contiennent des fragments isolés ;
- un seul tirage par requête, une lignée, des extinctions de gènes ;
- ce résultat ne dit rien d’une réponse clinique ou d’un médicament.

Empreintes SHA-256, fichiers gardés hors du dépôt : sorties
`63223cc5a650cf0372da2aef1c7d4434fb09545b7d1e5a8e7a01b510357f7e49`, requêtes
`f087402843e91b1eea435001c86df4be95c405d9faf506fbee16b96286e8e764`. Code du
score : commit `3554fb4`. Le fichier de score signale des modifications locales
dans `src/` ; elles portaient sur d’autres scripts, pas sur ceux de Q4.

## Recouvrement des gènes de test avec les cribles du réglage fin, 11 décembre

Analyse secondaire de la section 11 du [protocole Q4](PROTOCOLE-Q4.md), sans
valeur de décision. Elle compte les gènes de test ciblés dans les cribles
cités par CellGemma. Les fichiers sont dans le [registre](../SOURCES.md).

| Crible | Gènes ciblés | Parmi les 40 gènes de test |
| --- | ---: | ---: |
| Replogle, K562, gènes essentiels | 2 058 | 26 |
| Replogle, RPE1, gènes essentiels | 2 394 | 29 |
| Les deux précédents réunis | | 29 |
| Replogle, K562, échelle du génome | 9 867 | 38 |
| Norman, K562, activation | 109 | 0 |

**Lecture** : la plupart des gènes testés ont déjà été éteints dans un crible
cité par CellGemma. Le test porte donc sur une lignée et une modalité
inédites, pas sur des gènes inédits.

**Limites** : le rapport ne publie pas la liste exacte des gènes
d’entraînement et en réserve une partie pour son propre test. Ces nombres
sont donc un maximum probable pour les cribles comptés. Les cribles HepG2,
Jurkat et Virtual Cell Challenge ne sont pas comptés.

## Statut des moteurs 1 et 2, 11 décembre

**Les moteurs 1 et 2 passent** les critères de Q7 fixés dans le
[plan du sprint](SPRINT-10J.md). Ce statut est arrêté avant de connaître le
score de Q4.

| Critère de Q7 | Constat du 11 décembre |
| --- | --- |
| Un VCF synthétique est traité de bout en bout | HbS : oui. PAH : le VCF sert de contrôle d’entrée, l’annotation vient d’une requête par identifiant. |
| La piste donne la source, la version et le niveau de preuve | Oui pour les deux : ClinVar, Ensembl VEP et AlphaMissense, Open Targets. |
| Un second cas renvoie « données insuffisantes » | Oui pour les deux VCF incomplets, avec le code 0. |
| Entrées, sorties, temps, mémoire et limites consignés | Oui, plus haut dans ce document ; temps et mémoire mesurés sur HbS. |

**Réserve** : deux variants connus, choisis d’avance, avec des réponses
archivées et des pistes rédigées dans le code. Ce résultat montre que chaque
preuve est traçable. Il ne montre pas que les moteurs trouvent des pistes
nouvelles, ni qu’ils en classent.

## Comparaisons à conserver dans la note de décision

| Référence | Ce qu'elle vérifie | Portée du résultat |
| --- | --- | --- |
| ClinVar sur l'allèle normalisé | Concordance ou discordance d'une prédiction AlphaMissense avec la classification germinale archivée. | Deux variants publics choisis pour vérifier le contrôle des sources. |
| Requête Open Targets à partir du gène seul | Contribution du score au résultat de la jointure actuelle. | Les requêtes sont identiques. La valeur ajoutée du score pour classer des pistes reste ouverte. |
| Réponse moyenne pour CellGemma | Écart de performance expérimentale à une référence simple, selon le protocole de Q4. | Protocole figé. Passage unique fait : CellGemma est sous la référence, −0,32 en moyenne. |

## Preuves et résultats détaillés

- [Plan et critères de décision](SPRINT-10J.md)
- [Revue des technologies, cas HBB et PAH](../REVUE-TECHNOLOGIES.md)
- [Audit d'admissibilité de CellGemma](../CONTAMINATION.md)
- [Registre des versions et empreintes](../SOURCES.md)
- [Essais PharmCAT et mesures locales](../../README.md#essai-de-charge-du-matcher)
