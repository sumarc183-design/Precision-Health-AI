# Contrôle de méthode du 17 décembre — isoler le signal métabolique

**Exercice fictif du sprint.** Aucun appel à Human-GEM, aucune donnée
biologique observée, aucun calcul sur les tirages. Ce contrôle ne modifie
ni le protocole généraliste ni son verdict. Il vérifie qu'une règle candidate
peut gagner, perdre et s'abstenir sans lire la réponse attendue.

## Comparaison proposée pour une future expérience distincte

Conserver P, A, B et C sur les mêmes candidates. D ajoute à C un profil
de directions métaboliques. **D − C** en rang réciproque moyen apparié serait
la seule mesure principale, car elle isole l'ajout du signal. D − B serait
secondaire. Intervalles par rééchantillonnage des gènes. Couverture et motifs
d'abstention à publier séparément sur l'ensemble tiré. Mesurer aussi la
performance de C sur les cas exclus de D pour rendre visible la sélection.
Si D ne peut ranger les candidates, enregistrer son abstention, sans lui
attribuer le résultat de C. Pas de conclusion favorable sans au moins 30
cas comparables, une borne basse strictement positive, une provenance
indépendante établie et les barrières du protocole satisfaites.

## Contrôle fictif

Le [code](../../src/controle_classement_metabolique.py) utilise uniquement les
directions communes renseignées pour toutes les candidates et pour le cas.
Les valeurs +1 et −1 représentent deux directions opposées. L'entrée du cas
devrait être stable sur les scénarios d'activité résiduelle. Les profils
candidats devraient venir d'une source indépendante, identique pour tous
les cas et fixée avant de connaître leurs réponses. Aucun profil de ce type
n'est fourni aujourd'hui. Trier par nombre de concordances, préserver C à
égalité, s'abstenir sans axe commun exploitable.

Sur trois identifiants fictifs sans indication ClinVar, la deuxième candidate
passe première. Selon la réponse de contrôle, le même classement obtient
+0,50, −0,50 ou 0 de différence de rang réciproque. Ce sont des tests de
comportement, sans portée prédictive. Il reste à vérifier que les profils
sont disponibles et comparables, que les simulations distinguent les
variants et que les contradictions sont tracées. Aucun de ces points ne peut
être déduit des tests synthétiques.

## Liaison en développement du 21 décembre 2026

Le [calcul du signal](../../src/signal_capacite.py) reçoit la réaction
observée, son sens, le gène et les sept capacités. Il exige une réaction
distincte des réactions contraintes et les six niveaux résiduels complets.
Une baisse par rapport au réseau intact doit dépasser la tolérance numérique
de 10⁻⁷ à chaque niveau, y compris à 50 %. Une baisse uniquement à 0 %
entraîne une abstention. Cette tolérance ne définit aucun seuil biologique.

Le signal porte uniquement sur la capacité maximale dans le sens demandé.
Resserrer les bornes réduit l'ensemble des solutions réalisables. La capacité
peut donc baisser ou rester inchangée. Une hausse au-delà de la tolérance
signale une incohérence. On ne peut en déduire la direction du flux réel
ou d'une concentration.

Dans les [quatre réseaux fictifs](../COMPARAISON-AVAL-SYNTHETIQUE.md),
trois profils produisent une baisse stable et le secours complet entraîne
une abstention. Les [tests](../../tests/test_signal_capacite.py) utilisent
des profils candidats opposés inventés pour vérifier le tri. Le même axe
orienté dans le même sens doit être renseigné pour chaque candidate.
Les trois baisses ont le même signe. Ce contrôle ne démontre donc aucune
discrimination entre variants et ne fournit aucune preuve de gain.
