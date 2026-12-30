# Plan — d'où vient l'axe, et pourquoi il ne peut pas venir de la réponse

Écrit avant tout calcul sur le réseau réel. Développement : le tirage scellé
reste fermé.

## Le trou que ce plan bouche

Deux documents du projet nomment la même lacune, chacun dans sa décision :

- le [contrôle du classement](CONTROLE-CLASSEMENT-METABOLIQUE.md) : « Les profils
  candidats devraient venir d'une source indépendante, identique pour tous les
  cas et fixée avant de connaître leurs réponses. **Aucun profil de ce type n'est
  fourni aujourd'hui.** »
- l'[ablation du signal](../ABLATION-SIGNAL-CAPACITE.md) : « Ce contrôle ne mesure
  ni **le choix de l'axe** ni la qualité des profils candidats. »

Tant que l'axe est fixé à la main cas par cas, un écart D − C ne prouve rien :
rien n'interdit que l'axe ait été choisi, même sans mauvaise intention, parce
qu'il donnait le bon ordre. Ce plan règle le **choix de l'axe**. Il ne règle pas
la source des profils candidats, et dit pourquoi.

## La règle d'axe, fixée ici

Pour un gène, dans son sous-réseau construit comme au [contrôle
d'exactitude](EXACTITUDE-PROPAGATION-GEM.md) : **l'axe est la réaction dont la
coupure du gène fait perdre la plus grande part de sa capacité initiale ; à
égalité, le plus petit identifiant.** Les réactions portées par le gène sont
exclues des candidates : coupées, elles perdent tout par construction, et un axe
qui tombe toujours sur la réaction coupée n'observe rien. Le signal exige déjà
une réaction distincte des réactions contraintes.

Trois propriétés, à vérifier par le code et non par la confiance :

1. **Aveugle à la réponse.** La fonction ne reçoit ni candidate, ni maladie, ni
   réponse attendue : elle ne prend que le réseau et le gène. Sa trace de
   provenance ne contient que des champs issus du réseau.
2. **Identique pour tous les cas.** Une seule règle, sans paramètre libre, sans
   exception par cas.
3. **Fixée avant les réponses.** Le nom de la règle et l'empreinte du modèle sont
   écrits dans le code et vérifiés avant lecture.

### Une objection à traiter de face

Le [contrôle d'exactitude](EXACTITUDE-PROPAGATION-GEM.md) s'interdit de publier
les pertes réaction par réaction, « pour ne sélectionner aucune réaction sur son
écart ». Choisir l'axe sur sa perte semble faire l'inverse. La différence est
réelle et doit être écrite : là-bas on refusait de choisir **quels cas** retenir,
ici on choisit **quelle réaction observer à l'intérieur d'un cas déjà tiré**, par
une règle uniforme. Le premier choix fabrique un résultat ; le second est une
convention de mesure. La convention reste arbitraire : c'est précisément ce que
les témoins négatifs ci-dessous servent à chiffrer.

## Les témoins négatifs

Deux témoins, calculés par le même code, sur les mêmes sous-réseaux :

- **Permutation des gènes** : appliquer à un gène l'axe dérivé d'un autre gène du
  tirage. Décaler circulairement la liste d’un rang, sans remplacer un axe absent.
- **Axe tiré au hasard** : remplacer l'axe par une réaction tirée du sous-réseau,
  graine 42. Réinitialiser la graine par sous-réseau trié.

Pour chaque témoin, compter les désignations, les cas où les deux axes
sont disponibles et les identifiants identiques parmi eux. Le tirage au
hasard porte sur tout le sous-réseau. Une coïncidence ne mesure aucune
performance de classement. Sans profils candidats, le classement reste
suspendu. Par « plupart », on entend strictement plus de la moitié des
30 gènes. À égalité exacte des effectifs, ne pas conclure.

Un axe produit par un témoin porte la mention `témoin négatif` dans sa
provenance, et **une mesure refuse un tel axe** plutôt que de la rendre. Le
refus est testé, pas seulement documenté : c'est le garde-fou qui empêche qu'un
profil de mise au point entre par accident dans un passage mesuré.

## Ce qui reste insuffisant, et doit le rester

La **source des profils candidats** n'est pas fournie par ce plan. Une maladie
candidate n'a pas de signature métabolique dans Human-GEM, et la lui donner par
une base d'associations gène–maladie ferait rentrer par la fenêtre exactement ce
qu'Open Targets agrège déjà. Tant qu'aucune source indépendante n'existe, le bras
D rend **`données insuffisantes`**, et le code le fait respecter : aucun profil
inventé ne peut servir à une mesure publiée. C'est un résultat négatif, pas un
chantier en attente, et il doit être écrit comme tel.

## Mesure et conclusions écrites d'avance

Mesure principale, sur les 30 sous-réseaux déjà tirés : **la part des gènes pour
lesquels la règle désigne un axe unique**, sans égalité à la tolérance près et
sans perte nulle partout.

- **Axe unique pour une large part des gènes** → la règle est utilisable, et son
  arbitraire est chiffré par les deux témoins.
- **Axe indéterminé pour la plupart** → la règle est inutilisable telle quelle, à
  écrire ainsi, sans en essayer une seconde dans la foulée : une règle choisie
  après avoir vu qu'elle marche n'est plus aveugle.

## Sources

Human-GEM 2.2.0, CC BY 4.0, empreinte vérifiée avant lecture, gardé hors du
dépôt. `scipy==1.18.1`, `numpy==2.5.5`.
