# Moteur 3 — un axe unique pour 3 gènes sur 30

Le 30 décembre 2026, la règle de perte relative maximale fournit un axe
unique pour **10 %** des gènes étudiés. Conformément au [plan](plans/PROVENANCE-AXES-MECANISTIQUES.md),
ne pas retenir cette règle pour généraliser le classement. Aucune seconde
règle n’a été essayée sur ces cas.

| Résultat sur les mêmes 30 sous-réseaux que le [contrôle d’exactitude](EXACTITUDE-PROPAGATION-GEM.md) | Gènes |
|---|---:|
| Un seul axe à la tolérance près | 3 |
| Plusieurs axes au maximum, départagés par identifiant | 3 |
| Aucune perte mesurable | 23 |
| Aucune capacité initiale exploitable | 1 |

La règle désigne six axes en comptant les départages. Aucun des 24 cas
d’abstention n’a été retiré du dénominateur. Les réactions directement
contraintes sont exclues des axes candidats.

## Ce que permettent les témoins

La permutation circulaire donne un axe présent dans le réseau destinataire
pour un seul gène. Ce gène n’a pas d’axe principal, donc il existe **zéro
paire comparable**. Ce témoin ne permet aucune conclusion sur la spécificité.
Le tirage aléatoire fournit 30 axes dont six comparables. Aucun des six
ne coïncide avec celui de la règle. Une différence d’identifiant ne démontre
aucun gain prédictif.

L’[écart entre propagation et solveur](EXACTITUDE-PROPAGATION-GEM.md)
portait sur les capacités. Il ne garantit pas de pouvoir choisir un axe
unique. Ce contrôle ne mesure aucun classement de maladies. Il manque
toujours des profils candidats indépendants. Les cas réservés restent fermés.

## Traçabilité

[Code](../src/provenance_axes_mecanistiques.py) et plan publiés dans
`91604ca` avant calcul. Human-GEM 2.2.0, empreinte vérifiée, même graine 42
et mêmes 30 premiers gènes que le contrôle précédent sans exclusion.
Appel local à `provenance()` avec suppression de la clé `axes_par_gene`
avant toute sortie. Aucun axe individuel conservé dans le rapport.
Le SHA-256 de `data/audit-graphe/provenance-axes-agregats.json` hors Git est
`b76320aab87c7205c886acae9564af4f20a62b4bd377d9646aa70bc9d7d26a7b`.
