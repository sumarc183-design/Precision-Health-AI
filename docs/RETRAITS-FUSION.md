# Quels champs la fusion exige-t-elle ?

Le 22 décembre 2026, `python -B -m src.retraits_fusion` a rejoué les deux
rapports de développement décrits dans [l’architecture](ARCHITECTURE.md).
Chaque essai repart du rapport intact et retire un champ. La liste des
contributions Open Targets compte pour un seul champ. Le témoin doit fournir
les deux premières composantes, sinon la procédure s’abstient.

| Effet du retrait | HBB | PAH |
| --- | ---: | ---: |
| Jointure impossible | 2 | 2 |
| Abstention du moteur 1 | 10 | 10 |
| Abstention du moteur 2 | 7 | 7 |
| Statuts inchangés | 2 | 2 |

Seuls le texte de la piste et le nom de la maladie peuvent disparaître sans
changer ces statuts. L’identifiant de la maladie reste nécessaire. La sortie
globale seule aurait masqué toutes les pertes, car le moteur 3 manque déjà
dans les deux témoins.

Ces 21 retraits par cas décrivent le contrat logiciel actuel. Ils ne mesurent
ni la contribution scientifique de chaque champ ni les données minimales à
recueillir en amont. Les retraits combinés et l’effet sur le classement
restent à mesurer sur développement. Aucun cas scellé n’intervient ici.
