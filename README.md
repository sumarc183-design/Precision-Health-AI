# Precision Health AI

Collaboration autour d'une plateforme de médecine de précision. Le projet
explore le rapprochement de données génomiques, biologiques et cliniques pour
documenter des hypothèses et leurs sources.

**Décision du 18 décembre 2026 — pivot.** Les quatre moteurs sont conservés.
La priorité est de reconstruire la simulation du moteur 3 et de mesurer
la valeur ajoutée du classement. Aucun gain indépendant n’est démontré.

Le prototype actuel n’est pas un dispositif médical.

| Pour voir | Lien |
| --- | --- |
| L’état de chaque question | [Point de sprint](docs/plans/POINT-SPRINT.md) |
| Le plan et les critères | [Sprint de 10 jours](docs/plans/SPRINT-10J.md) |
| L’évaluation de CellGemma | [Protocole Q4](docs/plans/PROTOCOLE-Q4.md) |
| La décision du sprint — pivot | [Note du 18 décembre](docs/plans/DECISION-18-DECEMBRE-2026.md) |
| Une démonstration | [Démonstration locale](#démonstration-locale) |

## Périmètre actuel

- Le sprint vérifie les chaînes d'analyse sur des cas synthétiques et documente
  les sources, les résultats et leurs limites.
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

Le détail par composante — technologie retenue, licence consignée, état réel et
protocole d'évaluation — est dans [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

| Moteur | Rôle dans l’architecture cible | Périmètre vérifié pendant le sprint |
| --- | --- | --- |
| 1 — Comprendre | Rapprocher génome complet, données biologiques et cliniques pour formuler des hypothèses sur les mécanismes propres à un profil individuel. | Annotation d’allèles et comparaison de preuves sur des cas préparés d’avance. Sur quinze loci tirés au hasard, [aucune piste n’a été produite](docs/RESULTAT-LOCUS-NON-PREPARE.md). |
| 2 — Sélectionner | Identifier et hiérarchiser des molécules candidates, explorer leur repositionnement et des combinaisons thérapeutiques. | Liaison gène–maladie avec Open Targets et restitution de pistes sourcées sur les mêmes cas préparés. Aucune valeur ajoutée mesurée face à Open Targets seul. |
| 3 — Simuler | Prédire les réponses moléculaires, cellulaires et biologiques d’un profil individuel aux pistes retenues. | [Six contrôles Human-GEM](docs/RESULTAT-INTEGRATION-FLUX.md) puis [deux réactions en aval](docs/RESULTAT-FLUX-AVAL-UREE.md). Aucun gain prédictif démontré. Sur le test externe, CellGemma est sous une référence simple ([résultat](docs/plans/POINT-SPRINT.md#résultat-de-q4-sur-le-test-13-décembre)). |
| 4 — Optimiser | Étudier la personnalisation des traitements et des doses, ainsi que l’efficacité et la toxicité attendues, par la pharmacogénomique et les modèles PK/PD/PBPK. | Essais PharmCAT sur génotypes synthétiques. Les modèles PK/PD/PBPK restent à évaluer. |

## Méthode

- Plan écrit et commité **avant** tout calcul sur le jeu de test. Un seul passage.
- Découpage par patient, une seule mesure principale par expérience.
- Comparaison systématique à des modèles simples.
- Les résultats négatifs sont écrits et conservés.

## Démonstration locale

La démonstration locale du contrat de sortie utilise une règle fictive intégrée au
code. Depuis la racine du dépôt, avec Python 3.12 :

```powershell
python -m pip install -r requirements.txt
python src/development_demo.py --synthetic-vcf appelé
python src/development_demo.py --synthetic-vcf manquant
python -m unittest discover -s tests -v
```

Les tests et cette démonstration ne demandent ni donnée, ni modèle, ni clé.
L’évaluation de CellGemma demande en plus `requirements-q4.txt` et les fichiers
du [registre des sources](docs/SOURCES.md).

Les deux commandes `development_demo.py` génèrent chacune un VCF synthétique en mémoire. Un génotype appelé
produit une piste fictive documentée. Un génotype manquant déclenche l'abstention.
La démonstration `development_demo.py` utilise le contig fictif `FICTIF`.

Pour préparer l'essai PharmCAT, placer le panneau de positions 3.4.0 référencé
dans [le registre des sources](docs/SOURCES.md) sous `data/`, puis lancer
`python src/prepare_pharmcat_demo.py`. Le script vérifie le SHA-256 et génère trois
VCF GRCh38 avec les sept positions CYP3A5 du panneau sur `chr7`. Le premier
appelle toutes les positions à `0/0`. Le second les laisse toutes manquantes.
Le troisième appelle `rs776746` à `0/1` et les six autres positions à `0/0`.
Les fichiers restent dans `data/`.

Après vérification du JAR 3.4.0, l'essai de développement utilise le module
d'appel d'allèles seul. Lancer Java depuis `data/` pour y conserver les
résultats JSON et le journal d'exécution.

```powershell
Push-Location data
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_appele.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_manquant.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_variant.vcf
Pop-Location
python -m src.check_pharmcat_demo
```

Le contrôle exige les diplotypes uniques `*1/*1` et `*1/*3`, sans position
manquante, pour les cas référence et variant. Le cas manquant doit produire
une abstention avec des positions manquantes.

Le 8 décembre 2026, le matcher 3.4.0 sous Temurin 21.0.13.1+2 a renvoyé
`*1/*1` et zéro position manquante pour le cas appelé (6,6 s). Le second
cas a donné zéro appel et sept positions manquantes (8,6 s). Le cas variant
a donné `*1/*3` et zéro position manquante. Ce résultat porte sur un gène
et ces trois entrées synthétiques.

Le 9 décembre 2026, la fiche publique ClinPGx `PA166157267` v7 a confirmé
l'identité du variant de l'essai sur GRCh38 (`chr7:99672916 T>C`).
Avec la [réponse archivée](docs/SOURCES.md) dans `data/clinpgx-PA166157267.json`,
lancer `python -m src.check_pharmcat_demo --clinpgx` pour vérifier son
empreinte, la version de la fiche et les allèles. Le contrôle lie les
référentiels au niveau du locus. PharmCAT et ClinPGx peuvent s'appuyer sur
des définitions communes.

Mesure locale pour Q6, un lancement Java par cas, démarrage inclus. Le pic
indiqué est le maximum observé de la mémoire résidente du processus Java,
avec un relevé toutes les 50 ms.

| Cas | Temps écoulé | Pic observé |
| --- | ---: | ---: |
| Référence | 10,55 s | 839,8 Mio |
| Manquant | 6,62 s | 1 021,7 Mio |
| Variant | 10,16 s | 774,8 Mio |

Ces relevés portent sur le matcher et un VCF synthétique de sept positions.

### Essai de charge du matcher

L'option `--load-rows` ajoute des enregistrements fictifs avant les positions
du panneau sur `chr7`. Les sept positions CYP3A5 et leurs génotypes sont
identiques au cas variant. Les allèles hors panneau sont des valeurs de
charge fabriquées, sans vérification de leur correspondance au génome de
référence.

```powershell
python src/prepare_pharmcat_demo.py --load-rows 100000
python src/prepare_pharmcat_demo.py --load-rows 1000000
```

Le 8 décembre 2026, trois lancements distincts de PharmCAT 3.4.0 ont tous
produit `*1/*3` pour CYP3A5, avec zéro position manquante pour ce gène.

| Lignes supplémentaires | Temps écoulé | Pic observé |
| ---: | ---: | ---: |
| 0 | 5,96 s | 751,3 Mio |
| 100 000 | 12,68 s | 1 569,3 Mio |
| 1 000 000 | 39,52 s | 1 392,9 Mio |

Un seul relevé par taille a été effectué. La lecture d'un fichier volumineux
et la stabilité de l'appel CYP3A5 sont vérifiées dans cet essai. La couverture
complète d'un génome, le prétraitement et le croisement avec les analyses
biologiques restent à évaluer pour Q3.

### Essai sur deux gènes

L'option `--multigene` produit cinq VCF de 42 positions sur `chr7` et
`chr10`, avec les 7 positions CYP3A5 et les 35 positions CYP2C19 du panneau.

```powershell
python src/prepare_pharmcat_demo.py --multigene
Push-Location data
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_multigene_partiel.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_multigene_intermediaire.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_multigene.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_multigene_phase_opposee.vcf
java -jar pharmcat-3.4.0-all.jar -matcher -vcf pharmcat_synthetique_multigene_non_phase.vcf
Pop-Location
python -m src.check_pharmcat_demo --multigene
```

Le 9 décembre 2026, CYP2C19 est resté sans appel avec `rs4244285` seul,
puis avec `rs12769205` ajouté. Avec `G` à `rs3758581` sur la même copie
que ces deux variants, le matcher a renvoyé **`*2/*38`**. Dans les
définitions embarquées par PharmCAT 3.4.0, `rs3758581` est une position
de fond. À cette position, `*2` porte `G` et `*38` porte `A`, la base
de référence du panneau.

Dans le cas partiel, le JSON CYP2C19 a des listes de diplotypes, de
positions manquantes et de correspondances d'haplotypes vides. Les
avertissements VCF sont vides et aucun haplotype non appelable n'est
signalé. Le contrôle vérifie cette absence d'appel malgré la couverture
des positions. En aval, une liste de diplotypes vide doit déclencher
l'abstention. La sortie ne permet pas à elle seule d'attribuer une cause.

Le 15 décembre 2026, `gene_result` distingue cette sortie muette des causes
que PharmCAT nomme lui-même. Le motif « cause non fournie » est réservé aux
gènes sans diplotype, sans position manquante, sans position requise
manquante, sans haplotype non appelable et sans avertissement, les cinq
champs étant exigés : leur absence devient « résultat incomplet », pas une
sortie muette. Quand PharmCAT fournit une cause, elle est restituée telle
quelle, sans en déduire une autre. Dans le cas NAT2 du VCF manquant, les
5 positions requises manquantes sont incluses dans les 47 positions
manquantes, et le motif retenu reste celui des positions manquantes.

À génotypes identiques, changer seulement la phase de `rs3758581` de
`0|1` à `1|0` supprime l'appel CYP2C19, sans position manquante. Sans
phase fournie, PharmCAT propose `*2/*38`. Le champ global `phased` vaut
`false` dans les trois cas. Les champs `matchData.phaseSets` et
`matchData.effectivelyPhased` distinguent les entrées avec phase partielle
du cas non phasé. Le résultat change quand seule la phase de `rs3758581`
est inversée. CYP3A5 reste à `*1/*3` dans les cinq cas.

Sur une autre machine, récupérer le JAR, le panneau et le runtime Java depuis
les sources versionnées dans le registre, vérifier leurs empreintes, puis
régénérer les VCF. Les binaires et les fichiers générés restent dans `data/`,
ignoré par Git.

## Organisation

- [docs/plans/SPRINT-10J.md](docs/plans/SPRINT-10J.md) — décision du 18 décembre 2026
  et échéance de travail au 31 janvier 2027
- [docs/plans/POINT-SPRINT.md](docs/plans/POINT-SPRINT.md) — état des preuves et limites par question
- [docs/SOURCES.md](docs/SOURCES.md) — registre des sources
- [docs/CONTAMINATION.md](docs/CONTAMINATION.md) — jeux de données exclus du test
- [docs/REVUE-TECHNOLOGIES.md](docs/REVUE-TECHNOLOGIES.md) — technologies candidates,
  licences et obstacles
- [docs/plans/PROTOCOLE-Q4.md](docs/plans/PROTOCOLE-Q4.md) — évaluation de CellGemma, code dans `src/q4_*.py`
- [docs/VALIDATION-MOTEURS-1-2.md](docs/VALIDATION-MOTEURS-1-2.md) — entrées, sorties,
  temps, mémoire et limites des moteurs 1 et 2
- [docs/plans/PROTOCOLE-LOCUS-NON-PREPARE.md](docs/plans/PROTOCOLE-LOCUS-NON-PREPARE.md) —
  la chaîne tient-elle sur un locus tiré sans l'avoir choisi
- [docs/RESULTAT-LOCUS-NON-PREPARE.md](docs/RESULTAT-LOCUS-NON-PREPARE.md) —
  premier passage, graine 42 : la chaîne n'a pas démarré, et pourquoi
- [src/annotate_locus.py](src/annotate_locus.py) — annotations publiques des
  loci tirés, inscrites au manifeste avant d'être lues
- [docs/plans/DECISION-18-DECEMBRE-2026.md](docs/plans/DECISION-18-DECEMBRE-2026.md) — pivot du 18 décembre
- [docs/RESULTAT-INTEGRATION-FLUX.md](docs/RESULTAT-INTEGRATION-FLUX.md) —
  six contrôles de flux sur Human-GEM, et ce qu'ils ne permettent pas de conclure
- [docs/RESULTAT-FLUX-AVAL-UREE.md](docs/RESULTAT-FLUX-AVAL-UREE.md) —
  deux réactions en aval du cycle de l'urée, et la limite de la référence simple
- [docs/plans/REVUE-PREUVES-AVAL.md](docs/plans/REVUE-PREUVES-AVAL.md) —
  présélection des preuves externes, sans mesure indépendante comparable à ce stade
- [docs/plans/REFERENCES-AVAL.md](docs/plans/REFERENCES-AVAL.md) —
  deux références simples pour un prochain contrôle, sans autorisation de passage
- [docs/COMPARAISON-AVAL-SYNTHETIQUE.md](docs/COMPARAISON-AVAL-SYNTHETIQUE.md) —
  quatre réseaux fictifs de développement, et pourquoi un plafond n'est pas une prédiction
- [kaggle/q4_generer.ipynb](kaggle/q4_generer.ipynb) — génération des sorties de CellGemma

## Licence

Tous droits réservés — Marc Su. Voir [LICENSE](LICENSE).
