# AutoClaim AI — Détection longitudinale d'aggravation automobile

**Version :** 0.3 · **Date :** 19/12/2026 · **État :** Phase 1 (analyse) et Phase 2 (conception) livrées ; Phase 3 (ingénierie des données) en cours ; validation GAM en attente.

## Finalité

Comparer des lots photographiques d'un même véhicule (souscription, sinistres antérieurs, réparations, sinistre actuel) pour identifier les dommages visibles, leur évolution et les incohérences, puis restituer des constats explicables au gestionnaire et à l'expert. **L'aggravation est le cœur métier.** Le module complète le SI/GAMIA ; il ne remplace ni la gestion des sinistres ni le dispositif de fraude existant.

**Cible :** application minimale réellement exécutable sur données synthétiques, avec entraînement reproductible séparé de l'inférence, feedback expert versionné et intégration future conditionnelle. Le webinaire GAM du 03/12/2026 confirme la distinction expertise/instruction et une préférence pour le rappel en détection. Aucune décision financière ni généralisation au réel n'est revendiquée.

## Avancement

| Phase | Contenu | État |
|---|---|---|
| 1 — Analyse métier | Exigences, cas d'usage, critères d'acceptation, registre des changements | Livrée |
| 2 — Conception | Architecture, modèle de domaine, contrats de données, ADR, persistance | Livrée (v0.2.1-design) |
| 3 — Ingénierie des données | Générateur synthétique, intake de jeux externes, pipeline Phase 3D (YOLO) | En cours |
| 4 — Modèles et pipeline | Entraînement, inférence, comparaison, rapport | À venir |

## Structure du dépôt

```text
.
├── docs/
│   ├── 01_Business_Analysis/     # SRS, cas d'usage, critères d'acceptation, CR, AS-IS/TO-BE
│   ├── 02_System_Design/         # Architecture, domaine, contrats, ADR-001..012, C4, exemples
│   └── 03_Dataset_Engineering/   # Recherche, spécification, protocole d'annotation, scénarios, runbook
├── synthetic_data/               # Génération de dossiers synthétiques (pilote et batch) + validation
├── dataset_engineering/          # Acquisition et inspection de jeux externes
│   └── phase3d/                  # Normalisation, taxonomie, liaison des pièces, splits, export YOLO, QC
├── tests/dataset/                # Tests pilote, batch, intake externe, Phase 3D
└── data/                         # Données lourdes (non versionnées, voir « Données »)
```

## Documentation

### Phase 1 — Analyse métier

| Document | Rôle |
|---|---|
| [01_Requirements.md](docs/01_Business_Analysis/01_Requirements.md) | Contexte vérifié, écarts PV/GAMIA, périmètre, règles, exigences, données, hypothèses, références |
| [02_Use_Cases.md](docs/01_Business_Analysis/02_Use_Cases.md) | Acteurs, processus, 16 cas, classification temporelle et décision |
| [03_Acceptance_Criteria.md](docs/01_Business_Analysis/03_Acceptance_Criteria.md) | 65 scénarios d'acceptation, traçabilité, métriques, risques, conditions de sortie |
| [04_Change_Register.md](docs/01_Business_Analysis/04_Change_Register.md) | 40 CR reliées aux FR/NFR, UC et AC ; arbitrage 63 h |
| [AS_IS.drawio](docs/01_Business_Analysis/diagrams/AS_IS.drawio) | Processus actuel reconstitué, à valider |
| [TO_BE.drawio](docs/01_Business_Analysis/diagrams/TO_BE.drawio) | Processus proposé pour le MVP |

### Phase 2 — Conception

Point d'entrée : [docs/02_System_Design/README.md](docs/02_System_Design/README.md).

| Document | Rôle |
|---|---|
| [01_Architecture.md](docs/02_System_Design/01_Architecture.md) | Monolithe modulaire, séparation domaine/application/adaptateurs, pipeline orchestré |
| [02_Domain_Model.md](docs/02_System_Design/02_Domain_Model.md) | Entités, invariants, états |
| [03_Data_Contracts.md](docs/02_System_Design/03_Data_Contracts.md) | Contrats d'entrée/sortie (schémas JSON dans `contracts/`, exemples dans `examples/`) |
| [04_Pipeline_Design.md](docs/02_System_Design/04_Pipeline_Design.md) | Étapes, orchestrateur, états d'exécution |
| [05_Persistence_Design.md](docs/02_System_Design/05_Persistence_Design.md) | Stockage ([schema.sql](docs/02_System_Design/contracts/schema.sql)) |
| [06_Project_Structure.md](docs/02_System_Design/06_Project_Structure.md) | Structure cible du code |
| [08_Traceability.md](docs/02_System_Design/08_Traceability.md) | Modules ↔ FR/NFR ↔ AC |
| [ADRs/](docs/02_System_Design/ADRs/README.md) | 12 décisions d'architecture |
| [diagrams/](docs/02_System_Design/diagrams/README.md) | C4 contexte/conteneurs, composants, domaine, persistance, séquence, entraînement, workflow |

### Phase 3 — Ingénierie des données

| Document | Rôle |
|---|---|
| [01_Dataset_Research.md](docs/03_Dataset_Engineering/01_Dataset_Research.md) | État de l'art des jeux de données |
| [02_Dataset_Specification.md](docs/03_Dataset_Engineering/02_Dataset_Specification.md) | Spécification du jeu cible |
| [03_Annotation_Protocol.md](docs/03_Dataset_Engineering/03_Annotation_Protocol.md) | Protocole d'annotation |
| [04_Scenario_Matrix.md](docs/03_Dataset_Engineering/04_Scenario_Matrix.md) · [08_Case_Coverage.csv](docs/03_Dataset_Engineering/08_Case_Coverage.csv) | Matrice de scénarios et couverture des cas |
| [05_Generation_Strategy.md](docs/03_Dataset_Engineering/05_Generation_Strategy.md) | Stratégie de génération synthétique |
| [06_Pilot_Validation_Report.md](docs/03_Dataset_Engineering/06_Pilot_Validation_Report.md) · [07_Batch_Implementation.md](docs/03_Dataset_Engineering/07_Batch_Implementation.md) | Pilote et batch |
| [10_External_Dataset_Registry.md](docs/03_Dataset_Engineering/10_External_Dataset_Registry.md) | Registre des jeux externes |
| [20_Phase3D_Runbook.md](docs/03_Dataset_Engineering/20_Phase3D_Runbook.md) | Exécution pas à pas du pipeline Phase 3D |

Les fichiers `.drawio` s'ouvrent via [diagrams.net](https://app.diagrams.net/) ou l'extension Draw.io Integration de VS Code. Les diagrammes métier ne sont ni des diagrammes d'architecture technique ni du BPMN certifié.

## Installation

Prérequis : Python 3.10+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r synthetic_data/requirements.txt
pip install -r dataset_engineering/requirements.txt
```

## Utilisation

Les options de chaque module sont documentées dans leur propre README :

- Génération synthétique : [synthetic_data/README.md](synthetic_data/README.md) (`generate.py`, `batch.py`, validation via `validate.py` et `validate_batch.py`)
- Acquisition et inspection de jeux externes : [dataset_engineering/README.md](dataset_engineering/README.md) (`acquire.py`, `inspect.py`, registre dans `registry.json`)
- Pipeline Phase 3D (normalisation → taxonomie → liaison des pièces → splits → export YOLO → QC) : [dataset_engineering/phase3d/README.md](dataset_engineering/phase3d/README.md), orchestré par `run_all.py` ; procédure complète dans le [runbook](docs/03_Dataset_Engineering/20_Phase3D_Runbook.md)

## Tests

```powershell
pytest tests/dataset -v
```

Résultats de référence : `tests/dataset/PILOT_TEST_RESULTS.txt`, `docs/03_Dataset_Engineering/09_Batch_Validation_Results.txt`, `docs/03_Dataset_Engineering/10A_Intake_Test_Results.txt`.

## Données

Le dossier `data/` n'est pas versionné (volume, licences). Pour le reconstituer :

1. Consulter le [registre des jeux externes](docs/03_Dataset_Engineering/10_External_Dataset_Registry.md) et `dataset_engineering/registry.json`.
2. Télécharger les jeux avec `dataset_engineering/acquire.py` (voir [dataset_engineering/README.md](dataset_engineering/README.md)).
3. Les placer dans `data/downloads/` puis lancer le pipeline Phase 3D.

Respecter la licence de chaque jeu avant toute réutilisation.

## Démarrage pour un nouveau contributeur

1. Lire le SRS §1, 3, 4, 5 et 7, puis les règles UC-07/08/10 et les tests critiques.
2. Lire `docs/02_System_Design/README.md`, puis les ADR (monolithe modulaire, pipeline orchestré ; pas de microservice par algorithme).
3. Ne jamais utiliser la vérité terrain cachée comme entrée de matching.
4. Suivre l'ordre prévu : tranche verticale minimale (dossier synthétique → états → comparaison → rapport), puis remplacement progressif des adaptateurs de perception. Entraînement hors ligne, validation des labels, gate de promotion et rollback.
5. Utiliser les 40 CR et leurs AC comme checklist de conception.

## Limites

- Données exclusivement synthétiques et autorisées ; pas de connexion à GAM, pas de validation sur sinistres réels, pas de décision financière.
- Périmètre exact des composants GAMIA, schéma CSV, accès aux données réelles et critères métier internes à confirmer (Q01–Q15).
- Seuils et cibles expérimentaux.
- Le dépôt contient l'analyse, la conception et les outils d'ingénierie des données. Les modèles, l'inférence et les tests d'acceptation sont à venir.
- Passage à la conception possible sous ces hypothèses ; passage en production exclu.

## Historique

| Version | Contenu |
|---|---|
| v0.1 | Baseline initiale |
| v0.2 | Consolidation des 40 CR issues du webinaire et de son analyse |
| v0.2.1-design | Phase 2 — System Design |
| v0.3 | Phase 3 — Ingénierie des données (générateur synthétique, intake externe, pipeline Phase 3D) |

Le classeur Excel initial n'est pas inclus ni modifié ; répartition 63 h proposée dans le registre des changements.