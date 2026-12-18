# Moteurs 1 et 3 — contrôle de flux du 18 décembre 2026

**6 contrôles techniques réussis sur 6.** Sur les sept réactions, le sens
attendu reste possible à tous les niveaux positifs essayés, y compris 1 %.
Seule la borne imposée à 0 % bloque ce sens. Une activité résiduelle inconnue
ne permet donc de conclure à un blocage complet sur aucun de ces cas.

La perte de fonction est une hypothèse synthétique fournie au calcul.
Le moteur 1 ne l’a pas établie. Le [protocole, §18](plans/PROTOCOLE-MOTEUR-1-VERS-3.md)
a été commité dans `a267ba7` avant l’exécution. Les vingt comparateurs et
les 120 cas du classement sont restés hors calcul.

## Intervalles réalisables

Chaque cellule donne [minimum, maximum] en unités du modèle. Les pourcentages
multiplient les bornes initiales. Ils ne mesurent aucune activité individuelle.
Le sens attendu est inverse pour GALT et OTC, direct ailleurs.

| Gène | Réaction | Statut | 100 % | 0 % | 1 % | 5 % | 10 % | 25 % | 50 % |
|---|---|---|---|---|---|---|---|---|---|
| PAH | MAR08539 | Blocage vérifié | [0,1000] | [0,0] | [0,10] | [0,50] | [0,100] | [0,250] | [0,500] |
| FAH | MAR06778 | Blocage vérifié | [0,1000] | [0,0] | [0,10] | [0,50] | [0,100] | [0,250] | [0,500] |
| GALT | MAR04131 | Blocage vérifié | [-1000,1000] | [0,0] | [-10,10] | [-50,50] | [-100,100] | [-250,250] | [-500,500] |
| ASS1 | MAR03811 | Blocage vérifié | [0,1000] | [0,0] | [0,10] | [0,50] | [0,100] | [0,250] | [0,500] |
| OTC | MAR03809 | Blocage vérifié | [-1000,0] | [0,0] | [-10,0] | [-50,0] | [-100,0] | [-250,0] | [-500,0] |
| G6PD | MAR04304 | Blocage vérifié | [0,1000] | [0,0] | [0,10] | [0,50] | [0,100] | [0,250] | [0,500] |
| G6PD | MAR08971 | Blocage vérifié | [0,1000] | [0,0] | [0,10] | [0,50] | [0,100] | [0,250] | [0,500] |

**Ce que le réseau ajoute.** Pour OTC, les bornes initiales autorisent
[-1000,1000] mais le bilan du réseau exclut le sens positif. Cette restriction
existe déjà à 100 %. Pour les six autres réactions, les intervalles coïncident
avec les bornes fournies. Dans le sens attendu, les sept capacités maximales
en valeur absolue suivent exactement les limites imposées. Zéro reste toujours
possible. On ignore le flux réellement réalisé.

La référence topologique du §13 perd un métabolite pour G6PD et aucun pour
les cinq autres cas. Elle mesure l’accessibilité des métabolites, tandis que
ce contrôle mesure la faisabilité des flux directement contraints. Comparer
les nombres de cas positifs ne démontrerait aucune supériorité. La prochaine
évaluation doit fixer une conséquence indépendante de la borne imposée,
observable commune aux méthodes, avant de calculer quoi que ce soit.

## Vérification et restitution

Le [calcul](../src/flux_integration.py) conserve les échanges de Human-GEM
2.2.0 et impose le bilan stationnaire sur 8 349 métabolites et 12 677 réactions.
Les 98 optimisations ont abouti avec une tolérance de 10⁻⁷ sur les bilans et
les bornes. Les deux réactions G6PD sont contraintes ensemble. Chaque extremum
est optimisé séparément et les extrema ne sont pas forcément compatibles.

Exécution locale sous Python 3.12 avec NumPy 2.5.5 et SciPy 1.18.1
([versions](../requirements-flux.txt), [sources et empreintes](SOURCES.md)).
Commande utilisée dans l’environnement isolé avec le modèle vérifié.

```text
python -B -m src.flux_integration --modele CHEMIN/Human-GEM.yml
```

Le calcul refuse d’écraser le répertoire local `data/flux-local/integration-18-decembre`.
Pour consulter les profils par identifiant de gène sans recalcul, utiliser
`python -B -m src.retour_flux`. Le [lecteur](../src/retour_flux.py) vérifie
les deux manifestes de cette exécution puis chaque fichier. Une pièce manquante
donne « données insuffisantes ». Une empreinte incorrecte arrête la lecture.
Le retour est disponible pour le moteur 1 et reste exclu du classement.

| Élément de l’exécution | SHA-256 |
|---|---|
| Plan | `3f28d3e1adc4e88eb4339efa2574128ae0a0e092d7759511e197d5527e162904` |
| Calcul flux_integration.py | `ccf3805e277cc0ef82ef471bdacbea06340e1747321cd1a58cd6d23c39fa53a9` |
| debut.json | `ce8133a3a8c596af6599810c22e8c68c6124bacac4a30483caef2cb95504b7e4` |
| fin.json | `5064fd01c2cd8ed4adff6d39c6e64619be4f25cbe9c4865caa41147a0e3db0e9` |
