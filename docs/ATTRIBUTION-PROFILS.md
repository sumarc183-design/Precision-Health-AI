# Contrôle de l’attribution des profils fictifs

Le 31 décembre 2026, le [contrôle](../src/attribution_profils.py) a refusé
les 23 permutations non identiques de quatre profils. Le catalogue intact
a produit la proposition synthétique attendue. Ces 24 configurations
réutilisent les mêmes quatre fiches. Elles ne mesurent aucune performance
biologique.

## Ce que le contrôle vérifie

La [recherche hors liste](HYPOTHESES-HORS-LISTE.md) peut changer de
proposition lorsque deux signatures sont échangées. La nouvelle entrée
`rechercher` exige le registre, son empreinte attendue, les archives,
le catalogue soumis et les contrastes. Avant tout classement, elle vérifie
l’inventaire complet, y compris les fiches déjà citées, et pour chacune
l’empreinte, l’identifiant, la date, la présence d’une version et d’une
licence, puis l’accord exact du profil avec la fiche archivée.

Les références déclarées sont comparées à celles des trois sources
UniProt, ClinVar et Open Targets. Un identifiant de publication ou
d’organisme commun, une liste incomplète ou des référentiels incompatibles
entraînent une abstention. En cas de refus, la fonction renvoie
« données insuffisantes » sans appeler le classement. Les identifiants
des exemples sont fictifs.

## Contre-exemple

Si une permutation précède l’archivage et que le registre de référence
reprend lui-même l’erreur, les quatre fiches sont cohérentes entre elles.
Le [test](../tests/test_attribution_profils.py) montre que cet ensemble
passe avec sa propre empreinte et échoue avec celle du registre original.
Il faut donc conserver l’empreinte de confiance séparément et vérifier
l’attribution auprès de sources indépendantes avant de la figer.

L’exemple fixe le SHA-256 du registre fictif dans le code. Cette vérification
ne certifie ni la licence, ni l’exhaustivité des références, ni la validité
des contrastes biologiques. Le module reste hors du portail et du passage
unique. Aucun cas réservé, aucune réponse expérimentale ni API utilisés.

Reproduire avec `python -B -m src.attribution_profils` dans
l’[environnement de simulation](../requirements-flux.txt).
