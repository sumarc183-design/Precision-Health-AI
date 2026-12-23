# AlphaMissense et mesures fonctionnelles, développement du 23 décembre 2026

## Plan fixé avant téléchargement des prédictions

Comparer séparément les trois jeux [déjà retenus](EXTENSION-FONCTION.md).
Aucune nouvelle sélection sur les résultats. Les scores expérimentaux ont
déjà servi à l’inventaire. Ce contrôle exploratoire ne constitue donc pas
un test indépendant. Aucun passage sur les 120 cas ni modification du classement.

Mesure principale par expérience, corrélation de rang de Spearman entre
la prédiction AlphaMissense et la colonne expérimentale `score` telle quelle.
Conserver le signe, sans choisir l’orientation après lecture. Employer les
rangs moyens pour les ex æquo. Une corrélation négative indique que les
prédictions élevées tendent à accompagner des scores expérimentaux plus bas.

Comparer sur les mêmes lignes à une règle fixe sans apprentissage, valant 1
pour un changement de groupe et 0 sinon. Les groupes simplifiés sont D/E,
K/R et les autres résidus. Cette référence ne représente ni l’état de l’art
ni un modèle physique. Si une série est constante, ne pas inventer de corrélation.

Exiger l’accession attendue, les positions de référence, les deux résidus
et un score fini par substitution. Vérifier la concordance sur le segment
entier de la cible. Refuser les doublons, les archives modifiées et les
appariements incomplets. Reprendre les exclusions historiques 514 et 178
ainsi que le décalage 853 du domaine CBL. Ne pas agréger les deux conditions
KCNQ1, ne pas calculer de significativité sur des substitutions dépendantes.

## Registre

Prédictions de Cheng et coll., AlphaMissense (2023), fichiers par protéine
de la [base AlphaFold](https://alphafold.ebi.ac.uk/faq), licence
[CC BY 4.0](https://github.com/google-deepmind/alphamissense).
Les fichiers ne portent pas de numéro de révision explicite. La version
locale est identifiée par la date HTTP et le SHA-256 des octets reçus.
Les données sont conservées hors Git sous `data/controle-am/`.

- [P22681](https://alphafold.ebi.ac.uk/files/AF-P22681-F1-aa-substitutions.csv), Tue, 30 Sep 2025 16:25:18 GMT, reçu le 2026-12-23, `a02ed81d257dca4ad6ee96789737a50cbe92b2b6703bfe5722dab89c2d5f8e49`
- [P51787](https://alphafold.ebi.ac.uk/files/AF-P51787-F1-aa-substitutions.csv), Tue, 30 Sep 2025 16:24:57 GMT, reçu le 2026-12-23, `9842805124a91f5d73be18898c6d5b04342990489a0fb2a8c9194be3b3cc66e2`

## Résultats exploratoires

| Expérience | Paires | ρ AlphaMissense | ρ référence simple |
| --- | ---: | ---: | ---: |
| CBL, stabilité du domaine | 850 | −0,309 | +0,110 |
| KCNQ1, fonction avec coexpression | 11 464 | −0,344 | −0,037 |
| KCNQ1, fonction du variant seul | 10 951 | −0,485 | −0,056 |

Tous les résidus de référence correspondent sur les 46 positions CBL et
les 676 positions KCNQ1. Toutes les substitutions retenues dans l’inventaire
ont une prédiction. Les résultats ont été vérifiés avec SciPy, avec un écart
inférieur à 10⁻¹² pour les six coefficients.

La relation inverse est plus marquée en valeur absolue avec AlphaMissense
qu’avec la référence choisie. Cette référence est faible. Le coefficient
ne mesure ni une probabilité de maladie ni un gain de rang pour une maladie.
L’effet observé peut refléter des différences entre positions. Les deux
conditions KCNQ1 partagent une publication et 10 630 substitutions.

## Provenance et limites

La [publication AlphaMissense](https://github.com/google-deepmind/alphamissense)
date de 2023. Les jeux MaveDB ont été publiés en mai 2024 pour CBL et en
octobre 2026 pour KCNQ1. Les horodatages HTTP de 2025 précèdent uniquement
les deux dépôts KCNQ1. Ils ne datent pas la génération des prédictions.
Les dates de diffusion ne suffisent pas à exclure un partage préalable
de données ou un recouvrement indirect. L’indépendance reste non démontrée.

Les fiches KCNQ1 mentionnent une calibration clinique. Seule la colonne
expérimentale est lue, sans classe clinique. AlphaMissense estime la
pathogénicité et ne prédit pas directement la stabilité ou la fonction
mesurée. Voir les [limites du modèle](https://alphafold.ebi.ac.uk/faq).
Aucun seuil de décision, aucune pondération dans le classement.

Rejeu local sous Python 3.12 avec `python -B -m src.comparaison_fonction_am`.
Les fichiers bruts restent hors Git. Le plan de développement a été écrit
avant le calcul et sera versionné avec le résultat. Il ne s’agit pas d’un
protocole de test préenregistré.
