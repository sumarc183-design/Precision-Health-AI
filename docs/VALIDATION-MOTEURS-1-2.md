# Dossier de validation des moteurs 1 et 2

État au 15 décembre 2026. Ce dossier répond au
[critère Q7](plans/SPRINT-10J.md#q7--quels-critères-doit-franchir-le-prototype-au-31-janvier-) :
consigner les entrées, les sorties attendues et observées, le temps, la
mémoire et les limites de couverture.

Il ne vaut que pour les parcours décrits ici, sur deux allèles connus et des
réponses publiques archivées. **Aucune donnée de patient réel n'intervient, à
aucune étape.** Aucune sortie n'est une recommandation, une dose ou un
diagnostic.

## Ce que ces deux moteurs font ici

| Moteur | Ce qui est exécuté |
| --- | --- |
| 1 — Comprendre | Annoter un allèle avec Ensembl VEP et AlphaMissense, puis comparer la prédiction à la classification ClinVar du même allèle normalisé. |
| 2 — Sélectionner | Tirer l'identifiant du gène de la réponse VEP vérifiée, puis restituer les associations gène–maladie d'Open Targets avec leur version et leurs scores par source. |

## Entrées

Les VCF synthétiques et l'observation biologique fictive sont produits par
`python -m src.check_annotation_demo [--pah] --vep-query`. Les empreintes
ci-dessous ont été recalculées le 15 décembre 2026 et correspondent à celles
du [registre](SOURCES.md) : les générateurs sont reproductibles.

| Entrée | Contenu | SHA-256 |
| --- | --- | --- |
| `annotation_synthetique_hbs.vcf` | GRCh38 `11:5227002 T>A`, génotype fictif `0/1` | `9e59f3ce8b8cc5b02cdc2340611d5d447711388624e8f61914ea9170a8b4ee87` |
| `annotation_synthetique_hbs_incomplet.vcf` | même locus, génotype `./.` | `6afa038dd08c2a2e5c90a29f0ffbd07e9ce469350bb86bda8dcdbaebea04f65b` |
| `annotation_synthetique_pah.vcf` | GRCh38 `12:102840493 G>A`, génotype fictif `0/1` | `cc68752c262785e58758a77907fd72156d5da0c40d5b4da9a711b445d8f12673` |
| `annotation_synthetique_pah_incomplet.vcf` | même locus, génotype `./.` | `45bf32de766c797fcb119b6d279c57aa07372984ed739847fad95f3263eea484` |
| `annotation_synthetique_hbs_bio.json` | fraction HbS fictive, schéma 1 | `dcef0a5abd67c0345b189b523b3ad84bcf29253ff358ca538e34ab8700a8eeb6` |

Les réponses publiques archivées sous `data/`, leurs versions, leurs licences
et leurs empreintes sont tenues dans le [registre des sources](SOURCES.md). Le
code vérifie chaque empreinte avant de s'en servir et annonce sur stderr le
mode de vérification retenu, brut ou normalisé.

## Sorties attendues et observées

Les sorties observées sont celles du 15 décembre 2026, après l'alignement du
parcours PAH sur les coordonnées de son VCF.

| Cas | Commande | Sortie attendue | Sortie observée |
| --- | --- | --- | --- |
| HbS, piste | `--hypothesis complet` | Une piste de recherche, avec la classification et le statut de revue ClinVar, la prédiction AlphaMissense et un contexte Open Targets versionné. | `piste de recherche`. ClinVar `VCV000015333.185`, **Pathogenic**, « criteria provided, multiple submitters, no conflicts ». AlphaMissense `likely_benign` à 0,2229, donc **discordance**. Open Targets 26.09, drépanocytose `MONDO_0011382`, score 0,8128. |
| HbS, génotype manquant | `--hypothesis incomplet` | Abstention avant tout chargement d'archive. | `données insuffisantes`, motif « génotype synthétique manquant ou non reconnu. », code 0. |
| HbS, observation biologique | `--hypothesis complet --include-synthetic-lab` | La même piste, l'observation fictive dans un champ distinct, le niveau de preuve inchangé. | Identique au premier cas, plus `contexte_biologique_synthetique`. |
| PAH, piste | `--pah --hypothesis complet` | Une piste de recherche construite sur les coordonnées du VCF. | `piste de recherche`. ClinVar `VCV000000577.156`, **Pathogenic**, « reviewed by expert panel ». AlphaMissense `likely_pathogenic` à 0,9182, donc **concordance de catégorie**. Open Targets 26.09, phénylcétonurie `MONDO_0009861`, score 0,8932. |
| PAH, génotype manquant | `--pah --hypothesis incomplet` | Abstention avant tout chargement d'archive. | `données insuffisantes`, même motif, code 0. |
| Preuves de l'allèle seules | `--pah-evidence` | La comparaison des deux sources, sans contexte de gène. | `concordance de catégorie`. |
| Liaison gène–maladie | `--synthetic` | Le gène, son identifiant Ensembl et les associations annoncées. | `HBB`, `ENSG00000244734`, 18 annotations avec score, 552 associations annoncées et les 3 demandées dans la réponse. |
| Installation incomplète | `--hypothesis complet` sans `data/` | Arrêt nommant le fichier absent, rien sur la sortie standard. | « Installation incomplète : fichier `annotation_synthetique_hbs.vcf` absent de data/. » sur la sortie d'erreur, code 1. Vérifié le 15 décembre ; renvoyait auparavant une abstention et le code 0. |

La discordance sur HbS est un résultat, pas un défaut : les deux sources sont
restituées avec leur niveau de preuve, et c'est au lecteur de trancher.

## Temps et mémoire

Mesure du 15 décembre 2026 par `python -m src.measure_annotation_demo`, sur le
PC Windows sans GPU. Chaque cas tourne dans son propre processus, le pic de
mémoire résidente étant cumulatif sur la vie d'un processus. Une exécution de
chauffe précède les trois exécutions mesurées. Le pic est lu sur le processus
lui-même par `GetProcessMemoryInfo` : après la fin d'un processus, Windows ne
rend plus la valeur, et un échantillonnage depuis l'extérieur manque les pics
courts.

| Cas | Temps écoulé | Pic de mémoire |
| --- | ---: | ---: |
| `hbs-piste` | 22,2 à 23,9 ms | 19,4 à 19,5 Mio |
| `hbs-manquant` | 20,9 à 22,2 ms | 19,2 à 19,4 Mio |
| `hbs-observation` | 23,9 à 25,4 ms | 19,4 à 19,6 Mio |
| `hbs-liaison` | 22,0 à 24,5 ms | 19,3 à 19,4 Mio |
| `hbs-preuves` | 23,1 à 27,7 ms | 19,5 à 19,6 Mio |
| `pah-piste` | 22,2 à 22,6 ms | 19,3 à 19,4 Mio |
| `pah-manquant` | 20,7 à 22,0 ms | 19,0 à 19,3 Mio |
| `pah-preuves` | 22,4 à 24,2 ms | 19,4 à 19,4 Mio |

Les huit parcours tiennent dans la même plage, 20,7 à 27,7 ms et 19,0 à
19,6 Mio, et rendent tous le code 0. **Ces durées ne comprennent pas le
démarrage de l'interpréteur.** Mesuré à part, le processus complet
`python -m src.check_annotation_demo --hypothesis complet` prend 87 à 89 ms,
dont une vingtaine pour le parcours lui-même. Les relevés du 9 décembre portés
au [point de sprint](plans/POINT-SPRINT.md), 131,4 à 160,0 ms, comptaient ce
démarrage et un échantillonnage de la mémoire toutes les 5 ms : ils ne se
comparent pas terme à terme à ceux de ce tableau.

Les requêtes réseau ne font pas partie de ces mesures. Les parcours lisent les
réponses archivées. La récupération initiale d'une réponse VEP ou Open Targets
dépend du service interrogé et n'a pas été chronométrée.

## Chemin générique, préparé le 15 décembre 2026

Les parcours ci-dessus connaissaient deux allèles écrits en dur. L'étape 4 du
[protocole du locus non préparé](plans/PROTOCOLE-LOCUS-NON-PREPARE.md) demande
que la chaîne accepte un allèle déclaré dans un manifeste **avant** tout
tirage, pour qu'elle
ne puisse pas être ajustée aux loci tirés.

L'option `--locus CAS` lit un allèle et les empreintes attendues de ses trois
réponses dans [`docs/sources/locus-non-prepare.json`](sources/locus-non-prepare.json),
versionné dans le dépôt. Les empreintes restent ainsi vérifiables dans
l'historique, tandis que les réponses elles-mêmes restent sous `data/`, hors du
dépôt. Un champ ou une empreinte absente arrête le parcours **avant tout
chargement**, en nommant ce qui manque.

Deux contrôles établissent que cette généralisation ne change rien :

1. Les treize parcours de HbS et de PAH, sorties comprises, sont identiques
   octet pour octet à ceux de la version précédente du module.
2. Un essai rejoue HbS et PAH **par le manifeste** et compare la sortie à celle
   du chemin écrit en dur, en vérifiant que les archives lues sont bien celles
   du manifeste. Cassé volontairement, cet essai échoue : il porte donc.

Le motif d'abstention d'une piste nomme désormais l'élément qui manque —
allèle sans preuve ClinVar, statut de revue absent, classification hors des
classes pathogènes, ou association Open Targets manquante — là où il annonçait
« preuves insuffisantes pour l'allèle attendu ». Les sorties de HbS et de PAH
ne changent pas : ces deux allèles produisent une piste, pas une abstention.
Le critère d'échec du protocole exige qu'une abstention nomme ce qui manque,
et l'ancien motif ne l'aurait pas permis.

Aucun locus n'est encore déclaré : le manifeste est vide, et le tirage n'a pas
eu lieu.

## Contrat de sortie, établi le 15 décembre 2026

Le point d'entrée mélangeait jusqu'ici trois sorties sans les distinguer par
écrit. Elles sont fixées ici, parce qu'un appelant qui lit le code de retour
doit pouvoir séparer « je ne sais pas » de « l'installation est cassée ».

| Catégorie | Sortie | Code | Exemples |
| --- | --- | ---: | --- |
| **Lacune de preuve** — la chaîne a tout lu et ne peut pas conclure | JSON `{"statut": "données insuffisantes", "motif": …}` sur la sortie standard | 0 | génotype synthétique absent, classification hors des classes pathogènes, aucune maladie déclarée, aucun transcrit MANE Select, aucune prédiction AlphaMissense, annotations désignant plusieurs gènes, cible ou associations Open Targets incomplètes |
| **Incohérence d'intégrité** — ce qui a été lu n'est pas ce qui était attendu | message sur la sortie d'erreur, rien sur la sortie standard | 1 | empreinte SHA-256 incorrecte, archive illisible, gène des annotations différent de celui de la cible Open Targets |
| **Erreur d'usage** — la demande elle-même est mal formée | message d'`argparse` ou équivalent sur la sortie d'erreur | 2 | option inconnue, combinaison d'options refusée, locus non déclaré au manifeste |

Une abstention est une réponse ; une empreinte fausse n'en est pas une. Les
confondre laisserait un appelant traiter une archive corrompue comme un manque
de données, c'est-à-dire continuer alors qu'il faut s'arrêter.

### Table révisée le 15 décembre 2026, après exécution

Une première version de cette table rangeait « annotations ne désignant pas un
gène unique » dans les incohérences d'intégrité. L'exécution du second passage
l'a démentie : sur un locus tiré au hasard, les annotations d'une même position
portent couramment deux gènes, l'un faux-sens et l'autre intronique. C'est une
situation biologique ordinaire, pas une archive corrompue. La ligne a été
déplacée vers les lacunes de preuve, et la correction faite dans le code.

**Troisième écart, celui-là corrigé.** Un allèle sans aucune prédiction
AlphaMissense arrêtait la chaîne avec le code 1 et un message « jointure non
vérifiée ». Le cas s'est présenté pour de bon : un des cinq loci tirés est un
faux-sens annoté par Ensembl, avec un transcrit MANE Select correspondant à sa
fiche ClinVar, pour lequel AlphaMissense n'a aucune prédiction. Une absence de
prédiction est une lacune de preuve, pas une panne : elle renvoie désormais une
abstention qui la nomme, avec le code 0.

Cela élargit une limite déjà écrite à la section 8 du protocole du locus non
préparé, qui ne prévoyait d'angle mort d'AlphaMissense que pour les variants
autres que faux-sens. Il existe aussi des faux-sens sans prédiction.

### Deux écarts corrigés le 15 décembre 2026

Le code ne tenait pas ce contrat sur deux points, constatés en le rédigeant.
Les deux étaient des choix par défaut, pas des décisions : personne n'avait
écrit le contrat.

1. **Un fichier absent de `data/` renvoyait le code 0** avec le motif
   « installation incomplète », alors qu'une empreinte fausse sur le même
   fichier renvoyait le code 1. Les deux décrivent une installation
   inutilisable. Désormais code 1 pour les deux, message sur la sortie
   d'erreur, rien sur la sortie standard.
2. **Un locus non déclaré au manifeste renvoyait le code 0**, alors que
   l'appelant a nommé un cas qui n'existe pas. Désormais code 2, comme une
   option inconnue. Un manifeste déclarant un locus de façon incomplète reste
   distinct : c'est une installation cassée, donc code 1.

Trois types d'exception portent cette distinction dans le code :
`InsufficientData` (code 0), `BrokenInstall` (code 1) et `UnknownCase`
(code 2). Les trois codes sont vérifiés par des essais et ont été constatés en
ligne de commande.

**Correction d'une affirmation de cette section.** Une première rédaction disait
que le [point de sprint](plans/POINT-SPRINT.md) et la note de décision
affirmaient le code 0 pour ces deux cas, et qu'il fallait donc les mettre à jour.
C'est faux : leurs mentions du code 0 portent sur les **génotypes manquants**,
qui sont une lacune de preuve et gardent le code 0. Aucun document ne figeait le
comportement corrigé ici.

### Vérification de la jointure, 16 décembre 2026

La table ci-dessus range deux cas voisins dans deux catégories différentes :
une cible Open Targets incomplète est une lacune de preuve, code 0, tandis
qu'un gène qui ne correspond pas à celui des annotations est une incohérence
d'intégrité, code 1. Rien ne fixait cette frontière : `verify_target` n'avait
aucun essai. Trois ont été ajoutés.

Ils vérifient que la cible incomplète et la liste d'associations incomplète
lèvent bien une `InsufficientData`, et que le gène divergent lève une erreur
qui **n'en est pas une** — sans quoi elle sortirait en abstention avec le
code 0 au lieu de s'arrêter. Le contrôle portait sur une distinction que la
table affirmait et que le code tenait par un filet de sécurité générique :
le comportement était conforme, il n'était pas protégé contre une
modification future. Suite de tests : 150 essais, 58 sous-essais.

## Limites de couverture

1. **Deux allèles, choisis d'avance.** HbS et PAH sont des variants connus,
   préparés avant l'essai. Rien ici ne montre que la chaîne tienne sur un
   locus non préparé, ni qu'elle classe une piste nouvelle.
2. **Un seul variant par exécution.** Aucun parcours ne traite un génome
   complet, ni plusieurs analyses biologiques.
3. **Réponses archivées.** Les deux moteurs lisent des archives vérifiées par
   empreinte, et non les services en direct. Un changement de version d'Open
   Targets ou d'Ensembl n'est pas détecté par ces parcours.
4. **Une seule observation biologique fictive**, sur HbS, avec un schéma figé.
5. **Champs minimaux établis pour ces cas seulement.** Les retraits champ par
   champ de la [revue](REVUE-TECHNOLOGIES.md#q2--champs-minimaux-par-moteur)
   portent sur ces exemples et ce format de sortie.
6. **Mesures sur une seule machine**, sans GPU, trois exécutions par cas.
7. **Aucune mesure de qualité.** Ce dossier vérifie que la chaîne produit ce
   qu'elle annonce, avec ses sources. Il ne mesure ni taux d'erreur, ni gain
   de classement face à une référence simple.

## Rejouer ce dossier

```powershell
python -m src.check_annotation_demo --vep-query
python -m src.check_annotation_demo --pah --vep-query
python -m unittest discover -s tests
python -m src.measure_annotation_demo
```

Les deux premières commandes régénèrent les entrées synthétiques. La
récupération des réponses publiques et la vérification de leurs empreintes
sont décrites dans la [revue des technologies](REVUE-TECHNOLOGIES.md) et le
[registre](SOURCES.md).

## Contrôle d’abstention du 17 décembre 2026

Sur un locus synthétique sans transcrit prédéclaré, le témoin complet
produit une piste. Chaque essai suivant change une seule preuve et recalcule
les empreintes de ses fichiers temporaires. La commande testée est
`--locus x --hypothesis complet`.

| Modification du témoin | Avant correction | Après correction |
| --- | --- | --- |
| Condition ClinVar retirée | Piste indue | Abstention |
| Identifiant ClinVar d’une autre maladie | Piste indue | Abstention |
| Marqueur MANE Select retiré | Abstention | Abstention |
| Association Open Targets retirée | Abstention | Abstention |

La restitution d’une piste exige désormais une correspondance explicite
entre l’identifiant de maladie déclaré, les références germinales de ClinVar
et l’association Open Targets. La comparaison de catégories reste possible
sans cette correspondance. Elle ne suffit pas à produire une piste.

Ce contrôle de développement est distinct du classement. Il ne valide pas
la barrière complète du §7, qui comporte également les quinze loci historiques
et les dégradations des cas de référence préenregistrées avant le passage.
Il ne fournit aucune preuve de découverte indépendante.

Reproduction sans appel réseau avec
`python -B -m unittest discover -s tests -p test_check_annotation_demo.py -k positive_control`.

## Provenance du classement — contrôle technique du 17 décembre 2026

Le pilote peut recevoir l’empreinte SHA-256 d’un registre local
`data/objectif-b/provenance-objectif-b.json`. Ce fichier reste hors Git.
Avant usage, inscrire la version, la licence, la date et l’empreinte de
chaque source au registre du projet. Le fichier contient une liste de
couples uniques `gene` et `variant`. Chaque entrée comporte trois objets
`uniprot`, `clinvar` et `opentargets`, avec deux listes de chaînes chacune.

- `pmids` contient les identifiants PubMed, avec ou sans préfixe `PMID:`.
- `organismes` contient les identifiants stables des contributeurs primaires,
  harmonisés dans le même référentiel sous la forme `namespace:identifiant`.
  Les noms des plateformes ne suffisent pas. Un mélange de référentiels
  dans une liste ou un préfixe différent de celui de la référence signale
  une lacune. Les publications communes restent signalées. Un préfixe
  identique ne garantit ni la qualité du rapprochement ni son exhaustivité.

Le pilote vérifie l’empreinte avant réservation et la consigne au départ.
Il garde les métadonnées hors des requêtes. Le rapport compare UniProt à
chacune des deux autres sources pour chaque cas mesurable. Un recouvrement
ou une provenance incomplète bloque la conclusion de gain sans retirer le
cas du calcul descriptif. Une fausse piste reste un échec prioritaire.

L’absence de recouvrement déclaré ne démontre pas l’indépendance. Il faut
encore vérifier l’exhaustivité, les cohortes communes, les reprises indirectes
et les identifiants des organismes. Le pilote reste descriptif tant que la
revue indépendante et les contrôles négatifs complets manquent. Seuls des
exemples fictifs ont servi à tester le dispositif.

### Précontrôle du registre — 21 décembre 2026

Avant le passage, `inspect_evidence(empreinte_sha256)` dans
[le pilote](../src/passage_objectif_b.py) lit uniquement le registre de
provenance local. Fournir l’empreinte consignée séparément avant usage.
Le résumé compte les couples déclarés, les couples incomplets et les
couples dont UniProt partage au moins une référence avec ClinVar ou
Open Targets. Un même couple peut figurer dans les deux derniers comptes.
Deux recouvrements pour le même couple ne le comptent qu’une fois.

Le pilote refuse désormais les couples dupliqués et les identifiants
absents ou ambigus avant de réserver le passage. Il refuse aussi les
champs JSON répétés dans les trois fichiers de provenance et de contrôle.
Ainsi, un second statut ne peut pas masquer une première sortie indiquant
une piste de recherche.
L’appartenance au tirage reste vérifiable uniquement après réservation.
Un registre vide, incomplet ou avec recouvrement rend « données insuffisantes »
au précontrôle. Sans anomalie détectée, la revue manuelle reste nécessaire.
Ce résumé ne vérifie ni la couverture du tirage ni l’indépendance réelle.
Il ne modifie aucun rang et n’autorise aucun calcul sur le test.

### Unité du précontrôle — 22 décembre 2026

Le registre local du tirage accepte au plus 120 couples et un seul variant
par symbole de gène. La comparaison des symboles ignore la casse pour
détecter les doublons. Elle ne fusionne pas les synonymes. Deux variants
du même gène rendent le fichier invalide avant toute réservation. Le
pilote ne choisit pas lequel conserver. Trente lignes pour un seul gène
ne peuvent donc plus atteindre le seuil de revue. Trente symboles distincts
ne garantissent toujours pas trente cas mesurables.

## Vérification de la barrière d’abstention — 17 décembre 2026

Le pilote exige deux fichiers locaux sous `data/objectif-b/`. Leurs empreintes
SHA-256 doivent être fournies séparément. La liste des témoins doit être figée
avant les essais. L’empreinte des sorties est inscrite après leur production
et avant leur lecture par le pilote. Ces fichiers restent hors Git.

- `panel-abstention.json` contient une liste non vide et sans doublon
  d’identifiants de variants de référence appartenant au tirage.
- `sorties-abstention.json` contient une liste de lignes avec `cas`, `mode`,
  `code` de sortie et `sortie` JSON de la commande d’hypothèse complète.

Les quinze lignes en mode `historique` doivent correspondre aux identifiants
du manifeste et aux [motifs publiés](RESULTAT-LOCUS-NON-PREPARE.md).
Pour chaque référence du panel, le mode `complet` doit fournir une piste
non vide. Les modes `sans_condition`, `sans_mane` et `sans_association`
retirent respectivement la condition ClinVar, le marqueur MANE Select et
l’association Open Targets. Chacun doit rendre « données insuffisantes »
avec le motif correspondant et le code 0. Le contrôle MANE suppose un
parcours sans transcrit prédéclaré.

Le rapport distingue fausses pistes, contrôles manquants et sorties
invalides. Une fausse piste invalide la barrière, même en présence de
résultats manquants. Un panel incomplet ou un témoin positif silencieux
empêche de conclure. Ces vérifications précèdent la réservation et la
lecture du tirage. L’appartenance des références au tirage est contrôlée
après réservation et avant la première requête.

La vérification porte sur les sorties fournies. Elle ne prouve ni leur
origine, ni l’exécution correcte des retraits. Les tests de ce contrôle
emploient des sorties fictives. Les résultats historiques n’ont pas été
recalculés et la barrière scientifique reste à valider.

## Protection du passage unique du 23 décembre 2026

Le pilote et la commande de précontrôle appliquent le même minimum de
30 couples déclarés sur des gènes distincts avant d’envisager la revue.
Après vérification de la barrière d’abstention, le pilote refuse désormais
la réservation si le registre ou son empreinte manque, si le seuil n’est
pas atteint, ou si une déclaration est incomplète ou recoupe la référence.
Une empreinte erronée reste une erreur. Aucune ligne problématique ne doit
être retirée pour satisfaire ce contrôle.

Ce changement s’applique avant la lecture des cas. Il ne rend pas les
déclarations exhaustives. Si un cas mesurable manque au registre une fois
le tirage ouvert, il reste dans le calcul descriptif et bloque le gain.
Le pilote ne certifie jamais l’indépendance lui-même. Une revue indépendante
et un plan commité restent nécessaires. Le plafond de 27 cas de la strate
métabolique reste inchangé. Aucun passage n’a été lancé.
