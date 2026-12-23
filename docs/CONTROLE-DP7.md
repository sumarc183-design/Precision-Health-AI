# Contrôle de développement DP7

Le [lecteur](../src/controle_dp7.py) réalise uniquement le contrôle de
complétude et de qualité prévu par le [plan HTS](plans/QUALITE-HTS.md)
et les [listes d’origines](plans/LISTES-PRISM.md). Aucun entraînement,
aucune comparaison sur les origines restantes et aucun accès aux valeurs DP8.

Depuis la racine, la commande suivante vérifie les listes et le plan
sans ouvrir les matrices numériques.

```powershell
python -B -m src.controle_dp7
```

Le 23 décembre 2026, le précontrôle retrouve 284 origines, 13 supports
et 4 139 sorties. Une vérification de charge sur les 14 961 colonnes HTS
a utilisé uniquement des nombres fictifs, identiques entre origines.
Le passage de ces 284 lignes artificielles ne préjuge pas de la couverture
réelle des mesures. Les [tests](../tests/test_controle_dp7.py) vérifient
aussi les refus et l’absence de conversion des champs hors sélection.

## Exécution réelle

Après commit des deux plans et de leurs dépendances, depuis le dépôt Git,
la commande suivante produit le bilan agrégé sur DP7.

```powershell
python -B -m src.controle_dp7 --mesurer-dp7
```

Le lecteur vérifie que les deux plans locaux correspondent à HEAD. Il contrôle
les [empreintes et axes](AXES-MATRICES-PRISM.md) des fichiers communs aux
deux lots. Cette vérification parcourt leurs octets. La conversion numérique
intervient uniquement sur les lignes DP7 et, pour PRISM, les colonnes HTS.
Les valeurs ARN doivent être finies. Le zéro est permis pour l’expression.
Les valeurs HTS doivent être finies et strictement positives.

Le rapport distingue les profils ARN complets, les lignes HTS complètes,
celles qui passent la séparation des témoins sur les 13 supports, puis
l’intersection des deux sources. Les motifs de refus HTS indiquent la
première cause par ligne. Les absences ARN et les refus HTS peuvent
concerner la même origine. Toute perte interdit la conclusion sur le
panel prévu. Ne remplacer aucune origine et ne pas ouvrir DP8 pour y remédier.
