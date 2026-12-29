# Plan — la propagation des bornes est-elle exacte sur le réseau réel ?

Écrit et commité avant tout calcul. Développement, pas évaluation : aucun cas
réservé n'est ouvert ici.

## La question

Le [contraste des capacités](../CONTRASTE-CAPACITES.md) a laissé un point
ouvert, écrit noir sur blanc dans sa décision : sur les réseaux fictifs, une
**propagation des bornes sans solveur** retrouve exactement la limite du
solveur, et « cela ne prouve pas qu'elle soit exacte sur un réseau quelconque ».
Les branches y étaient disjointes. Dans Human-GEM elles ne le sont pas : les
métabolites sont partagés, les réactions couplées, des cycles existent.

L'enjeu n'est pas décoratif. Le calcul mécanistique de flux est le seul
ingrédient du projet qu'aucun agrégateur ne fournit. Si une règle arithmétique
sans programmation linéaire reproduit ses sorties sur le réseau réel, alors la
brique mécanistique n'apporte rien de propre, et il faudra l'écrire ainsi.

## La mesure, une seule

Pour chaque réaction d'un sous-réseau, deux nombres : la capacité maximale
exacte, obtenue par programmation linéaire, et la borne supérieure rendue par
`propager`. **Mesure principale : la part des réactions où les deux diffèrent
de plus de 1e-6 en écart relatif.** Rien d'autre ne sert de critère.

Mesure secondaire, calculée dans le même passage : pour chaque couple de
réactions comparables, le signe de la différence des pertes relatives est-il le
même avec les deux méthodes ? C'est ce signe, et lui seul, que le classement
consomme.

## Le tirage, fixé avant le calcul

- Population : les gènes de Human-GEM portant au moins une réaction, dans
  l'ordre `ensembl` déjà retenu, graine 42.
- **30 sous-réseaux.** Pour chaque gène tiré : partir de ses réactions, puis
  ajouter en largeur les réactions partageant un métabolite, jusqu'à **120
  réactions au plus**, et s'arrêter là.
- Les métabolites internes qui n'apparaissent que dans une seule réaction
  conservée deviennent échangeables. Ce découpage **retire des contraintes** :
  il facilite la tâche des deux méthodes, il ne la durcit pas. Il est écrit ici
  pour qu'on ne le découvre pas après coup.
- Un sous-réseau contenant une réaction dont le débit nul est interdit est
  **écarté et remplacé par le gène suivant du tirage**. Le nombre d'exclusions
  est publié.
- Bornes inférieures et supérieures lues dans le modèle, jamais composées à la
  main.

## Les conclusions, écrites d'avance

- **Aucune divergence sur les 30 sous-réseaux** → sur cette topologie et à cette
  échelle, le solveur n'ajoute rien de mesurable à ce signal. À écrire tel quel,
  et à porter dans la note continuer / pivoter / arrêter.
- **Divergence sur un sous-réseau au moins** → la part des réactions concernées
  et l'écart relatif maximal sont publiés. Une divergence dit seulement que la
  programmation linéaire n'est pas redondante ; elle ne dit pas que le solveur a
  raison, ni qu'il sert à prédire quoi que ce soit.
- **Propagation non stabilisée ou programme linéaire non résolu** → `données
  insuffisantes` pour ce sous-réseau, compté à part, jamais remplacé par une
  valeur de repli.

## Ce qui est publié, et ce qui ne l'est pas

Par sous-réseau : le gène, le nombre de réactions comparées, le nombre de
réactions divergentes, l'écart relatif maximal. **Pas les valeurs réaction par
réaction**, afin qu'aucune réaction ne soit choisie sur son écart. Les 30 gènes
se régénèrent depuis le code commité.

## Ce que ce contrôle n'établit pas

Rien sur la capacité à prédire une réponse réelle. Rien face à Open Targets.
Rien au-delà de 120 réactions par sous-réseau : un écart nul à cette échelle ne
se transporte pas au réseau entier, et c'est une limite, pas une précaution de
style.

## Sources

- Human-GEM 2.2.0, CC BY 4.0, empreinte
  `f93cab9335f919fb6a9125392191f558706eca4cbe44403508db94f8dde0a495`, gardé hors
  du dépôt.
- `scipy==1.18.1`, `numpy==2.5.5`, environnement de `requirements-flux.txt`.
