# Le classement conserve-t-il le rang quand ClinVar ne cite plus la cible ?

Le 23 décembre 2026, le contrôle de développement a conservé les vingt
[candidates Open Targets](SOURCES-CANDIDATES-OT.md) de chaque témoin.
Il a retiré des conditions [ClinVar](SOURCES.md) toutes les occurrences
de l’identifiant attendu après normalisation. Le rang commence à 1.

| Témoin | Open Targets seul (B) | Combinaison (C) | C après retrait | Autres conditions appariées |
| --- | ---: | ---: | ---: | ---: |
| HBB | 2 | 2 | 6 | 5 |
| PAH | 1 | 1 | 1 | 0 |

Sur HBB, cinq autres conditions passent devant la cible après retrait.
Sur PAH, aucune autre condition ne s’apparie. La première place vient
déjà d’Open Targets. La combinaison ne gagne de place sur aucun de ces
deux témoins, même avant le retrait.

La règle C place les candidates nommées en premier et conserve l’ordre
de B dans chaque groupe. Une cible non nommée garde donc devant elle
toutes les candidates qui la précédaient déjà. Elle peut aussi être
dépassée par les candidates nommées qui la suivaient. Ce mécanisme seul
ne peut jamais améliorer son rang. Le [test](../tests/test_masquage_clinvar.py)
vérifie cette propriété sur toutes les sélections de six candidates fictives.

Les deux cibles sont connues et ont des contributions UniProt dans Open
Targets. Le retrait d’un identifiant ne supprime pas les reprises indirectes.
Ces rangs ne constituent donc ni une validation indépendante ni une mesure
de découverte. Le prochain signal doit pouvoir départager les candidates
non nommées avec des données indépendantes de la condition attendue.

Reproduction hors ligne avec `python -B -m src.masquage_clinvar`. Les
quatre archives sont vérifiées avant usage. Aucun accès aux 120 cas, aucune
réservation et aucune modification de la règle de classement.
