# Moteur 3 — ce que l’amplitude change dans le classement

**Le contraste départage deux baisses de même signe. Une règle de
propagation simple fait aussi bien que le solveur sur ces réseaux fictifs.**
Aucun résultat sur la capacité à prédire une réponse réelle.

## Ce qui a changé

Le [signal précédent](ABLATION-SIGNAL-CAPACITE.md) valait −1 chaque fois
qu’il était exploitable. Le [nouveau module](../src/contraste_capacites.py)
calcule, pour deux réactions en sens direct, la perte relative à leur
capacité initiale respective. Il compare ces pertes aux mêmes six niveaux
d’activité. Il s’abstient si le sens de la différence varie ou si une
égalité est possible à la tolérance près. Les extrêmes décrivent les six
scénarios discrets, sans garantie entre deux niveaux.

Exemple avec des détours de capacités 1 et 2. Les deux capacités baissent.
La première perd entre 4,44 et 8,89 points de pourcentage de plus que la
seconde. Le signal place les hypothèses prévoyant une perte plus forte
du premier axe devant celles qui prévoient l’inverse. La fonction
`classement_developpement` conserve toutes les candidates et leur ordre
C dans chaque groupe. Elle n’utilise pas la réponse attendue.

## Comparaison du 29 décembre 2026

Le [plan de développement](plans/CONTRASTE-CAPACITES.md) décrit le calcul
analytique qui sert de contrôle. Plan local, sans préenregistrement Git.
Le premier exercice donne 4 premiers rangs conformes sur 4 au solveur
et au plafond corrigé. L’extension exploratoire ajoute une limite
d’évacuation intermédiaire et inclut les exemples initiaux.

| Méthode | Premiers rangs conformes sur 12 | Abstentions sur ces 12 | Abstentions sur les 6 symétries |
|---|---:|---:|---:|
| Signe uniforme, ordre initial conservé | 6 | 0 | 0 |
| Plafond local | 0 | 12 | 6 |
| Plafond après retrait des détours impossibles | 8 | 4 | 6 |
| Propagation des bornes sans solveur | 12 | 0 | 6 |
| Contraste des capacités du solveur | 12 | 0 | 6 |

Les douze ordres proviennent de six réseaux asymétriques, chacun présenté
deux fois. L’inversion des branches réutilise la même construction.
Les six symétries correspondent à trois réseaux présentés deux fois.
Le signe uniforme conserve l’ordre par construction. Il s’agit du
comportement à égalité, pas d’une exécution du classement Open Targets.
La propagation resserre les intervalles admissibles bilan par bilan.
Sur ces branches disjointes elle retrouve la limite exacte. Cela ne
prouve pas qu’elle soit exacte sur un réseau quelconque.

## Décision

Conserver la propagation comme référence obligatoire pour la prochaine
comparaison de ce signal. Aucun bénéfice propre au solveur n’est établi.
La règle peut changer le premier rang mais les profils de deux hypothèses
sont fictifs et le résultat attendu découle du même réseau. Avant une
validation sur des cas non préparés, fixer les axes et établir la provenance
des profils de contraste indépendamment de la vérité. Les profils de signe
existants ne permettent pas de déduire une amplitude. Ne pas convertir
ces résultats en gain face à Open Targets ou en pertinence thérapeutique.

Reproduire avec `python -B -m src.contraste_capacites` dans l’environnement
de `requirements-flux.txt`. Les [tests](../tests/test_contraste_capacites.py)
couvrent notamment l’inversion de rang, le changement d’unités, les profils
incomplets et les désaccords entre scénarios. Aucun fichier de données requis.
