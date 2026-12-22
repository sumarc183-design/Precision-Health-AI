# Variants au-delà des substitutions faux-sens

Le parcours de développement précédent filtre les annotations sans score
AlphaMissense. La fonction `describe` de `src/consequences_variants.py`
lit séparément des termes déjà fournis par une annotation de type VEP.
Elle ne demande aucun score.

Sur un contig fictif, les tests couvrent un stop prématuré, un décalage
du cadre, les sites donneur et accepteur et une insertion ou délétion en
phase. Le contrat suppose les mêmes coordonnées et la même représentation
des allèles des deux côtés, avec `-` pour une séquence vide. Un seul
transcrit correspondant à l’allèle demandé doit être retrouvé. Les termes
additionnels sont conservés sans les interpréter.

Le lecteur vérifie l’identité de l’entrée et reprend les termes déclarés.
Il ne vérifie pas leur exactitude biologique et ne conclut ni à une perte
de fonction ni à un effet sur l’épissage. Il reste à vérifier la normalisation
sur des réponses publiques versionnées et à intégrer ce lecteur au moteur 1.
Aucun classement ni protocole d’évaluation n’a changé.
