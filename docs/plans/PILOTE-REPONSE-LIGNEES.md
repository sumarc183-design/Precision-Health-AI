# Moteur 3 — prévoir une réponse sur une lignée tenue à l’écart

Proposition du 23 décembre 2026. Développement synthétique seulement.
Le projet conserve les quatre moteurs. L’expérience concerne la prédiction
de réponse et ne remplace ni le test de classement ni le protocole Q4.

## Hypothèse unique

Un profil moléculaire basal d’une lignée peut-il améliorer la prédiction de
sa réponse à un ensemble fixe de composés déjà mesurés sur d’autres lignées ?
La prédiction ne reçoit aucune réponse observée sur la lignée à évaluer.
La cible est une mesure agrégée de sensibilité expérimentale. Le résultat
n’autorise aucune conclusion sur une personne ou une efficacité thérapeutique.

Le [bilan Human-GEM](../RESULTAT-FLUX-AVAL-UREE.md) porte sur des capacités
maximales dans un modèle. Aucune conversion de ces capacités en sensibilité
observée n’est justifiée. Le nouveau pilote est une branche statistique du
moteur 3. Il ne valide ni le solveur ni la simulation mécanistique.

## Source candidate et séparation

Le [catalogue CellMiner du NCI](https://discover.nci.nih.gov/cellminer/datasets.do)
décrit les séries DTP NCI-60 et HTS384. Les lectures diffèrent ainsi que
les conditions. Utiliser uniquement des mesures basales de lignées et des
réponses agrégées. Aucun échantillon de patient, aucune donnée familiale.
Le [catalogue de téléchargement](https://discover.nci.nih.gov/cellminer/loadDownload.do)
propose les archives DTP_NCI60_RAW.zip et DTP_HTS384_NCI60_RAW.zip.
Les deux requêtes HEAD ont répondu 200 sans taille ni date de modification.
Aucune archive téléchargée, aucun droit de redistribution présumé.
Le catalogue de fichiers DepMap a renvoyé une page de vérification. La
piste PRISM reste en réserve.

Avant tout essai réel, identifier la version et les droits des trois sources
(profils, apprentissage, validation), puis archiver date et SHA-256 avant
lecture. Vérifier l’absence de normalisation préalable sur l’ensemble des
lignées et les conditions de mesure. Ne pas utiliser des z-scores calculés
sur le panel entier. Si les conditions ne permettent pas une comparaison
sur une échelle commune, la validation inter-séries est non mesurable.

Exiger des identifiants d’origine harmonisés et une seule lignée par origine.
Les clones, synonymes et lignées dérivées doivent rester dans le même groupe
avant sélection. Écarter de l’apprentissage toutes les origines réservées,
y compris dans l’autre série. Un changement de méthode sur les mêmes lignées
ne suffit pas à établir l’indépendance. Une validation inter-séries sur le
même panel reste à distinguer d’une réplication dans un autre laboratoire.

## Règles à figer avant les données de validation

- Fixer les origines, profils, composés, unités, exclusions, données manquantes
  et leurs empreintes à partir des métadonnées et du développement seulement.
  Exclure les identifiants, diagnostics et réponses des variables prédictives.
- Conserver une matrice complète, calculer centrage et échelle sur
  l’apprentissage seul. Ignorer les colonnes constantes dans ce seul ensemble.
- Comparer une régression linéaire régularisée multiréponse, pénalité 1 sur
  les coefficients et constante non pénalisée, à la moyenne par composé et
  au plus proche voisin euclidien sur les mêmes profils standardisés.
  En cas d’égalité des distances, moyenner les voisins ex æquo.
- Mesure principale unique, erreur absolue moyenne par origine, puis moyenne
  à poids égaux entre origines. Publier les écarts appariés face aux deux
  références et les abstentions. Une valeur négative favorise le modèle.
  Si le panel prévu est incomplet, ne calculer aucun gain sur les survivants.
- Pour toute conclusion confirmatoire, fixer et commiter avant le passage
  les seuils d’effectif, de gain utile et d’incertitude par origine, après
  étude de faisabilité sur développement. Geler les prédictions avant de
  joindre les réponses. Un seul passage, avec rapport des résultats négatifs.

## Ce qui manquerait encore pour les moteurs 1 et 2

Open Targets donne ici des associations gène–maladie et non la réponse
numérique d’une lignée à un composé. Pour comparer le classement des pistes,
il faudra une liste commune de composés, un lien composé–cible traçable,
une référence Open Targets antérieure aux observations, une vérité externe
et une mesure de rang distincte. Séparer les pistes déjà citées de celles
qui ne sont pas explicitement connues. Une meilleure erreur moyenne ne
prouve ni découverte ni gain de rang.

## Limite du code livré

`python -B -m src.reponse_lignees` produit uniquement un contrôle fictif.
Les entrées en mémoire sont des vecteurs numériques déjà alignés par le
générateur. Les contrôles d’identité vérifient les identifiants fournis,
sans résoudre les synonymes réels. Aucun lecteur de données externes,
aucune réservation et aucun calcul sur un jeu de validation réel.

## Vérification synthétique

Le [pilote](../../src/reponse_lignees.py) et ses
[tests](../../tests/test_reponse_lignees.py) emploient quatre origines
fictives pour l’apprentissage et deux autres pour l’évaluation de deux
sorties. Les prédictions sont les mêmes dans les deux scénarios.

| Relation fictive | Erreur du modèle | Moyenne | Voisin |
| --- | ---: | ---: | ---: |
| Stable | 0,10 | 0,50 | 0,50 |
| Inversée | 0,90 | 0,50 | 1,50 |

Dans le second scénario le modèle bat le voisin mais échoue face à la
moyenne. Conserver les deux comparateurs. Ces exemples construits vérifient
la logique et ne donnent aucune estimation de performance biologique.
