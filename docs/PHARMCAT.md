# PharmCAT sur génotypes synthétiques

[Retour au projet](../README.md) · [Sources et empreintes](SOURCES.md)

Exécuter les commandes depuis la racine du dépôt, sauf indication contraire.
Le guide couvre l’appel d’allèles, les sorties sans appel et les essais de charge.

## Préparer le panneau

Pour préparer l'essai PharmCAT, placer le panneau de positions 3.4.0 référencé
dans [le registre des sources](SOURCES.md) sous `data/`, puis lancer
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
Avec la [réponse archivée](SOURCES.md) dans `data/clinpgx-PA166157267.json`,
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

## Essai de charge du matcher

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

## Essai sur deux gènes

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
