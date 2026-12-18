# Contrôle en aval du cycle de l’urée — 18 décembre 2026

## Question et sélection avant calcul

Sur les six témoins d’intégration du [protocole](PROTOCOLE-MOTEUR-1-VERS-3.md),
OTC et ASS1 appartiennent à deux étapes successives du cycle de l’urée.
Ce choix permet d’examiner un transfert entre compartiments puis un lien
dans le cytosol. Les bornes et les équations ont été lues, les capacités
des réactions directement contraintes sont déjà connues. Ces deux cas
de développement ne constituent donc pas un test indépendant.

Les fiches [OTC](https://www.uniprot.org/uniprotkb/P00480/entry),
[ASS1](https://www.uniprot.org/uniprotkb/P00966/entry) et
[ASL](https://www.uniprot.org/uniprotkb/P04424/entry), figées au
[registre](../SOURCES.md), documentent les substrats, produits et sens.
La perte de fonction est simulée séparément pour chaque gène. Aucune
activité individuelle n’est inférée.

| Contrainte | Intermédiaire | Réaction observée, laissée intacte | Hypothèse à 0 % |
|---|---|---|---|
| OTC, MAR03809 | Citrulline mitochondriale puis cytosolique, transport possible par MAR00124 | ASS1, MAR03811, sens direct | Baisse si les autres apports de citrulline ne compensent pas |
| ASS1, MAR03811 | Argininosuccinate cytosolique, MAM01366c | ASL, MAR03813, sens inverse pour produire arginine et fumarate | Perte de capacité attendue, le transport MAR09911 ne permet que la sortie |

Cette seconde attente découle de la structure du modèle. UniProt ne fournit
aucune mesure indépendante de capacité après perte de fonction et le
recouvrement de ses sources avec Human-GEM n’est pas exclu. Une concordance
ne valide donc ni une prédiction biologique ni une découverte.

## Règles figées

- Utiliser Human-GEM 2.2.0 et le solveur du §18, sans modifier les échanges.
  Conserver séparément le réseau intact puis 0, 1, 5, 10, 25 et 50 %.
  Aucun réajustement du milieu après examen des résultats.
- Mesure principale par cas, sans moyenne sur deux exemples sélectionnés,
  fraction de capacité perdue à 0 %, égale à 1 − capacité à 0 % divisée
  par la capacité intacte. La capacité est le maximum réalisable dans le
  sens retenu. Rapporter tous les niveaux pour l’incertitude résiduelle.
- Référence simple sur les mêmes colonnes et sens autorisés. Partir des
  imports permis, exiger tous les substrats et retirer la réaction contrainte
  à 0 %. Comparer uniquement la perte binaire d’accès à la perte de capacité
  (≤ 10⁻⁷). Le graphe ne prédit pas de quantité. Un désaccord ne désigne
  aucun gagnant.
- Accès initial absent ou capacité initiale ≤ 10⁻⁷, cas non informatif.
  Si une optimisation échoue, rendre le cas non mesurable. Sans information
  requise, rendre « données insuffisantes ». Une empreinte incohérente
  interrompt l’exécution. Publier chaque cas, sans remplacement.
- Exécution unique par `python -B -m src.aval_uree --modele CHEMIN/Human-GEM.yml`.
  Le programme exige le plan et le code commités, puis réserve un répertoire
  local exclusif. Les deux cas repartent du réseau intact. Aucun accès
  aux vingt comparateurs, au classement scellé ou au test CellGemma.
