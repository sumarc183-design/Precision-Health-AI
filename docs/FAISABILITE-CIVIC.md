# CIViC et classement thérapeutique en oncologie

## Décision du 23 décembre 2026

Retenir CIViC pour une étude de faisabilité distincte. Indépendance et
effectif utilisable inconnus. Le [classement variant–maladie](plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md)
reste suspendu. Une réponse à un composé dans une maladie donnée ne permet
pas d'identifier la maladie causée par un variant. Aucun profil de direction
métabolique validé par ce relevé.

## Registre et contrôle

- [CIViC](https://civicdb.org/releases/licensing), CC0 1.0, [API GraphQL](https://docs.civicdb.org/en/latest/api.html),
  instantané du 23 décembre 2026, SHA-256 de la réponse brute
  `de02a93ca724273cbae764830f286626c93bc4b1e6c30f4b171a296d477ef3f4`.
  Requête, date et empreinte archivées avant lecture dans `data/controle-civic/`
  hors Git. La [requête](../src/inventaire_civic.py) ne demande que deux
  champs totalCount. Relecture locale par `python -B -m src.inventaire_civic`.
- Résultat sur toute la base courante, sans filtre de date ni de maladie,
  fiches PREDICTIVE acceptées uniquement. **195 de niveau A et 818 de niveau B**.
  Les [niveaux](https://docs.civicdb.org/en/latest/model/evidence/level.html)
  ne garantissent pas des cohortes distinctes. Aucun nombre de cas admissibles
  déduit. Aucune identité, valeur de réponse ou description clinique demandée.
- [Archives mensuelles](https://docs.civicdb.org/en/latest/using/data_releases.html)
  du 1er décembre 2025 et du 1er décembre 2026, disponibilité vérifiée par HEAD.
  Aucun export complet téléchargé. Les fichiers peuvent contenir des cas
  individuels. Ne pas les importer dans le projet.
- [Open Targets 25.03](https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/25.03/output/),
  répertoires `association_overall_direct`, `association_by_datasource_direct`,
  `drug_mechanism_of_action`, `known_drug` et `evidence` présents dans l'index.
  [Documentation](https://platform-docs.opentargets.org/data-access/datasets).
  Aucun fichier exploité. Vérifier les licences de chaque composant et
  consigner les versions, dates et empreintes avant utilisation.

## Proposition à examiner avant toute réservation

1. Choisir une date de coupure commune après publication de la version
   historique. Figer les entrées de tous les moteurs à cette date, y compris
   les tables de correspondances et les connaissances du modèle. Si une
   entrée récente ne peut être retirée, la comparaison historique est invalide.
2. Pour chaque maladie, construire la même liste de monothérapies à cible
   unique documentée à cette date, sans consulter les réponses CIViC.
   Open Targets classe des associations cible–maladie. Définir explicitement
   une référence dérivée qui attribue au composé le score direct de sa cible.
   Conserver les ex æquo au rang moyen. Comparer aussi au classement simple
   fondé sur les indications déjà connues. Consigner les composés hors liste.
3. Vérifier d'abord la disponibilité d'un export limité aux preuves agrégées
   sans texte libre, cas individuels ni données familiales. À défaut, suspendre.
   Séparer les groupes par gène, essai et cohorte. Écarter du test les cas
   de développement et les recouvrements non résolus. Exiger une première
   divulgation publique postérieure à la coupure, y compris pour les résumés,
   prépublications et résultats d'essais. Une date d'ajout CIViC ne suffit pas.
   Examiner PMID, identifiants d'essais, contributeurs et reprises indirectes
   dans toutes les entrées. Documenter séparément les pistes déjà citées.
4. Figer la [direction et la signification](https://docs.civicdb.org/en/latest/curating/evidence.html)
   des preuves, les contradictions et l'abstention. L'absence de fiche ne
   signifie pas résistance. Mesure principale proposée pour les groupes
   disposant des deux types de preuve, différence appariée de concordance
   entre paires de composés à sensibilité et résistance documentées pour
   le même profil et la même maladie. Accorder un demi-point aux égalités,
   puis pondérer chaque groupe également. Publier couverture et exclusions.
   Une sélection de paires documentées limite la portée du résultat.
5. Le dépôt ne fournit pas encore le classement de composés à comparer.
   Avant de consulter les résultats, construire ce classement sur développement
   séparé, puis fixer effectif minimal, contrôles négatifs, incertitude et
   traitement des abstentions dans un protocole commité. Un seul passage.
   Sans provenance vérifiable ou effectif suffisant, résultat non mesurable.
