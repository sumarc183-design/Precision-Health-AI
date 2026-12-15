# Protocole — la chaîne tient-elle sur un locus non préparé ?

Version figée **avant tout tirage et tout appel de source**. Toute
modification ultérieure est un nouveau commit daté, avec sa raison, et le
résultat indique la version du protocole qu'il applique.

Ce protocole traite la réserve centrale du sprint, rappelée dans la
[note de décision](DECISION-18-DECEMBRE-2026.md) : les moteurs 1 et 2 n'ont été
exercés que sur deux variants connus, HbS et PAH, choisis d'avance et préparés
dans le code. Rien n'établit que la chaîne tienne sur un locus qu'on n'a pas
préparé.

## 1. La question, et ce qu'elle n'est pas

**Question.** Sur un locus tiré sans l'avoir choisi, la chaîne des moteurs 1
et 2 produit-elle soit une piste entièrement sourcée, soit une abstention dont
le motif nomme ce qui manque ?

Ce protocole ne mesure **ni** la justesse biologique d'une piste, **ni** un
gain de classement face à une référence simple, **ni** une utilité clinique.
Un succès signifie seulement que la chaîne se comporte comme annoncée sur une
entrée qu'elle n'attendait pas.

## 2. Population admissible

Déclarée avant le tirage. Variants de ClinVar vérifiant tous les points
suivants, et eux seuls :

- germinaux, assemblage GRCh38 ;
- conséquence faux-sens, substitution d'un seul nucléotide ;
- un identifiant SPDI canonique présent dans la fiche ;
- une classification germinale non vide.

La population est obtenue par une requête ClinVar E-utilities dont le texte
exact est consigné avec le résultat, avec la date et le nombre d'entrées
renvoyées. Aucune condition sur le gène, la maladie, le statut de revue ni la
fréquence : exiger un statut de revue élevé reviendrait à ne tirer que des
loci très étudiés, donc à reconduire le biais que ce protocole veut lever.

## 3. Tirage

- Graine **42**, celle du projet, sans changement.
- **Cinq** loci, tirés sans remise de la population ci-dessus.
- Le tirage est exécuté une fois. La liste tirée est écrite avec le résultat
  avant tout appel aux sources d'annotation.
- Aucun remplacement. Un locus tiré qui ne mène à rien est rapporté comme tel.

## 4. Préparation du code, avant le tirage

La chaîne ne connaît aujourd'hui que deux allèles, écrits en dur. Elle doit
accepter un allèle quelconque décrit par ses seules coordonnées et ses
identifiants. Cette généralisation est écrite et testée **avant** le tirage,
sur les deux allèles existants, dont les sorties doivent rester identiques au
[dossier de validation](../VALIDATION-MOTEURS-1-2.md). Écrire ce code après
avoir vu les loci tirés reviendrait à l'ajuster à eux.

## 5. Sources et empreintes

Pour chaque locus tiré, les réponses publiques sont récupérées, puis
enregistrées dans le [registre](../SOURCES.md) avec leur version, leur
licence, leur date et leur empreinte **avant usage**, comme les réponses
existantes. Les réponses restent hors du dépôt, sous `data/`.

Aucune source exigeant un compte, une signature ou un formulaire n'est
utilisée sans l'accord explicite de Marc.

## 6. Critères, fixés avant le tirage

Pour chaque locus, un seul des trois verdicts :

| Verdict | Condition |
| --- | --- |
| **Piste sourcée** | La sortie porte la classification et le statut de revue ClinVar, la prédiction AlphaMissense avec sa version Ensembl, et un contexte Open Targets versionné. Aucun de ces champs n'est vide. |
| **Abstention nommée** | La sortie est « données insuffisantes » et son motif nomme l'élément absent. |
| **Échec** | Tout le reste : exception non traitée, sortie sans JSON, piste à laquelle il manque une source, une version ou un statut de revue, ou abstention dont le motif ne nomme pas ce qui manque. |

**La chaîne tient** si les cinq loci se répartissent entre piste sourcée et
abstention nommée, sans aucun échec. Un seul échec suffit à répondre non, et
il est écrit tel quel.

Une abstention n'est pas un échec : une chaîne qui se tait quand les données
manquent fait ce qu'on lui demande. Mais si les cinq loci aboutissent à une
abstention, la chaîne ne démontre rien d'autre que sa prudence, et le résultat
le dira.

## 7. Un seul passage

Les cinq loci tirés sont ceux qui sont rapportés. Si la chaîne échoue sur un
locus, l'échec est écrit, conservé, et toute correction qui suit est un commit
daté. Un second tirage après correction emploie une autre graine, est rapporté
comme un second passage, et ne remplace pas le premier.

## 8. Ce que le résultat ne dira pas

- Si les pistes produites ont une valeur biologique ou clinique.
- Si la chaîne tient sur un génome complet, ou sur plusieurs variants à la
  fois : chaque locus est traité seul.
- Ce que donneraient des variants autres que faux-sens, hors du périmètre
  d'AlphaMissense.
- Si les services interrogés renverraient la même chose à une autre date.

## 9. Amendement du 15 décembre 2026, avant tout tirage

En écrivant l'outil de tirage, deux des quatre conditions de la section 2 se
sont révélées inexprimables dans une requête ClinVar : la présence d'un SPDI
canonique dans la fiche et une classification germinale non vide ne
correspondent à aucun champ de recherche. Les exprimer par une liste de
classifications reviendrait à poser une condition sur le résultat clinique,
donc à biaiser le tirage.

**La population est donc exactement ce que renvoie la requête suivante**, dont
le texte est figé ici :

```
"single nucleotide variant"[Type of variation]
AND "missense variant"[Molecular consequence]
AND "germline"[Allele origin]
```

Les deux conditions retirées de la définition de la population deviennent des
cas de sortie : un locus tiré dont la fiche n'a pas de SPDI canonique ou pas de
classification produit une **abstention nommée**, verdict déjà prévu à la
section 6. Aucun remplacement, conformément à la section 3.

### Tirage uniforme sans télécharger la population

ClinVar compte trop d'entrées pour les récupérer toutes, et les récupérer en
partie ne tirerait que dans les premiers résultats. Les cinq rangs sont donc
tirés dans l'intervalle complet avec la graine 42, puis chaque identifiant est
demandé à son rang. Le tirage est uniforme sur toute la population.

Sa reproductibilité tient à la stabilité de l'ordre renvoyé par ClinVar, qui
n'est pas garantie dans le temps. La date est enregistrée, et l'outil arrête le
tirage si l'effectif a changé depuis que la population a été fixée.

### Deux étapes séparées

`python -m src.draw_locus --population` fixe la population — requête, date,
effectif, empreinte — sans rien tirer. `python -m src.draw_locus --tirage` tire
ensuite dans cette population enregistrée. Séparer les deux empêche de relancer
la requête jusqu'à ce que le tirage convienne.

Aucune donnée personnelle n'accompagne ces requêtes : seul un nom d'outil
générique est transmis, sans adresse de contact.
