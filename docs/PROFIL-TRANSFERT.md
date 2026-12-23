# Coût et reproductibilité du transfert entre gènes

Le 23 décembre 2026, la commande `python -B -X utf8 -m src.profil_transfert`
a exécuté six fois le [contrôle de transfert](TRANSFERT-FONCTION.md)
dans six processus distincts sous Windows, Python 3.12.10. La première
exécution sert à la chauffe. Les cinq suivantes donnent les mesures locales.

| Indicateur | Valeur |
| --- | ---: |
| Durée médiane, lancement et lecture des archives inclus | 3,78 s |
| Temps CPU médian du calcul et des imports du module de transfert | 2,72 s |
| Maximum des pics de mémoire résidente des processus enfants | 33,97 Mio |

Les six sorties agrégées donnent la même empreinte SHA-256 après
sérialisation JSON avec clés triées. La commande échoue dès qu’une sortie
diffère de la référence inscrite dans le code. En cas d’archive absente,
elle renvoie « données insuffisantes ». Les [tests du contrôle](../tests/test_profil_transfert.py)
sont autonomes et le rejeu complet nécessite les archives locales.

L’empreinte vérifie la stabilité numérique des résultats dans cet
environnement. Elle ne prouve ni leur exactitude scientifique ni leur
portabilité bit à bit. Aucun seuil de temps machine n’est imposé.
Les mesures ne concernent pas les calculs sur génome complet.
