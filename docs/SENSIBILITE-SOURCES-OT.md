# Sensibilité du classement au retrait de sources

**Le 31 décembre 2026, aucune amélioration de rang sur les deux témoins
de développement.** L'ordre initial d'Open Targets est conservé comme
comparateur. La règle simple retrouve le rang des deux maladies connues.

| Témoin | Rang Open Targets | Sources positives restantes pour la cible | Rang par décompte | Retraits supplémentaires |
|---|---:|---:|---:|---:|
| HBB | 2 | 5 | 2 | 8 |
| PAH | 1 | 7 | 1 | 10 |

## Ce qui a été mesuré

Les deux listes de vingt maladies proviennent des [archives 26.09](SOURCES-CANDIDATES-OT.md).
Le [module](../src/sensibilite_sources_ot.py) vérifie les empreintes avant
décodage. Il écarte les sources UniProt et EVA, y compris les identifiants
préfixés par `uniprot_` ou `eva_`, puis compte une fois chaque autre source
à score strictement positif. Les scores globaux et les rangs initiaux
n'interviennent pas dans ce décompte. Une candidate HBB et cinq candidates
PAH restent sans soutien comptabilisé. Elles sont conservées.

Le meilleur rang possible vaut un plus le nombre de candidates strictement
devant la cible. Le pire inclut toutes les ex æquo. Une cible sans soutien
entraîne une abstention. Pour chaque source restante présente sur la page,
on la retire à toutes les candidates à la fois, puis on la rétablit avant le
retrait suivant. Aucun retrait ne provoque d'abstention sur ces deux témoins.

- Pour HBB, retirer ClinGen ou IMPC donne une égalité aux rangs 1 et 2.
  Retirer `clinical_precedence` ou `gene_burden` place la cible dans une
  égalité aux rangs 2 à 5. Aucun retrait ne place HBB seul en tête.
- Pour PAH, la cible reste seule en tête après chacun des dix retraits.
  Elle était déjà première chez Open Targets.

## Portée

Les intervalles reflètent les égalités, sans interprétation statistique.
Les listes initiales ont déjà été sélectionnées par Open Targets. Des
sources distinctes peuvent reprendre les mêmes publications. Ce contrôle
ne reconstitue pas le score officiel après retrait et ne prouve aucune
indépendance. Il complète le [masquage ClinVar](MASQUAGE-CLINVAR.md).

Conserver cette règle comme comparaison descriptive. Pour tester une
découverte, il faudra aussi pouvoir proposer une hypothèse hors de la liste
initiale et obtenir une confirmation indépendante. Le passage unique reste
fermé, sans changement du [protocole](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md).

Reproduire avec `python -B -m src.sensibilite_sources_ot`. Les
[tests](../tests/test_sensibilite_sources_ot.py) couvrent notamment les
égalités, les retraits, les doublons, les abstentions et l'intégrité.
