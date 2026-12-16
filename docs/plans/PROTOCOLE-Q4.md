# Protocole Q4 — Évaluation de CellGemma sur GSE345058

Version figée avant tout calcul sur les lots de test. Toute modification
ultérieure est un nouveau commit daté, avec sa raison, et le résultat
indique la version du protocole qu’il applique.

Ce protocole applique la [définition de Q4](SPRINT-10J.md#q4--quelle-est-la-capacité-réelle-de-prédiction-).
Il ne change ni la mesure principale ni le seuil de décision.

## 1. Jeu et admissibilité

- Jeu : [GSE345058](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE345058),
  CROP-seq sur A549 avec Cas9 inductible, 1 000 gènes éteints et 211 guides
  non ciblants, en quatre lots biologiques traités à des moments distincts.
- Admissibilité : absence vérifiée des corpus d’entraînement, statut
  « admissible sous réserve » dans [CONTAMINATION.md](../CONTAMINATION.md).
  Le risque résiduel d’une copie interne de scBaseCount est rappelé avec le
  résultat.
- Fichiers : matrice de comptage brute et annotations des cellules publiées
  sur GEO, enregistrées dans [SOURCES.md](../SOURCES.md) avec leurs empreintes
  avant lecture. Les données restent hors du dépôt.

## 2. Découpage

Le découpage se fait par lot biologique, l’équivalent du découpage par
patient. Il est fixé par le numéro de lot, sans regarder aucune réponse :

| Rôle | Lots |
| --- | --- |
| Développement | `batch1`, `batch2` |
| Test, un seul passage | `batch3`, `batch4` |

Les lots de test ne servent à rien avant le passage unique, pas même au
choix des gènes, à la normalisation ou au décodeur.

## 3. Échantillon de perturbations

- Éligibles : les perturbations avec au moins 50 cellules dans chacun des
  quatre lots, et dont le gène a une phrase dans `kg_sentences.json`, sans
  laquelle la requête du modèle est incomplète. Ces critères se calculent
  sur les annotations, sans expression : 955 perturbations passent le seuil
  de cellules, dont 925 ont une phrase, au 10 décembre.
- Échantillon de test : **40 perturbations** tirées au hasard parmi les
  éligibles, avec `numpy.random.default_rng(42)`, la liste triée par nom
  avant le tirage. Le budget de calcul fixe cette taille : 40 perturbations
  sur deux lots de test, 80 requêtes. Voir l’amendement de la section 12.
- Échantillon de développement : 10 perturbations tirées de la même façon
  parmi les éligibles restantes, avec la graine 43, pour l’essai à blanc.
- L’ordre d’exécution des requêtes de test est l’ordre du tirage ; pour
  chaque perturbation, la requête de `batch3` précède celle de `batch4`.
  Le rang `i` de la section 6 compte les 80 requêtes dans cet ordre.

## 4. Réponse observée

Pour chaque lot, les comptes bruts sont normalisés à 10 000 par cellule puis
transformés par `log1p`. Le total d’une cellule est celui de la matrice
publiée, sur ses 29 892 gènes. La colonne `total_counts` des annotations,
calculée avant le filtrage des gènes et plus élevée d’environ 1 %, sert
seulement à vérifier l’alignement des lignes : le total de la matrice doit en
être compris entre 85 % et 100 %. Le seuil initial de 90 % a été abaissé le
10 décembre après la lecture des lots de développement : une seule cellule sur
309 807 était à 89,8 %, pour une médiane de 99,0 % et un 1ᵉʳ centile de
98,5 %. Aucun lot de test n’avait été lu. Pour une perturbation `p` dans un lot `b`, la
réponse observée est, gène par gène :

`moyenne(log1p des cellules p dans b) − moyenne(log1p des témoins non ciblants de b)`

Les témoins et les cellules perturbées sont toujours pris dans le même lot.

**Gènes évalués** : les 1 000 gènes à la plus forte expression moyenne dans
les témoins des lots de développement, parmi les gènes communs à GSE345058
et aux 19 881 jetons de gènes de CellGemma. La liste est fixée sur le
développement et ne change plus.

## 5. Référence : la réponse moyenne

La référence prédit, pour toute perturbation, la réponse moyenne de toutes
les perturbations éligibles des lots de développement, hors échantillon de
test : 885 perturbations au 10 décembre. Pour chaque lot, la réponse est
mesurée contre les témoins du même lot, puis les réponses sont moyennées.
Elle est calculée une fois sur le développement.

## 6. Simulation CellGemma

- Modèle : `google/cellgemma-e4b`, révision
  `6212145e0131d3744171739ea5232afc6aaa7c76`. Essai à blanc sur le CPU
  du PC en bfloat16 ; passage unique sur Kaggle, deux GPU T4, en bfloat16
  (section 12).
- Une requête par perturbation et par lot de test.
- Modèle de requête : celui de la fiche du modèle, sans modification.
  - `Source:` : les 1 000 gènes les plus exprimés dans la moyenne des
    témoins du lot, classés par expression décroissante. Seuls les gènes qui
    ont un jeton dans le vocabulaire du modèle, c’est-à-dire une entrée dans
    `kg_sentences.json`, entrent dans le classement.
  - `Mean Global prediction:` : les 1 000 premiers gènes de
    `max(0, témoins + réponse moyenne de la section 5)`.
  - Perturbation : `Gene knockdown: ` suivi de la phrase de graphe de
    connaissances du gène dans `kg_sentences.json`. Le libellé
    « knockdown » est celui du modèle ; l’expérience est un knock-out, ce qui
    est déclaré comme écart de modalité.
- Génération : `do_sample=True`, `temperature=0.7`, `max_new_tokens=2000`.
  Le tokenizer compte deux jetons par gène, le gène et une espace, donc 2 000
  jetons correspondent à environ 1 000 gènes générés, la convention du rapport
  pour son coût d’inférence (tableau A.3). Voir la section 12. Graine `torch.manual_seed(1000 + i)` pour
  la requête de rang `i`. Un seul tirage par requête.
- Prédiction : réponse moyenne de la section 5 plus le résidu décodé.

**Écart déclaré au rapport** : le rapport interroge le modèle sur des
micro-pseudobulks de 3 à 20 cellules appariés par transport optimal. Ici,
la cellule source est la moyenne de tous les témoins du lot, pour tenir dans
une requête par unité. Cet écart peut défavoriser le modèle.

## 7. Décodeur

Aucun décodeur publié ne couvre A549 ni le knock-out. Le décodeur est choisi
sur le développement seulement, parmi les décodeurs publiés des cribles
génétiques : `k562`, `rpe1`, `hepg2`, `jurkat`, `norman`, `vcc`.

- Essai à blanc : les 10 perturbations de développement sur `batch1`, une
  requête chacune, graine `torch.manual_seed(2000 + i)` pour la requête de
  rang `i`. Au 10 décembre, ces 10 perturbations sont MCRS1, SRP19, ARNT2,
  NR2F2, PPAT, LARP7, ALG12, EIF2B2, HMGCR et OR2T5.
- Le décodeur retenu est celui qui maximise la corrélation moyenne de la
  section 8 sur cet essai. En cas d’égalité, `k562`.
- Si le texte généré ne contient aucun gène lisible pour plus de la moitié
  des requêtes de l’essai, Q4 est **non mesurable**, faute de pouvoir lire
  la sortie.

## 8. Mesure principale

- Corrélation : **Pearson**, sur les 1 000 gènes de la section 4, entre la
  réponse prédite et la réponse observée, pour une perturbation dans un lot.
- Agrégation : pour chaque perturbation, l’écart
  `r(CellGemma) − r(référence)` est moyenné sur les deux lots de test.
- Unité indépendante : la **perturbation**, 40 unités.
- Mesure principale : la moyenne des écarts sur les 40 perturbations.
- Intervalle de confiance : **bootstrap percentile à 95 %** sur les
  perturbations, 10 000 rééchantillonnages, graine 42.

## 9. Décision

La règle de SPRINT-10J s’applique telle quelle :

- **go** si la borne basse de l’intervalle est supérieure à zéro, et que les
  moteurs 1 et 2 passent ;
- **pivot** si elle ne l’est pas, ou si Q4 est non mesurable.

## 10. Règles d’arrêt

- Si le passage unique n’est pas terminé le jeudi 17 décembre à 8 h, le
  calcul porte sur les perturbations dont les deux requêtes sont finies,
  dans l’ordre du tirage. Le nombre d’unités réellement évaluées est publié.
  Sous 20 unités, Q4 est déclaré non mesurable.
- Une requête qui échoue techniquement est relancée une fois avec la même
  graine. Un second échec compte comme une prédiction égale à la référence,
  donc un écart nul.

## 11. Analyses secondaires, sans valeur de décision

- La référence « aucun effet » (réponse nulle). Sa corrélation de Pearson
  n’est pas définie, car une réponse nulle est constante : elle est signalée
  comme telle.
- La **signature sans décodeur**, ajoutée le 11 décembre (section 12).
- Le recouvrement entre les 40 gènes testés et les gènes éteints dans les
  cribles du réglage fin (Nadig & Replogle, Norman, VCC). Les cribles à
  l’échelle du génome rendent ce recouvrement probablement élevé. La mesure
  porte donc sur une **lignée et une modalité inédites**, pas sur une
  perturbation inédite.
- Les longueurs de sortie et les durées réelles de chaque requête.

## 12. Amendement des 10 et 11 décembre 2026

La première requête de l’essai à blanc, sur MCRS1 avec `max_new_tokens=8192`,
a compté 4 774 jetons d’entrée, a atteint la limite de 8 192 jetons sans
s’arrêter et a duré 101 min. À ce coût, l’essai à blanc durerait environ 17 h
et les 80 requêtes de test environ 135 h, hors du calendrier du sprint.

La limite de génération passe donc à 2 000 jetons, soit environ 1 000 gènes,
la convention du rapport. La raison est le coût, pas le résultat. Ce choix
peut défavoriser le modèle si sa sortie utile dépasse 1 000 gènes. Il
s’applique à l’essai à blanc, relancé depuis le début, et au passage unique.
La requête écartée est conservée hors du dépôt et son résultat est publié avec
celui de l’essai : r = 0,585 pour la référence, de 0,00 à 0,05 pour CellGemma
selon le décodeur, sur une seule requête de développement.

L’estimation de 2 350 jetons d’entrée écrite plus tôt le même jour était
fausse : elle comptait un jeton par gène.

### Machine du passage unique

L’essai à blanc relancé mesure environ 42 min par requête sur le PC, pas
17. Les 80 requêtes demanderaient environ 56 h, hors du calendrier.

Le passage unique se fait donc sur Kaggle, gratuit, avec deux GPU T4 :

- Les requêtes sont écrites sur le PC par `python -m src.q4_run requetes
  --mode test --passage-unique` et déposées dans un jeu de données Kaggle
  privé. Elles ne contiennent aucune réponse observée. Le score est calculé
  sur le PC par `python -m src.q4_run score`.
- La génération suit `kaggle/q4_generer.ipynb` : mêmes révision, modèle de
  requête, température, limite et graines. Le jeton Hugging Face est un
  secret Kaggle, jamais écrit.
- Précision : bfloat16, comme sur le PC. Un premier contrôle en float16, le
  11 décembre, a échoué dès la première requête de développement : les
  probabilités contenaient des `inf` ou des `nan`. Même en bfloat16 et avec
  la même graine, les sorties du GPU diffèrent de celles du CPU.
- **Contrôle avant le test** : les deux premières requêtes de l’essai à
  blanc (MCRS1, SRP19, mêmes graines 2000 et 2001, mêmes requêtes au jeton
  près : 4 774 et 4 914 jetons) sont générées sur Kaggle. Le passage unique
  n’est lancé que si les deux sorties sont lisibles et sans échec
  numérique. Sinon, il se fait sur le PC, le calendrier de la section 10
  restant le même.
- **Résultat du contrôle, 11 décembre** : réussi en bfloat16. Les deux
  sorties sont lisibles : 543 jetons en 83 s pour MCRS1, 2 000 jetons en
  282 s pour SRP19. Le passage unique se fait donc sur Kaggle, pour 6 h 30
  au plus si toutes les requêtes atteignent la limite.
- Le décodeur reste choisi sur l’essai à blanc du CPU (section 7).

### Limite de la mesure principale et signature sans décodeur

Ajout du 11 décembre, pendant la génération du passage unique, avant d’avoir
reçu une sortie de test ou calculé un score. Il ne s’appuie que sur le
développement. La mesure principale et la décision ne changent pas.

**Limite.** Le calcul du score a été répété avec des listes parfaites : les
vrais gènes, dans l’ordre de leur écart réel à la référence, pour 40
perturbations de développement sur deux lots, décodées par `vcc`.

| Longueur de la liste parfaite | Écart moyen à la référence |
| ---: | ---: |
| 50 gènes | +0,01 |
| 200 gènes | +0,04 |
| 1 000 gènes | −0,15 |

Or neuf des dix sorties de l’essai à blanc approchent 1 000 gènes. À cette
longueur, même une prédiction parfaite reste sous la référence. Cause
probable : les décodeurs sont appris sur des groupes de 3 à 20 cellules, aux
effets plus amples que nos moyennes. **Un score négatif ne prouvera donc pas,
à lui seul, que CellGemma prédit mal.** Un score positif, lui, resterait
probant.

**Signature sans décodeur**, secondaire, sans valeur de décision :

- Score d’un gène : `+(1 − rang / n)` s’il est annoncé en hausse,
  `−(1 − rang / n)` s’il est annoncé en baisse, 0 s’il est absent. Le rang
  part de 0 et `n` est le nombre de gènes annoncés dans ce sens.
- Mesure : corrélation de Pearson, sur les 1 000 gènes évalués, entre ce score
  et l’écart réel à la référence, `réponse observée − réponse moyenne`. Une
  corrélation non définie ou une requête en échec compte pour 0.
- Agrégation et intervalle : comme en section 8.
- Repères sur le développement : −0,07 pour CellGemma sur l’essai à blanc,
  0,86 pour la liste parfaite de 1 000 gènes.

### Verrou du calcul du score

Ajout du 11 décembre, avant d’avoir reçu une sortie de test ou calculé un
score. Le programme impose désormais ce que ce protocole fixait déjà ; la
mesure et la décision ne changent pas.

- Le décodeur `vcc` et le statut des moteurs 1 et 2 sont écrits dans le code
  au lieu d’être choisis au lancement.
- Les 80 requêtes doivent avoir l’empreinte SHA-256
  `f087402843e91b1eea435001c86df4be95c405d9faf506fbee16b96286e8e764`.
- Le calcul s’arrête si le fichier de score existe déjà, si une requête a deux
  sorties finies, ou si la génération est incomplète avant l’échéance de la
  section 10.
- Sous 20 unités, aucune mesure n’est publiée, seulement « non mesurable ».
- Le résultat enregistre le commit, les empreintes des fichiers utilisés et le
  nombre de sorties coupées à 2 000 jetons.

Ce verrou prévient une erreur ou un choix après coup. Il n’empêche pas
quelqu’un de modifier le code : l’historique Git le montrerait.

## 13. Ce que le résultat ne dira pas

Le résultat ne mesure ni une réponse clinique ni une réponse à un
médicament. Il mesure la prédiction de la réponse transcriptionnelle à
l’extinction d’un gène dans une lignée cellulaire, sur un échantillon de
40 perturbations. Un résultat négatif est publié de la même façon qu’un
résultat positif.
