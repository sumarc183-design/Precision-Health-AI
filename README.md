# Precision Health AI

Collaboration visant à développer une plateforme de médecine de précision pour les
équipes cliniques. Le produit vise à croiser les données génomiques et cliniques pour
éclairer le diagnostic et documenter les pistes thérapeutiques.

**Statut : étude de faisabilité.** Rien dans ce dépôt n'est un dispositif médical.

## Objectif produit et périmètre actuel

- Le produit vise une **aide au diagnostic** pour les professionnels de santé,
  avec des hypothèses expliquées et des preuves consultables.
- Le sprint actuel valide des briques expérimentales sur des cas synthétiques.
  Les fonctions diagnostiques destinées aux soins restent à développer et à valider.
- Quand les données sont insuffisantes, le système répond « données insuffisantes ».
  C'est une sortie attendue, vérifiée par des tests.
- Les calculs et les règles de sécurité sont faits par du code testé, pas par un modèle
  de langage.

## Données

- Données publiques en accès libre, ou synthétiques générées dans ce dépôt.
- **Aucune donnée de patient réel**, nulle part : ni dépôt, ni notebook, ni API.
- Chaque source est enregistrée dans [docs/SOURCES.md](docs/SOURCES.md) avec sa version,
  sa licence, sa date et son empreinte, **avant** d'être utilisée.

## Architecture visée

Quatre moteurs, étudiés dans cet ordre :

| Moteur | Rôle | Statut |
| --- | --- | --- |
| 1 — Comprendre | Variants et mécanismes biologiques candidats | à l'étude |
| 2 — Sélectionner | Cibles et pistes thérapeutiques, classées par niveau de preuve | à l'étude |
| 3 — Simuler | Réponses transcriptionnelles prédites | à l'étude |
| 4 — Optimiser | Facteurs pharmacogénomiques et interactions | à l'étude |

## Méthode

- Plan écrit et commité **avant** tout calcul sur le jeu de test. Un seul passage.
- Découpage par patient, une seule mesure principale par expérience.
- Comparaison systématique à des modèles simples.
- Les résultats négatifs sont écrits et conservés.

## Démonstration locale

La démonstration locale du contrat de sortie utilise une règle fictive intégrée au
code. Depuis la racine du dépôt, avec Python 3.12 :

```powershell
python src/development_demo.py --synthetic-vcf appelé
python src/development_demo.py --synthetic-vcf manquant
python -m unittest discover -s tests -v
```

Les deux premières commandes génèrent chacune un VCF synthétique en mémoire. Un génotype appelé
produit une piste fictive documentée. Un génotype manquant déclenche l'abstention.
Les cas utilisent un contig fictif.

Pour préparer l'essai PharmCAT, placer le panneau de positions 3.4.0 référencé
dans [le registre des sources](docs/SOURCES.md) sous `data/`, puis lancer
`python src/prepare_pharmcat_demo.py`. Le script vérifie le SHA-256 et génère deux
VCF GRCh38 avec les sept positions CYP3A5 du panneau. Le premier les appelle
toutes à `0/0`. Le second conserve les mêmes positions avec des génotypes
manquants. Les fichiers restent dans `data/`.

Après vérification du JAR 3.4.0, l'essai de développement utilise le module
d'appel d'allèles seul. Les JSON sont enregistrés à côté des deux VCF.

```powershell
java -jar data/pharmcat-3.4.0-all.jar -matcher -vcf data/pharmcat_synthetique_appele.vcf
java -jar data/pharmcat-3.4.0-all.jar -matcher -vcf data/pharmcat_synthetique_manquant.vcf
python -m src.check_pharmcat_demo
```

Le contrôle exige un appel CYP3A5 unique sans position manquante dans le premier
cas, et des positions manquantes sans appel CYP3A5 dans le second. Deux sorties
sans appel constituent donc un échec.

Le 8 décembre 2026, le matcher 3.4.0 sous Temurin 21.0.13.1+2 a renvoyé
`*1/*1` et zéro position manquante pour le cas appelé (6,6 s). Le second
cas a donné zéro appel et sept positions manquantes (8,6 s). Le contrôle
a réussi. Ce résultat porte sur un gène et deux entrées synthétiques.

Sur une autre machine, récupérer le JAR, le panneau et le runtime Java depuis
les sources versionnées dans le registre, vérifier leurs empreintes, puis
régénérer les VCF. Les binaires et les fichiers générés restent dans `data/`,
ignoré par Git.

## Organisation

- [docs/plans/SPRINT-10J.md](docs/plans/SPRINT-10J.md) — décision du 18 décembre 2026
  et échéance de travail au 31 janvier 2027
- [docs/SOURCES.md](docs/SOURCES.md) — registre des sources
- [docs/CONTAMINATION.md](docs/CONTAMINATION.md) — jeux de données exclus du test
- [docs/REVUE-TECHNOLOGIES.md](docs/REVUE-TECHNOLOGIES.md) — technologies candidates,
  licences et obstacles

## Licence

Tous droits réservés — Marc Su. Voir [LICENSE](LICENSE).
