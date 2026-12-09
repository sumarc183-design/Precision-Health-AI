# Point d'avancement du sprint

État au 9 décembre 2026. La décision go / pivot / stop est prévue le 18 décembre.

| Question | État observé | Limite pour la décision |
| --- | --- | --- |
| Q1 — Compatibilité | **Seuil atteint sur un cas synthétique.** Un VCF fictif a alimenté Ensembl VEP + AlphaMissense, puis l'identifiant HBB a alimenté Open Targets sans ressaisie. La jointure a aussi été rejouée sur PAH. | Deux gènes et un parcours synthétique vérifiés. La compatibilité des autres outils reste à établir. |
| Q2 — Données minimales | **Documentées pour les contrôles exécutés.** Retrait champ par champ sur HbS pour le moteur 1 et sur les réponses HBB/PAH pour le moteur 2. Les données indispensables manquantes déclenchent l'abstention. | Les contrôles portent sur deux exemples et ce format de sortie. Ils restent à étendre à une chaîne générale. |
| Q3 — Intégration de données | **Partielle.** Le diplotype CYP3A5 `*1/*3` est resté stable avec un million de lignes hors panneau et avec l'ajout d'un second gène au VCF. CYP2C19 donne `*2/*38` avec l'haplotype complet et aucun appel avec le variant isolé. Sur HbS, une observation biologique fictive a pu être jointe au même échantillon synthétique. | Les lignes de charge exercent la lecture du fichier. Les appels concernent deux gènes, et le rapprochement biologique un champ fictif. Le génome complet et l'interprétation conjointe restent ouverts. |
| Q4 — Prédiction expérimentale | **Non mesurable au 9 décembre.** La révision CellGemma est fixée. Le criblage GEO élargi a examiné 38 titres, et l'examen des sous-séries PC9 n'a pas établi de contraste traitement–témoin apparié et répété. | Aucun jeu de test admis ni calcul effectué. L'indépendance du jeu, les répétitions et le protocole doivent être établis avant le passage unique. |
| Q5 — Comparaisons et limites | Le [tableau des benchmarks publiés](../REVUE-TECHNOLOGIES.md#q5--benchmarks-publiés-et-portée) indique ce qui a été mesuré par les sources. Localement, AlphaMissense est discordant avec ClinVar sur HbS et concordant en catégorie sur PAH. La référence « gène seul » produit la même requête Open Targets que le parcours enrichi. La fiche ClinPGx confirme l'identité GRCh38 du locus de l'essai PharmCAT. | Ces exemples vérifient les contrôles de sources. Ils ne mesurent ni un taux d'erreur ni un gain de classement attribuable au score. |
| Q6 — Ressources | Le matcher traite un million de lignes supplémentaires en 39,52 s sur le poste, avec un pic résident observé de 1 392,9 Mio. | Un seul lancement par taille pour cet essai. Les besoins de simulation et le coût distant restent indéterminés. |
| Q7 — Prototype | **Deux cas de développement vérifiés et mesurés.** Le VCF synthétique HbS complet produit une piste de recherche avec la classification et le statut de revue ClinVar, la discordance AlphaMissense et le contexte Open Targets versionné. Le même point d'entrée renvoie « données insuffisantes » si le génotype manque. | Le parcours se limite à HbS et à des réponses archivées. Le verdict de fin de sprint reste à établir. |

## Vérification du cas synthétique Q7

Depuis la racine du dépôt, après avoir constitué les réponses archivées
décrites dans la [revue](../REVUE-TECHNOLOGIES.md).

```powershell
python -m src.check_annotation_demo --vep-query
python -m src.check_annotation_demo --hypothesis complet
python -m src.check_annotation_demo --hypothesis incomplet
```

Le niveau de preuve est le statut de revue déclaré dans ClinVar
(`VCV000015333.185`), avec plusieurs soumissions sans conflit. Le score
Open Targets décrit l'association gène–maladie et reste distinct de la
preuve sur l'allèle.

Pour vérifier le rapprochement avec une observation biologique fictive,
lancer `python -m src.check_annotation_demo --hypothesis complet --include-synthetic-lab`.
Le générateur `--vep-query` crée aussi le fichier JSON de l'observation. Le
parcours vérifie l'identifiant de l'échantillon et l'unité, puis restitue
l'observation dans un champ distinct. Le niveau de preuve reste identique
à celui du parcours génomique seul.

Trois exécutions locales par cas, démarrage Python inclus. Les valeurs sont
les plages observées. La mémoire résidente a été échantillonnée toutes les
5 ms environ. Les requêtes réseau ne font pas partie de cette mesure.

| Cas | Temps écoulé | Pic mémoire observé |
| --- | ---: | ---: |
| Complet | 131,4 à 160,0 ms | 17,9 à 18,7 Mio |
| Incomplet | 118,8 à 119,8 ms | 18,3 à 18,5 Mio |

Les réponses publiques des parcours HBB et PAH ont été récupérées de nouveau le
9 décembre dans un dossier de données initialement vide. Les deux sorties de
preuve et les deux sorties Q7 ont été reproduites après comparaison du contenu
JSON. VEP a changé la sérialisation des réponses, avec un contenu normalisé
identique. Les règles de vérification des empreintes sont documentées dans le
[registre](../SOURCES.md#contrôle-de-récupération-du-9-décembre-2026).

## Comparaisons à conserver dans la note de décision

| Référence | Ce qu'elle vérifie | Portée du résultat |
| --- | --- | --- |
| ClinVar sur l'allèle normalisé | Concordance ou discordance d'une prédiction AlphaMissense avec la classification germinale archivée. | Deux variants publics choisis pour vérifier le contrôle des sources. |
| Requête Open Targets à partir du gène seul | Contribution du score au résultat de la jointure actuelle. | Les requêtes sont identiques. La valeur ajoutée du score pour classer des pistes reste ouverte. |
| Réponse moyenne pour CellGemma | Écart de performance expérimentale à une référence simple, selon le protocole de Q4. | Mesure en attente d'un jeu admissible et d'un protocole figé. |

## Preuves et résultats détaillés

- [Plan et critères de décision](SPRINT-10J.md)
- [Revue des technologies, cas HBB et PAH](../REVUE-TECHNOLOGIES.md)
- [Audit d'admissibilité de CellGemma](../CONTAMINATION.md)
- [Registre des versions et empreintes](../SOURCES.md)
- [Essais PharmCAT et mesures locales](../../README.md#essai-de-charge-du-matcher)
