# Classement métabolique — précontrôle du 17 décembre 2026

**Décision provisoire.** Maintenir le sceau du tirage généraliste. Aucun
nouveau tirage, aucun changement de statut, aucun calcul de performance.
L’amendement de remplacement envisagé n’est pas adopté à ce stade.

## Périmètre du contrôle

Le comptage antérieur communiqué pour le test est une inspection de métadonnées.
Il indique 35 gènes couverts, dont 27 avec rsID. Le seuil de 30 ne peut
donc pas être atteint sur cette strate par les quatre bras actuels. Ces
nombres n’ont pas été recalculés ici. La restriction à une réaction unique
appartient au contrôle mécanistique, elle ne s’applique pas au classement.

Le [précontrôle](../../src/precontrole_metabolique.py) vérifie le SHA-256 du
tirage et ne décode pas ce fichier. À partir des [sources](../SOURCES.md)
vérifiées, il reconstitue les 120 symboles réservés par la graine 42 sur
les 818 gènes triés, sans tirer de variant. Il écarte tous leurs variants.
Aucun score de modèle ni résultat de perte n’est utilisé. La disponibilité
d’une réaction repose sur la présence d’un identifiant Ensembl dans une
règle du réseau lue par le parseur existant.

Commande depuis la racine, avec les deux répertoires de sources locales.

```text
python -B -m src.precontrole_metabolique --uniprot DOSSIER_UNIPROT_MONDO --gem DOSSIER_HUMAN_GEM
```

| Contrôle | Constat |
| --- | ---: |
| Réservoir hors gènes du test | 14 276 variants, 698 gènes |
| Variants avec rsID | 10 908 |
| Gènes ayant au moins une réaction | 185 |
| Recouvrement avec les six cas d’intégration | 0 |
| Recouvrement avec les vingt comparateurs | 7 |
| Après exclusion des cas d’intégration et des comparateurs | 4 199 variants, 178 gènes |
| Gènes ayant au moins un variant avec rsID | 173 |
| Parmi les 178, gènes relevant du criblage topologique historique | 178 |

Les sept comparateurs communs sont C1GALT1C1, COQ2, GLE1, GUCY2C, HPDL,
PRPS1 et SLC39A14. Aucun identifiant de variant, accession UniProt ou rsID
renseigné n’est partagé entre gènes distincts dans le réservoir initial.

Pour 120 gènes tirés uniformément parmi 178, puis un variant uniforme par
gène, le nombre attendu de rsID est **97,45**. Calcul analytique par moyenne
des fractions propres à chaque gène multipliée par 120. Aucun tirage simulé.
Cette espérance ne garantit ni preuve clinique indépendante, ni disponibilité
du signal, ni effectif final. En cas de réservation des 120, il resterait
58 gènes métaboliques hors comparateurs pour le développement.

## Ce qui reste à établir avant un second tirage

Le [protocole mécanistique, §14](PROTOCOLE-MOTEUR-1-VERS-3.md) rapporte
l’exécution de la référence sur 980 gènes. La reconstitution des critères
retrouve 980 gènes et inclut les 178. La liste brute historique n’a pas été
comparée ligne à ligne. Ce criblage concerne la topologie, sans preuve que
la performance de classement ou les flux aient été observés. Il ne faut ni
le confondre avec une fuite avérée ni le passer sous silence.

1. Identifier les calculs consultés pour choisir les règles et les cas,
   notamment les trente gènes du contrôle préliminaire. Exclure les cas
   ayant servi au réglage. Documenter pourquoi une exposition topologique
   serait compatible ou non avec la question posée. Si une absence totale
   d'exposition au criblage est exigée, aucun des 178 ne convient.
2. Établir la provenance des profils mécanistiques par maladie et exclure
   les profils construits à partir de la réponse du cas. Vérifier les
   liens entre UniProt, ClinVar et les références retenues.
3. Avant de développer sur ce réservoir, séparer par gène les futurs cas
   réservés et le développement. Maintenir les 178 hors réglage d’ici là.
   Si le second tirage devient défendable, commiter d’abord son amendement
   précisant population, exclusions, graine, bras, règles et seuils. Sceller
   ensuite séparément le test et le développement. Aucun remplacement.
4. Si les prérequis échouent, conserver l’analyse descriptive et rechercher
   une source externe distincte. Ne pas assouplir les conditions après calcul.

Les résultats du précontrôle ne valent pas décision de pivot ni autorisation
de mesurer sur le test. Le pilote de passage existant reste lié au seul
tirage généraliste.
