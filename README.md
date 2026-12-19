# AutoClaim AI — Détection longitudinale d'aggravation automobile

**Version :** 0.2 · **Date :** 06/12/2026 · **État :** Phase 1 — baseline de conception du MVP opérationnel ; validation GAM en attente.

## Finalité

**Cible :** application minimale réellement exécutable sur données synthétiques, avec entraînement reproductible séparé de l’inférence, feedback expert versionné et intégration future conditionnelle. Le webinaire GAM du 03/12/2026 confirme la distinction expertise/instruction et une préférence pour le rappel en détection ; aucune décision financière ni généralisation au réel revendiquée.

Comparer des lots photographiques d'un même véhicule (souscription, sinistres antérieurs, réparations, sinistre actuel) pour identifier les dommages visibles, leur évolution et les incohérences, puis restituer des constats explicables au gestionnaire et à l'expert. L'aggravation est le cœur métier. Le module complète le SI/GAMIA ; il ne remplace ni la gestion des sinistres ni le dispositif de fraude existant.

## Documentation

| Document | Rôle |
|---|---|
| [01_Requirements.md](docs/01_Business_Analysis/01_Requirements.md) | Contexte vérifié, écarts PV/GAMIA, périmètre, règles, exigences, données, hypothèses et références |
| [02_Use_Cases.md](docs/01_Business_Analysis/02_Use_Cases.md) | Acteurs, processus, 16 cas, classification temporelle et décision |
| [03_Acceptance_Criteria.md](docs/01_Business_Analysis/03_Acceptance_Criteria.md) | 65 scénarios d'acceptation, traçabilité, métriques, risques, conditions de sortie |
| [04_Change_Register.md](docs/01_Business_Analysis/04_Change_Register.md) | 40 CR reliées aux FR/NFR, UC et AC ; arbitrage 63 h |
| [AS_IS.drawio](docs/01_Business_Analysis/diagrams/AS_IS.drawio) | Processus actuel reconstitué, à valider |
| [TO_BE.drawio](docs/01_Business_Analysis/diagrams/TO_BE.drawio) | Processus proposé pour le MVP |

Ouvrir les fichiers Markdown avec VS Code (Preview) et les `.drawio` via [diagrams.net](https://app.diagrams.net/) ou l'extension Draw.io Integration. Les diagrammes sont des workflows métier, pas des diagrammes d'architecture technique ni du BPMN certifié.

## Démarrage phase 2

1. Lire SRS §1, 3, 4, 5 et 7, puis les règles UC-07/08/10 et les tests critiques.
2. Formaliser le modèle de domaine (inspection, observation, état de dommage, évolution, réparation, indemnisation, PV, preuve, feedback et version de modèle), les invariants et les contrats d'entrée/sortie.
3. Rédiger ADR-001 : monolithe modulaire + séparation domaine/application/adaptateurs + pipeline orchestré ; justifier par le temps et l'absence de charge réelle. Ne pas créer un microservice par algorithme.
4. Concevoir diagrammes contexte/composants, stockage, orchestrateur, états d'exécution, interfaces simulées SI/GAMIA et stratégie de test ; attribuer chaque module à ses FR/NFR et AC.
5. Prévoir une tranche verticale minimale (dossier synthétique → états → comparaison → rapport) avant d'entraîner les modèles ; remplacer progressivement les adaptateurs de perception. Ne jamais utiliser la vérité terrain cachée comme entrée de matching. Concevoir entraînement hors ligne, validation de labels, gate de promotion et rollback. Utiliser les 40 CR et leurs AC comme checklist de conception.

## Limites

Données exclusivement synthétiques et autorisées ; pas de connexion à GAM, de validation sur sinistres réels ni de décision financière. Le périmètre exact des composants GAMIA, schéma CSV, accès aux données réelles et critères métier internes sont à confirmer (Q01–Q15). Les seuils et cibles sont expérimentaux. Ce dépôt contient uniquement la phase d'analyse, aucun logiciel implémenté ni test exécuté. Le passage à la conception est possible sous ces hypothèses ; le passage en production ne l'est pas.

**Historique :** v0.1 = baseline initiale ; v0.2 = consolidation des 40 CR issues du webinaire et de son analyse. Le classeur Excel initial n’est pas inclus ni modifié ; répartition 63 h proposée dans le registre.


## Phase 2 — System Design (v0.2.1-design)

[Start here](docs/02_System_Design/README.md). The Phase 1 documents remain unchanged; implementation, training and acceptance tests are pending.
