# Precision Health AI

[Décision du sprint](docs/plans/DECISION-18-DECEMBRE-2026.md) · [Démonstration](#démonstration-locale) · [Architecture](docs/ARCHITECTURE.md) · [Sources](docs/SOURCES.md)

Comment vérifier qu’une hypothèse issue de données génomiques apporte quelque chose
de plus qu’une consultation directe des bases de référence ? Precision Health AI
réunit quatre moteurs pour étudier cette question sur des cas synthétiques et des
annotations publiques.

> **Pivot du 18 décembre 2026.** Les quatre moteurs sont conservés.
> La priorité est de reconstruire la simulation et de mesurer le gain de classement.
> Aucun gain indépendant ni bénéfice clinique n’est démontré.

## Résultats au 30 décembre 2026

**[Précision à dix sur DP7](docs/APPRENTISSAGE-TOP10-DP7.md).**
La fréquence seule atteint 40,50 % sur les réponses observées, contre
40,26 % après correction par le profil ARN. Les données manquantes
empêchent de conclure sur le panel complet. Pour la simulation, la
[règle de sélection des axes](docs/PROVENANCE-AXES-MECANISTIQUES.md)
ne donne un axe unique que pour 3 gènes sur 30.

Sur DP7, la régression ARN réduit l’[erreur moyenne](docs/COMPARAISON-MODELES-DP7.md)
de 0,89 % face à la médiane et améliore l’[accord sur l’ordre](docs/ORDRE-REPONSES-DP7.md)
de 0,484 point. Le [contrôle par échange des profils ARN](docs/APPARIEMENT-ARN-DP7.md)
montre que le bon profil améliore l’accord de 0,884 point face aux autres
profils du même groupe. Sur 284 origines, 257 progressent et 27 régressent.
Ces deux comparaisons portent sur le même modèle en développement.

**[Comparaison initiale sur DP7](docs/TOP10-DP7.md).**
La précision à dix atteint 27,29 % avec la régression sur l’amplitude et 27,39 % avec la médiane
sur les réponses observées. Les réponses manquantes laissent le sens
de l’écart incertain sur le panel complet.

**[Validation DP8 non mesurable](docs/RESULTAT-DP8.md).** Deux origines
sur 265 n’avaient aucune cible exploitable. Le passage unique s’est arrêté
avant la comparaison des modèles, conformément au protocole.

## Architecture visée

| Moteur | Ce qui a été vérifié | Limite actuelle |
| --- | --- | --- |
| **1 · Comprendre** | [Annotations HBB et PAH](docs/ACCORD-VEP.md) | [Aucune piste sur 15 loci](docs/RESULTAT-LOCUS-NON-PREPARE.md) lors du premier passage. |
| **2 · Sélectionner** | [Associations gène–maladie](docs/SOURCES-CANDIDATES-OT.md) | Le [gain face à Open Targets](docs/plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md) reste à mesurer. |
| **3 · Simuler** | [Six contrôles Human-GEM](docs/RESULTAT-INTEGRATION-FLUX.md) et [deux réactions en aval](docs/RESULTAT-FLUX-AVAL-UREE.md) | Sur le [test Q4](docs/plans/POINT-SPRINT.md#résultat-de-q4-sur-le-test-13-décembre), l’écart moyen de corrélation de CellGemma face à la référence est de **−0,32**. |
| **4 · Optimiser** | [Appels d’allèles et abstentions PharmCAT](docs/PHARMCAT.md) | Les essais portent sur des génotypes synthétiques. Les modèles PK/PD et PBPK restent à évaluer. |

## Démonstration locale

### Ouvrir le portail dans un navigateur

Depuis la racine du dépôt avec Python 3.12, exécuter `python -B -m src.livraison`.
Ouvrir `index.html` dans le dossier indiqué. Les trois scénarios fictifs
illustrent comment une preuve modifie le rang ou déclenche l’abstention.
Le portail fonctionne hors ligne. Il ne demande aucun fichier personnel.

La version avec les résultats nécessite quatre rapports agrégés locaux
vérifiés. Le [guide de livraison](docs/LIVRAISON.md) décrit les deux éditions,
les vérifications et les limites de diffusion.

### Essayer les deux génotypes fictifs

Avec Python 3.12, depuis la racine du dépôt, exécuter ces deux commandes.
La démonstration tient en mémoire et ne demande ni installation supplémentaire,
ni clé, ni accès réseau.

```powershell
python src/development_demo.py --synthetic-vcf appelé
python src/development_demo.py --synthetic-vcf manquant
```

La première commande renvoie une piste fictive sur le contig `FICTIF`.
La seconde répond **« données insuffisantes »**. Les deux sorties sont attendues.

<details>
<summary>Installer les dépendances et lancer les tests sous Windows</summary>

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-flux.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
```

La suite inclut les contrôles de flux avec SciPy. L’évaluation de CellGemma
dispose de son propre [environnement](requirements-q4.txt) et de son
[protocole](docs/plans/PROTOCOLE-Q4.md). Elle ne fait pas partie de cette démo.

Lancez la suite depuis un clone Git. Trois contrôles lisent l’inventaire ou
l’historique du dépôt et sont ignorés, et non échoués, dans une archive
téléchargée. Les fins de ligne du dépôt sont en LF et les empreintes portent sur
ces octets : voir [fins de ligne et empreintes](docs/FINS-DE-LIGNE.md).

</details>

## Données et méthode

- Utiliser uniquement des données synthétiques ou publiques autorisées. Aucune donnée
  de patient réel dans le dépôt, un notebook ou une API.
- Consigner version, licence, date et empreinte dans le [registre](docs/SOURCES.md)
  avant usage. Vérifier les [risques de contamination](docs/CONTAMINATION.md).
- Fixer le plan dans Git avant le passage unique sur le test. Séparer les cas par
  patient, retenir une mesure principale et comparer à des références simples.
- Conserver les résultats négatifs. Les calculs et règles d’abstention reposent
  sur du code testé. Le prototype ne produit ni diagnostic, ni prescription, ni dose.

## Contrôles automatiques

Chaque poussée relance la [suite complète](.github/workflows/controles.yml) sur un
clone vide, en Python 3.12, et échoue sur un lien interne cassé. Le clone n'a
aucune donnée : `data/` et `prive/` restent hors de Git, les contrôles qui en
dépendent se taisent plutôt que d'échouer, et l'intégration continue ne peut donc
pas ouvrir une évaluation réservée. Une étape refuse explicitement la présence de
ces dossiers dans le dépôt.

## Organisation

| Pour approfondir | Documents |
| --- | --- |
| Décisions | [Plan du sprint](docs/plans/SPRINT-10J.md) · [Résultats et biais](docs/plans/POINT-SPRINT.md) · [Revue des technologies](docs/REVUE-TECHNOLOGIES.md) |
| Moteurs 1 et 2 | [Validation](docs/VALIDATION-MOTEURS-1-2.md) · [Locus non préparé](docs/plans/PROTOCOLE-LOCUS-NON-PREPARE.md) · [Annotation](src/annotate_locus.py) · [État du classement](docs/ETAT-CLASSEMENT.md) |
| Simulation | [Preuves externes](docs/plans/REVUE-PREUVES-AVAL.md) · [Références simples](docs/plans/REFERENCES-AVAL.md) · [Comparaison synthétique](docs/COMPARAISON-AVAL-SYNTHETIQUE.md) · [Notebook Q4](kaggle/q4_generer.ipynb) |
| Reproduction | [Contrôles par retrait](docs/RETRAITS-FUSION.md) · [Jointure VCF](docs/JOINTURE-VCF-CONSEQUENCES.md) · [Guide PharmCAT](docs/PHARMCAT.md) |

## Licence

Tous droits réservés — Marc Su. Voir [LICENSE](LICENSE).
