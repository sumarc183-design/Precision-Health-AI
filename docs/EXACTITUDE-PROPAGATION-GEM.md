# Moteur 3 — la règle sans solveur ne tient pas sur le réseau réel

**Sur des branches fictives disjointes, la propagation des bornes retrouvait
exactement la limite du solveur. Sur 30 sous-réseaux tirés de Human-GEM, elle
s'en écarte sur 116 réactions de 3 600, soit 3,22 %, dans 10 sous-réseaux sur
30.** La programmation linéaire n'est donc pas redondante sur cette topologie.
Cela ne dit rien d'un gain face à Open Targets, ni d'une capacité à prédire une
réponse réelle.

## Pourquoi ce contrôle

La [comparaison du 29 décembre](CONTRASTE-CAPACITES.md) laissait un point ouvert
dans sa propre décision : la propagation retrouvait la limite exacte sur des
branches disjointes, et « cela ne prouve pas qu'elle soit exacte sur un réseau
quelconque ». Tant que ce point restait ouvert, rien ne distinguait la brique
mécanistique d'une arithmétique de bornes — et le calcul de flux est le seul
ingrédient du projet qu'aucun agrégateur ne fournit. Le
[plan](plans/EXACTITUDE-PROPAGATION-GEM.md) a été commité avant tout calcul.

## Ce qui a été comparé

Trente sous-réseaux, tirés des 2 859 gènes porteurs d'au moins une réaction,
ordre `ensembl`, graine 42. Chacun part des réactions du gène et s'étend de
proche en proche jusqu'à 120 réactions. Pour chaque réaction : la capacité
maximale exacte par programmation linéaire, et la borne supérieure rendue par
`propager`. Aucun sous-réseau n'a été écarté.

| Mesure | Valeur |
|---|---:|
| Sous-réseaux retenus | 30 |
| Sous-réseaux écartés | 0 |
| Réactions comparées | 3 600 |
| **Réactions divergentes (> 1e-6)** | **116 (3,22 %)** |
| Sous-réseaux montrant au moins une divergence | 10 |
| Écart relatif maximal | 1,0 |
| Bornes inférieures au maximum exact | **0** |

La dernière ligne est un contrôle de correction, pas un résultat : la
propagation relâche des contraintes, sa borne ne peut pas descendre sous le
maximum exact. Elle ne l'a fait sur aucune des 3 600 réactions, donc la
comparaison porte bien sur ce qu'elle prétend mesurer. Un écart relatif de 1,0
correspond à une capacité exacte nulle en regard d'une borne non nulle : la
règle annonce un débit possible là où le solveur démontre qu'il ne l'est pas.

## Le signe que le classement consomme

Mesure secondaire, calculée dans le même passage : après coupure du gène, le
signe de la différence des pertes relatives entre deux réactions. **1 065 couples
discordants sur 12 297, soit 8,66 %, dans 5 sous-réseaux sur 30.**

| Gène | Réactions du gène | Réactions divergentes | Écart maximal | Couples | Couples discordants |
|---|---:|---:|---:|---:|---:|
| ENSG00000117394 | 7 | 13 | 1,0 | 2 775 | 746 |
| ENSG00000198786 | 2 | 6 | 1,0 | 1 770 | 171 |
| ENSG00000117480 | 3 | 18 | 1,0 | 378 | 75 |
| ENSG00000167701 | 3 | 6 | 1,0 | 1 711 | 58 |
| ENSG00000130714 | 1 | 0 | 0 | 120 | 15 |
| ENSG00000156222 | 7 | 48 | 1,0 | 741 | 0 |
| ENSG00000118094 | 2 | 12 | 1,0 | 21 | 0 |
| ENSG00000120329 | 29 | 7 | 1,0 | 21 | 0 |
| ENSG00000130997 | 1 | 4 | 1,0 | 120 | 0 |
| ENSG00000182272 | 3 | 1 | 1,0 | 6 | 0 |
| ENSG00000032444 | 2 | 1 | 1,0 | 28 | 0 |

Les dix-neuf autres sous-réseaux tirés sont à zéro sur les deux mesures. Deux
observations méritent d'être lues ensemble :

- six sous-réseaux divergent sur les capacités sans qu'aucun couple ne change de
  signe : une borne trop large ne déplace pas forcément le classement ;
- un sous-réseau, `ENSG00000130714`, ne montre **aucune** divergence de capacité
  et pourtant quinze couples discordants. L'accord avant la coupure ne se
  transporte donc pas aux pertes après la coupure, et vérifier les capacités ne
  suffit pas à vérifier le signal.

## Ce que cela change, et ce que cela ne change pas

La décision de la comparaison précédente — « conserver la propagation comme
référence obligatoire » — tient toujours, mais son statut change : ce n'est plus
une rivale qui fait aussi bien, c'est une approximation dont on sait maintenant
qu'elle se relâche sur le réseau réel, rarement et de façon concentrée. Le
solveur a donc une contribution propre, mesurée ici pour la première fois.

Trois limites, qui ne sont pas des précautions de style :

- **96,8 % des réactions et 91,3 % des couples restent identiques.** La règle
  sans solveur suffit dans la grande majorité des cas ; la contribution du
  solveur est étroite.
- **3 017 réactions sur 3 600 n'ont pas de perte relative définie**, leur
  capacité initiale étant nulle dans le sous-réseau découpé. Le découpage à 120
  réactions en est la cause directe.
- **Rien au-delà de 120 réactions.** Un écart mesuré à cette échelle ne se
  transporte pas au réseau entier, dans un sens comme dans l'autre.

Aucun de ces chiffres ne se convertit en gain face à Open Targets ni en
pertinence thérapeutique.

## Reproduire

`python -B -m src.exactitude_propagation_gem` dans l'environnement de
`requirements-flux.txt`, avec Human-GEM 2.2.0 (empreinte vérifiée avant lecture)
dans `data/audit-graphe/`, gardé hors du dépôt. Le calcul est déterministe : deux
exécutions ont rendu les mêmes chiffres. Les
[tests](../tests/test_exactitude_propagation_gem.py) couvrent la lecture des
bornes, le plafond du sous-réseau, la libération des métabolites de bord, les
motifs d'exclusion et le contrôle de relâchement. Les capacités réaction par
réaction ne sortent pas du programme : aucune réaction n'est choisie sur son
écart.
