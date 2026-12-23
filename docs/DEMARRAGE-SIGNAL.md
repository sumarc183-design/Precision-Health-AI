# Temps de démarrage du signal et de la fusion

Mesure locale du 22 décembre 2026 sous Windows, Python 3.12.10, dans
l’environnement de flux. Chaque observation démarre un nouveau processus
avec `python -B -X utf8`. Une exécution de chauffe est exclue, puis la médiane
porte sur cinq exécutions. Le temps inclut la création du processus, les
imports et la production de sa sortie.

| Commande | Avant | Après | Rapport des médianes |
| --- | ---: | ---: | ---: |
| Lecture d’un profil fictif | 1 637,7 ms | 236,5 ms | 6,9× |
| `-m src.fusion_preuves` sur les deux archives de développement | 3 005,8 ms | 952,4 ms | 3,2× |

Pour reproduire la première commande, passer le fragment suivant à `-c`.

```python
from src.signal_capacite import capacity_signal
report = dict(statut="mesurable", gene="X", reaction="R", sens="direct", contraintes=["C"],
              profil=[dict(activite_pct=p, capacite=p) for p in (100, 0, 1, 5, 10, 25, 50)])
print(capacity_signal(report, "X"))
```

Le contrôle a comparé les SHA-256 de la sortie standard avant et après
modification. Chaque commande a produit une seule empreinte sur les douze
exécutions. La lecture du profil évite de charger le solveur pour obtenir
sa tolérance. Un test impose l’égalité des seuils avec le calcul archivé,
dont le code et l’empreinte sont conservés.

Les deux séries ont été mesurées successivement sur une seule machine.
Les caches et la charge système peuvent influer sur les temps. Aucune
mesure ne porte sur la vitesse du solveur ou la qualité du classement.
