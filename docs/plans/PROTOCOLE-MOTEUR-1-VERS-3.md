# Protocole — première brique mécanistique, du moteur 1 vers le moteur 3

Écrit le 17 décembre 2026, **avant** toute exécution de Human-GEM ou de COBRApy.
Aucun calcul de flux n'a été fait à cette date. Ce document fixe les cas, la
règle de traduction, la référence simple et le critère de cohérence, pour qu'ils
ne puissent pas être choisis après avoir vu un résultat.

Cadre général : [ARCHITECTURE.md, section 5.1](../ARCHITECTURE.md#51-première-brique--contraintes-du-moteur-1-vers-le-moteur-3).

## 1. Ce que cette brique fait, et ce qu'elle ne prouve pas

Le moteur 1 établit qu'un variant entraîne une perte de fonction. Cette brique
traduit cette perte en **contrainte sur les réactions que l'enzyme catalyse**,
puis laisse le modèle métabolique en calculer les conséquences sur les flux.

**Ce que la première vérification est.** Un test d'intégration : les deux moteurs
se parlent, et la conséquence calculée correspond à la conséquence connue.

**Ce qu'elle n'est pas, et il faut l'écrire avant de commencer.** Ce n'est **pas**
une mesure de capacité prédictive. La conséquence connue est déjà dans le modèle
par construction : la réaction y figure, son substrat et son produit aussi.
Vérifier que couper la réaction empêche le produit n'est pas une prédiction,
c'est un contrôle de plomberie. Le présenter autrement serait exactement la
démonstration artificielle de supériorité que le cadre interdit.

La capacité prédictive, si elle existe, se mesurera ailleurs : sur des
conséquences **non inscrites** dans la réaction touchée — un effet à distance
dans le réseau, que ni la réaction ni son voisinage immédiat ne donnent.

## 2. Ce que le modèle offre réellement

Lu le 17 décembre 2026 sur Human-GEM **v2.2.0**, publiée le 16 décembre 2026.

| Fait | Valeur vérifiée |
| --- | --- |
| Réactions du modèle | 12 677 |
| Réactions portant une règle gène–réaction | 7 512 |
| Réactions **sans** aucune association génique | 5 165, soit 41 % |
| Licence | CC BY 4.0 (`LICENSE.md`) |
| Empreinte `Human-GEM.yml` | `f93cab93…dde0a495` |
| Empreinte `genes.tsv` | `fef873bc…62be74ab` |

**Conséquence à retenir.** Le moteur 1 ne peut contraindre que les 59 % de
réactions qui portent une association génique. Les transports et les échanges
n'en portent pas : une perte de fonction qui les concerne est **hors de portée de
cette brique**, et ce n'est pas un défaut à corriger par une approximation.

## 3. Les cas choisis d'avance

Choisis et commités avant tout calcul, selon la règle de la section 5.1. Le
critère de choix est posé ici : **une enzyme dont la règle gène–réaction ne
nomme que ce gène**, pour que la contrainte soit attribuable sans ambiguïté, et
une maladie métabolique documentée indépendamment du modèle.

| Gène | Ensembl | Réactions | Bornes lues | Maladie documentée |
| --- | --- | ---: | --- | --- |
| PAH | `ENSG00000171759` | `MAR08539` | 0 → 1000, irréversible | Phénylcétonurie |
| FAH | `ENSG00000103876` | `MAR06778` | 0 → 1000, irréversible | Tyrosinémie de type I |
| GALT | `ENSG00000213930` | `MAR04131` | −1000 → 1000, réversible | Galactosémie classique |
| ASS1 | `ENSG00000130707` | `MAR03811` | 0 → 1000, irréversible | Citrullinémie de type I |
| OTC | `ENSG00000036473` | `MAR03809` | −1000 → 1000, réversible | Déficit en OTC |
| G6PD | `ENSG00000160211` | `MAR04304`, `MAR08971` | 0 → 1000 | Déficit en G6PD |

Cinq cas sur six tiennent en une seule réaction ; G6PD en porte deux. Les deux
réactions réversibles (GALT, OTC) sont conservées **exprès** : une contrainte sur
une réaction réversible n'est pas la même opération que sur une irréversible, et
un protocole qui n'en garderait aucune ne le montrerait jamais.

PAH et HBB restent exclus du jeu de l'objectif B comme variants déjà lus. Cette
exclusion ne vaut pas ici : ce protocole ne mesure aucun classement, et la
réutilisation de PAH y est un avantage — c'est le cas le mieux documenté du dépôt.

## 4. La règle de traduction, sans paramètre libre

1. Le moteur 1 rend une perte de fonction établie pour un variant.
2. Les réactions associées au gène sont relevées dans la règle gène–réaction du
   modèle. **Aucune autre réaction n'est touchée.**
3. La contrainte porte sur la borne qui autorise le flux : la borne supérieure
   pour une réaction irréversible, **les deux bornes** pour une réaction
   réversible — n'en contraindre qu'une laisserait le flux passer dans l'autre
   sens, et la perte de fonction ne serait pas modélisée.
4. Aucun poids, aucun seuil ajustable. Le seul nombre qui varie est l'activité
   résiduelle de la section 5, et il varie par balayage, pas par réglage.

## 5. L'activité résiduelle : un balayage, pas une valeur

Une perte de fonction n'est presque jamais une activité nulle. Poser la borne à
zéro est une **hypothèse**, pas une mesure.

La contrainte est donc appliquée à **0 %, 1 %, 5 %, 10 %, 25 % et 50 %** de la
borne initiale, et le résultat est publié comme une courbe, jamais comme un
point. Les six valeurs sont fixées ici et ne seront pas choisies après coup.

Si la conséquence annoncée n'apparaît qu'à 0 %, c'est **écrit comme tel** : cela
veut dire que la conclusion tient à l'hypothèse la plus forte, et ce n'est pas
un résultat robuste.

## 6. La référence simple à battre

Le cadre demande une référence simple pour chaque composante. Ici, elle ne peut
pas être un autre modèle : elle doit être la version **sans calcul de flux** de
la même question.

**Référence : l'atteignabilité dans le graphe.** Le modèle est un graphe de
réactions et de métabolites. Couper une réaction, puis regarder quels métabolites
cessent d'être atteignables, se fait sans programmation linéaire. Si le calcul de
flux ne dit rien de plus que cette lecture de graphe, alors la brique mécanistique
**n'apporte rien** sur ces cas, et il faut l'écrire ainsi.

Ce que le calcul de flux peut apporter en plus, et qui sera mesuré comme tel :
une conséquence **quantitative** là où le graphe ne rend qu'un oui ou un non, et
un effet sur une réaction que le graphe laisse atteignable par une autre voie.

**Deux choix qui auraient pu être des réglages, et qui n'en sont pas.**

- *L'ensemble de départ.* Ce sont les métabolites que **le modèle lui-même**
  déclare échangeables avec l'extérieur, relevés dans ses réactions d'échange. Le
  composer à la main reviendrait à décider du résultat : un départ généreux rend
  tout atteignable et aucune coupure ne perd rien ; un départ pauvre fait perdre
  tout à n'importe quelle coupure.
- *La sévérité du parcours.* Une réaction n'avance que si **tous** ses substrats
  sont déjà atteignables. La variante permissive, qui n'en exige qu'un, rend
  presque tout le réseau atteignable et ne distingue plus rien. Une référence qui
  ne distingue rien est une référence qu'on bat sans rien apporter.

La référence est écrite dans `src/moteur3_reference_graphe.py`, en fonctions
pures, et testée dans `tests/test_moteur3_reference_graphe.py` — notamment sur le
point qui décide de sa valeur : **une voie de contournement empêche la perte**.
Sans ce comportement, la référence annoncerait des pertes partout et le calcul de
flux paraîtrait meilleur qu'il n'est.

## 7. Ce qui compte comme cohérence biologique, défini avant de regarder

Pour chaque cas, la conséquence attendue est écrite **avant** le calcul, et elle
vient de la littérature, pas du modèle. Un résultat qui ne la reproduit pas est
publié comme un échec de la brique, non réinterprété.

Trois issues sont possibles et les trois seront publiées :

- la conséquence connue est reproduite ;
- elle ne l'est pas — défaut de la traduction, du modèle, ou des deux ;
- le modèle rend une conséquence **supplémentaire**, non documentée. Celle-ci
  n'est **pas** comptée comme une réussite : elle est une hypothèse à vérifier
  ailleurs, et la présenter comme une découverte serait précisément l'erreur que
  ce protocole existe pour empêcher.

## 8. Les conséquences attendues, écrites avant le calcul

Écrites le 17 décembre 2026, avant toute exécution. Elles viennent de l'activité
catalytique déclarée par **UniProt** pour chaque enzyme, source indépendante de
Human-GEM, et non du modèle. Les accessions et les identifiants de maladie sont
ceux d'UniProt.

**Contrôle préalable, fait avant d'écrire ce tableau.** Pour les six cas, la
réaction du modèle a été comparée à l'activité catalytique d'UniProt,
métabolite par métabolite : **les six concordent**. Deux réactions sont écrites
dans le modèle **en sens inverse** de la convention d'UniProt — GALT (`MAR04131`)
et OTC (`MAR03809`) — et toutes deux sont réversibles. Le sens d'écriture est une
convention, mais il rend la section 4 obligatoire et non facultative : sur une
réaction réversible, contraindre une seule borne laisserait le flux passer dans
l'autre sens.

| Gène | Réaction du modèle | Conséquence attendue, de source indépendante |
| --- | --- | --- |
| PAH (`P00439`, MIM 261600) | `MAR08539`, irréversible | L'hydroxylation de la phénylalanine en tyrosine cesse. La tyrosine n'est plus produite à partir de la phénylalanine et devient conditionnellement essentielle. |
| FAH (`P16930`, MIM 276700) | `MAR06778`, irréversible | La dernière étape de la dégradation de la tyrosine cesse : l'acétoacétate et le fumarate n'en sont plus issus, et le fumarylacétoacétate n'est plus consommé. |
| GALT (`P07902`, MIM 230400) | `MAR04131`, **réversible** | L'échange entre galactose-1-phosphate et glucose-1-phosphate cesse : le galactose ne rejoint plus la glycolyse par cette voie. |
| ASS1 (`P00966`, MIM 215700) | `MAR03811`, irréversible | Le cycle de l'urée est interrompu à la formation de l'argininosuccinate ; la citrulline n'est plus consommée par cette voie. |
| OTC (`P00480`, MIM 311250) | `MAR03809`, **réversible** | Le cycle de l'urée est interrompu une étape plus tôt, entre carbamoyl-phosphate, ornithine et citrulline. |
| G6PD (`P11413`, MIM 300908) | `MAR04304` **et** `MAR08971`, irréversibles | La branche oxydative de la voie des pentoses phosphates cesse : le NADPH n'est plus produit par cette voie. |

**Le cas G6PD est gardé pour ce qu'il met à l'épreuve.** Ses deux réactions ont
la **même stœchiométrie dans deux compartiments**. Si la règle de traduction n'en
contraignait qu'une, l'autre compenserait et la conséquence attendue
n'apparaîtrait pas. C'est donc le cas qui teste la règle elle-même, et non le
modèle : s'il échoue, la faute est dans notre traduction.

**Ce que ces six lignes ne sont pas.** Ce ne sont pas des prédictions. Chacune
découle de la réaction inscrite dans le modèle, pour la raison donnée à la
section 1. Elles servent de contrôle : si l'une d'elles n'est **pas** reproduite,
la brique est défaillante. Qu'elles le soient toutes ne démontre aucune capacité
prédictive.

## 9. Abstention

Les règles de sortie du projet s'appliquent sans changement. Un gène absent du
modèle, une règle gène–réaction nommant plusieurs gènes de façon ambiguë, ou une
réaction sans association génique donnent **`InsufficientData`** : une abstention
en JSON, code de sortie 0. Aucune approximation n'est substituée à une donnée
manquante.

## 10. Ce que ce protocole ne mesure pas

- La capacité prédictive du moteur 3, pour la raison donnée à la section 1.
- La part d'activité résiduelle réelle d'un variant donné : elle est balayée,
  pas estimée.
- Les 41 % de réactions sans association génique.
- Les effets hors métabolisme : régulation, transcription, signalisation.
- Toute conséquence clinique. Recherche seulement : aucune sortie n'est une
  prescription, une dose ou un diagnostic.

## 11. Licences, avant toute distribution

- **Human-GEM** : CC BY 4.0, lue sur `LICENSE.md` le 17 décembre 2026.
- **COBRApy** : **double licence**, `LGPL-2.0-or-later OR GPL-2.0-or-later`.
- **Ses dépendances, elles, ne sont pas libres de contrainte.** `cobra` 0.32.1
  exige **`swiglpk`**, en **GPL-3.0**, directement et via `optlang`. Pour un usage
  recherche local, aucune obligation n'est déclenchée. Pour une distribution, la
  contrainte existe et vient de là, non de COBRApy. Le détail, les deux
  corrections de la journée et la voie sans GPL sont dans
  [ARCHITECTURE.md](../ARCHITECTURE.md#51-première-brique--contraintes-du-moteur-1-vers-le-moteur-3).
- **L'étape 6 attend donc un arbitrage** : installer COBRApy, ou écrire l'analyse
  de flux sur `scipy.optimize.linprog`. Les deux font le même calcul ; elles ne
  laissent pas la même trace dans une distribution.
- Les deux sont enregistrés dans [SOURCES.md](../SOURCES.md) avec leur empreinte.
  Au 17 décembre 2026, **aucun des deux n'a été installé ni exécuté**.

## 12. Ordre des travaux

1. Lecture du modèle et relevé des réactions des six cas, sans calcul. **Fait** :
   sections 2 et 3.
2. Écriture des conséquences attendues, sources à l'appui, avant le calcul.
   **Fait** : section 8, avec le contrôle de concordance entre le modèle et
   UniProt, métabolite par métabolite.
3. Référence d'atteignabilité dans le graphe, sans programmation linéaire.
   **Écrite et testée** : `src/moteur3_reference_graphe.py`. Elle a été écrite
   **avant** tout calcul de flux, pour qu'on ne puisse pas la définir après avoir
   vu ce que le flux rend.
4. **Exécution de la référence sur le modèle réel. Faite**, et son résultat
   oblige à corriger ce protocole : voir la section 13.
5. Choix, commité avant tout calcul de flux, de cas où la référence parle.
   **Fait** : section 14.
6. Premier calcul de flux, balayage de l'activité résiduelle compris.
7. Publication des trois issues de la section 7, y compris les échecs.

L'étape 6 est la prochaine, et c'est la première qui demande d'installer COBRApy.
Elle ne demande ni GPU, ni compte, ni dépense.

## 13. Amendement du 17 décembre 2026 — cinq cas sans perte et une exception

La référence de la section 6 a été exécutée sur Human-GEM v2.2.0, avant tout
calcul de flux. Elle donne un résultat qui oblige à corriger la conception de ce
protocole, et la correction est écrite ici plutôt que passée sous silence.

**Ce que la lecture du modèle donne.** 11 023 réactions internes et 1 654
métabolites d'échange, qui forment l'ensemble de départ. La somme vaut exactement
les 12 677 réactions annoncées à la section 2 : la lecture ne perd rien. Sur le
réseau intact, **7 495 métabolites sont atteignables**, et 2 859 gènes sont
associés à au moins une réaction.

**Sur cinq des six cas, la référence ne détecte aucune perte.** Couper la réaction de PAH, FAH,
GALT, ASS1 ou OTC ne rend **aucun** métabolite inatteignable ; couper les deux
réactions de G6PD en rend un seul. La raison est vérifiée, pas supposée : la
tyrosine, par exemple, figure parmi les métabolites d'échange du modèle
(`MAM03101e`), donc elle reste atteignable quoi qu'il arrive à PAH. Retirer ce
seul métabolite du départ n'y change rien non plus — d'autres voies la produisent.

**Ce n'est pas que la référence soit faible.** Sur trente gènes tirés au sort
parmi les 2 859 avec la graine 42, **douze** perdent au moins un métabolite, l'un
d'eux jusqu'à 97. La référence parle donc bien en général. Elle se tait sur cinq de nos
six cas, et c'est une propriété de ces cas, pas de la référence.

**La conséquence, écrite avant le calcul de flux.** Les conséquences attendues de
la section 8 sont **quantitatives** — une voie qui cesse, un métabolite qui
s'accumule — et non topologiques. Sur les six cas :

- la référence détecte une perte pour G6PD. Les cinq autres cas ne montrent aucune perte topologique.
- un résultat de flux sur ces six cas **ne pourra donc pas être présenté comme un
  gain sur la référence simple**. Le prétendre reviendrait à comparer à un
  plancher qui ne joue pas, c'est-à-dire exactement la façon la plus tentante de
  truquer une comparaison ;
- ces six cas restent ce pour quoi ils ont été choisis : un **test d'intégration**
  entre les deux moteurs, conformément à la section 1.

**Ce que cela ajoute à l'ordre des travaux.** Pour qu'une comparaison existe, il
faut des cas où la référence parle. Ils existent : 40 % des gènes tirés. Le choix
de ces cas devra être fait et commité **avant** tout calcul de flux, et il ne
pourra pas être fait parmi ceux dont on aura vu le résultat.

**Ce qui n'a pas été fait ici.** Aucun calcul de flux, aucune installation de
COBRApy. Seule la référence, qui ne demande pas de programmation linéaire, a été
exécutée.

## 14. Le jeu de comparaison, fixé avant tout calcul de flux

La section 13 a établi qu'une comparaison avec la référence demande des cas où
elle parle. Ils sont choisis ici, et ce choix est commité **avant** le premier
calcul de flux.

**D'où viennent les candidats.** Les gènes qui satisfont trois conditions à la
fois : ils portent au moins un variant `LP/P` dans `humsavar.txt`, leur maladie
se convertit en identifiant MONDO, et ils sont associés à au moins une réaction
de Human-GEM. Il y en a **980**. La référence a été exécutée sur chacun :
**450 perdent au moins un métabolite**, soit 46 %, la médiane des pertes étant
de 6 métabolites.

**Deux filtres, aucun qui regarde un résultat de flux — il n'en existe pas.**

1. **Une seule réaction par gène**, comme à la section 3 : au-delà, la contrainte
   n'est plus attribuable à une enzyme. Il reste **98 gènes**.
2. **La référence doit perdre au moins un métabolite**, sans quoi il n'y a rien à
   comparer.

**Ce filtre relève la barre.** Il garde précisément les cas que la référence
attrape déjà. Un gain du calcul de flux y est donc **plus difficile** à obtenir,
pas plus facile. C'est voulu : un jeu choisi là où la référence se tait aurait
donné un gain sans valeur.

**Vingt cas tirés avec la graine 42**, parmi les 98. Vingt est le nombre déjà
retenu pour la liste candidate de l'objectif B, et c'est le nombre de cas qu'on
peut documenter un par un dans la fenêtre. Le tirage est reproductible par
`draw_comparison_set` et testé.

| Gène | Ensembl | Métabolites perdus par la référence |
| --- | --- | ---: |
| ALG1 | `ENSG00000033011` | 93 |
| ALG13 | `ENSG00000101901` | 94 |
| C1GALT1C1 | `ENSG00000171155` | 15 |
| COLGALT1 | `ENSG00000130309` | 2 |
| COQ2 | `ENSG00000173085` | 6 |
| DCT | `ENSG00000080166` | 3 |
| GCLC | `ENSG00000001084` | 1 |
| GLE1 | `ENSG00000119392` | 1 |
| GLRX5 | `ENSG00000182512` | 1 |
| GUCY2C | `ENSG00000070019` | 3 |
| HPDL | `ENSG00000186603` | 1 |
| NUP62 | `ENSG00000213024` | 1 |
| PGM3 | `ENSG00000013375` | 1 |
| POLG | `ENSG00000140521` | 2 |
| POLH | `ENSG00000170734` | 2 |
| PRPS1 | `ENSG00000147224` | 7 |
| SEPHS1 | `ENSG00000086475` | 1 |
| SLC39A14 | `ENSG00000104635` | 3 |
| SLC41A1 | `ENSG00000133065` | 1 |
| UROS | `ENSG00000188690` | 7 |

**Le prix de la cécité du tirage, écrit plutôt que caché.** Plusieurs gènes tirés
ne sont pas des enzymes métaboliques : POLG et POLH sont des polymérases, GLE1 et
NUP62 des nucléoporines. Ils figurent dans Human-GEM pour des réactions liées aux
nucléotides. Les retirer parce qu'ils « n'ont pas l'air métaboliques » serait un
choix à la main sur le jeu d'évaluation, et le tirage perdrait sa valeur. Ils
sont donc gardés, et l'étrangeté de certains cas fait partie du résultat.

**Aucun cas n'est remplacé.** Un cas sur lequel le calcul de flux échoue est
compté comme une abstention selon la section 9, pas retiré du jeu. Ce jeu ne sera
ni étendu ni retiré après avoir vu un résultat ; le changer demanderait un
amendement daté **et** un nouveau tirage.

## 15. Traçabilité

- Human-GEM v2.2.0, empreintes de `Human-GEM.yml` et `genes.tsv` dans
  [SOURCES.md](../SOURCES.md), inscrites avant toute exécution.
- Les chiffres de la section 2 et les réactions de la section 3 ont été relevés
  par lecture directe du modèle, hors du dépôt. Aucun flux n'a été calculé.
- Activités catalytiques et maladies de la section 8 : fiches UniProt `P00439`,
  `P16930`, `P07902`, `P00966`, `P00480`, `P11413`, lues le 17 décembre 2026 par
  l'interface publique, sans jeton ni adresse de contact.
- Référence d'atteignabilité : `src/moteur3_reference_graphe.py`, fonctions
  pures, testée dans `tests/test_moteur3_reference_graphe.py`. Le module ne lit
  aucun fichier et n'interroge aucune interface.
- Chiffres de la section 13 : obtenus par
  `python -m src.moteur3_reference_graphe` sur `Human-GEM.yml`, dont l'empreinte
  est dans [SOURCES.md](../SOURCES.md). Aucun flux n'a été calculé.
- Jeu de comparaison de la section 14 : `draw_comparison_set` dans
  `src/moteur3_reference_graphe.py`, testé. Les 980 candidats viennent du
  croisement de `humsavar.txt`, des correspondances MONDO et des règles
  gène–réaction du modèle, tous trois recensés dans [SOURCES.md](../SOURCES.md).
- Les données restent hors du dépôt.

## 16. Précision du 17 décembre avant le calcul des flux

Correction du décompte au §13. Le jeu du §14 comporte déjà vingt comparateurs
sélectionnés sur la présence d'une perte topologique. Un résultat sur ce groupe
ne se généralise pas à tous les gènes. Les six cas initiaux restent destinés
à l'intégration. L'absence de perte topologique est une sortie calculée et
ne signifie pas que les données manquent.

Pour chaque cas, consigner le gène, les réactions, les deux bornes, le sens,
la version du modèle et les hypothèses transmises par le moteur 1. Le moteur 3
retourne le profil par activité résiduelle, la faisabilité de chaque scénario
et les contradictions éventuelles. Une conclusion qui change avec l'activité
doit être signalée comme dépendante de cette hypothèse. Si aucune contrainte
défendable ne peut être établie, rendre « données insuffisantes ». Ces sorties
ne déterminent aucune activité individuelle. Aucun flux n'a été calculé ici.

## 17. Précontrôle du 18 décembre 2026 — traduction des bornes

Le [précontrôle](../../src/precontrole_moteur_1_3.py) utilise uniquement les six
cas du §3. La perte de fonction est imposée comme hypothèse synthétique.
Le moteur 1 ne l’a pas établie sur ces cas. Aucun score de pathogénicité
ne suffit à activer la traduction. Le contrôle vérifie l’empreinte du
modèle, les identifiants, les règles géniques et les deux bornes initiales.

Commande avec une copie locale du [modèle inscrit au registre](../SOURCES.md).

```text
python -B -m src.precontrole_moteur_1_3 --modele CHEMIN/Human-GEM.yml
```

Le 18 décembre, les six correspondances ont été retrouvées sur Human-GEM
2.2.0. Les sept réactions concordent avec le §3. Le rapport contient
36 scénarios et 42 paires de bornes modifiées, chaque scénario repartant
des bornes initiales. À 5 %, GALT et OTC ont chacune les bornes [−50, 50].
Pour G6PD, les deux réactions passent simultanément à [0, 50].
Une attribution ambiguë empêche de produire une contrainte partielle.

Ces nombres sont des limites autorisées dans le modèle. Ils ne mesurent
ni flux réalisé ni activité biologique. Un flux initial déjà inférieur à
une borne réduite pourrait rester inchangé. Le calcul de flux, le retour
vers le moteur 1 et l’évaluation de la cohérence restent ouverts. Le
précontrôle n’utilise ni les vingt comparateurs ni le tirage généraliste.

## 18. Plan du premier calcul de flux, fixé le 18 décembre 2026

**Périmètre.** Les six témoins d’intégration du §3, sans les vingt
comparateurs et sans les tirages de classement. Ce contrôle vérifie la
traduction d’une hypothèse de perte de fonction. Il ne valide ni une
prédiction individuelle ni une supériorité.

**Choix de calcul.** Utiliser les archives SciPy et NumPy du
[registre](../SOURCES.md) avec [linprog et HiGHS](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html).
Lire la matrice stœchiométrique complète de la version scellée, échanges
compris. Conserver toutes les bornes du modèle en dehors des réactions
visées. Aucune hypothèse de tissu, de croissance ou de milieu supplémentaire.
Imposer S v = 0. Pour chaque réaction visée, minimiser puis maximiser son
flux séparément, sur le réseau intact puis aux six niveaux du §5. Appliquer
les deux contraintes G6PD simultanément. Les extrema ne sont pas
nécessairement réalisables ensemble.

**Mesure d’intégration.** Compter les cas où, pour chaque réaction visée,
un flux non nul est possible dans le sens décrit par UniProt sur le modèle
intact et impossible après contrainte à 0 %. Sens inverse pour GALT et OTC,
direct pour les autres. Tolérance numérique absolue de 10⁻⁷. Un cas déjà
bloqué sur le réseau intact est non informatif. S’il reste un flux après
blocage, le contrôle échoue. Si le solveur échoue, si une contrainte est
ambiguë ou si le résidu maximal de bilan ou le dépassement de borne excède
la tolérance, le cas est non mesurable. Publier les six statuts et conserver
tous les intervalles par niveau, y compris les résultats négatifs.

**Retour vers le moteur 1.** Restituer la faisabilité et les niveaux où le
sens attendu devient impossible. Signaler si cette conclusion dépend de
l’hypothèse extrême à 0 %. Une plage de flux réalisables ne prédit ni le
flux effectivement réalisé ni une concentration. Le blocage imposé est un
contrôle technique. Les conséquences systémiques du §8 restent à vérifier.
Comparer descriptivement avec la référence topologique du §13, dont
l’indicateur de perte est différent. Aucune mesure de supériorité entre
ces deux quantités n’est permise.
