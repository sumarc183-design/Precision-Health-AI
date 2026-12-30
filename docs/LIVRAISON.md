# Livraison du portail d’évaluation

## Ouvrir la démonstration

Sur un poste autorisé, extraire le paquet ZIP dans un dossier vide puis
ouvrir `index.html` dans un navigateur. Les touches Tab et les flèches
permettent de changer de scénario. Le premier fait remonter une hypothèse
déjà citée, le deuxième la laisse au rang 3 et le dernier s’abstient.
Aucun serveur, compte, téléversement ou accès réseau n’est requis.

La page est une restitution locale de résultats produits par le code.
Elle ne calcule pas de prédiction sur un nouveau dossier. Les deux exemples
de classement ne mesurent pas la supériorité face à Open Targets.
L’édition avec résultats sépare le [développement DP7](ORDRE-REPONSES-DP7.md)
de la [validation DP8 non mesurable](RESULTAT-DP8.md). La page utilise le
reçu agrégé conservé hors Git. Elle ne relit pas les cibles réservées.

## Construire une version

Depuis la racine avec Python 3.12, la première commande utilise uniquement
la bibliothèque standard et les sources du dépôt. La seconde ajoute les
indicateurs de cinq rapports agrégés locaux, après vérification SHA-256.
Le [tableau de précision à dix](APPRENTISSAGE-TOP10-DP7.md) compare la
correction ARN à la fréquence seule. Les bornes affichées dans ce tableau
portent sur cette comparaison. Elles ne s’appliquent ni à l’erreur moyenne
ni au gain de la fréquence face à la médiane. Aucun classement individuel
ne figure dans le ZIP.

```powershell
python -B -m src.livraison
python -B -m src.livraison --avec-resultats
```

Le [constructeur](../src/livraison.py) affiche le chemin sous
`data/livraison/` et le SHA-256 du ZIP. Conserver cette empreinte séparément
pour contrôler la copie reçue. Le nom du répertoire dépend du contenu.
Un changement crée une nouvelle version. Pour revenir en arrière, rouvrir le
dossier précédent vérifié.

Une version est écrite dans un répertoire temporaire voisin, contrôlée, puis
publiée d'un seul bloc. Une construction interrompue ne laisse aucune version
partielle. Si la version existe déjà, le constructeur la contrôle sans rien
écrire : il s'arrête dès qu'un des quatre éléments manque ou diffère, ou qu'un
élément supplémentaire est présent. Il ne recrée, ne remplace et ne supprime
aucun fichier.

Pour contrôler une version sans rien écrire :

```powershell
python -B -m src.livraison --verifier
python -B -m src.livraison --avec-resultats --verifier
```

La commande renvoie `conforme`, `non conforme` avec la liste des éléments
manquants, altérés ou supplémentaires, ou `absente`. Le code de sortie vaut 0
seulement pour `conforme`. Seul le ZIP vérifié est destiné à être diffusé.

Le ZIP contient exclusivement `index.html`, `manifest.json` et `LICENSE.txt`.
Le portail ne lit ni jeux réservés ni valeurs individuelles. Ne distribuer
ni le dépôt entier ni le dossier parent qui contient les fichiers de travail.

## Ce que le manifeste permet de vérifier

Le manifeste est en version 2. Il porte quatre entrées :

| Entrée | Ce qu'elle permet | Ce qu'elle ne prouve pas |
| --- | --- | --- |
| `index_sha256` | Retrouver la page exacte livrée | Rien sur son contenu |
| `rapports_sha256` | Identifier les rapports agrégés inclus, s'il y en a | Pas quelles données les ont produits |
| `licence_sha256` | Détecter une licence remplacée dans l'archive | Rien sur les droits eux-mêmes |
| `code_sha256` | Relier la version livrée au dépôt publié, fichier par fichier | Rien que le destinataire puisse vérifier seul |

Une archive livrée n'a pas de dépôt Git : il n'y a donc pas de numéro de commit à
inscrire. L'empreinte de chaque fichier qui construit la page tient lieu de
révision. Le destinataire ne peut pas la recalculer depuis le ZIP, puisque le
code n'y est pas ; il peut seulement la comparer au dépôt publié. C'est une
limite, pas un oubli, et elle est écrite plutôt que laissée à deviner.

## Vérifier avant une présentation

1. Vérifier le fichier reçu avec `Get-FileHash -Algorithm SHA256` et
   comparer au SHA-256 de construction communiqué séparément.
2. Exécuter `python -B -m unittest discover -s tests -p test_livraison.py`.
3. Sur un poste équipé de Node.js et de Chrome ou Edge, lancer
   `node tests/portail.mjs chemin/vers/index.html`. La variable `CHROME`
   permet de préciser l’exécutable. Le contrôle utilise un profil temporaire
   sous `data/livraison/`, gardé hors Git. Les quatre largeurs testées
   sont 320, 390, 768 et 1 300 pixels. Le navigateur est placé hors ligne.
4. Si les rapports locaux sont indisponibles, construire explicitement la
   démonstration sans résultats. Aucune valeur de remplacement n’est générée.

## Décision en attente pour le premier pilote

Au 24 décembre 2026, le mode d’accès reste à confirmer avec le tuteur
avant toute diffusion. Quel accès faut-il prévoir pour le premier pilote ?

- Un espace privé sur invitation.
- Une démonstration hors ligne chez le partenaire.
- Une démonstration publique limitée aux exemples fictifs et résultats agrégés.

Préciser le public visé, le responsable de l’hébergement éventuel et les
conditions de retrait des accès. La présence du code sur GitHub ne décide
pas de l’ouverture du pilote. Aucun mode d’accès n’a été retenu.

## Avant diffusion externe

Le périmètre actuel est une démonstration locale. Valider les droits de
diffusion de l’édition choisie, les destinataires et l’hébergement éventuel
avec le responsable du projet. Pour un pilote hébergé, prévoir la gestion
des accès, un responsable d’exploitation, une procédure de retrait de
version et une recette sur l’environnement cible. Aucun client actif,
déploiement distant ou bénéfice clinique ne peut être déduit des tests locaux.
