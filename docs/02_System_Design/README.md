# Phase 2 — System Design | SmartClaim Vision

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

**Point d'entrée.** Cette phase transforme la baseline métier v0.2 en une conception implémentable. Phase 1 conservée sans modification (README racine enrichi). Le ZIP inclut les deux phases. Aucun logiciel métier, modèle entraîné ou test d'acceptation logiciel n'est livré ici.

| Document | Usage |
|---|---|
| [01 Architecture](01_Architecture.md) | C4, stack, responsabilités, qualité, limites |
| [02 Domain Model](02_Domain_Model.md) | Entités, invariants, classification |
| [03 Data Contracts](03_Data_Contracts.md) | Ports, API, schémas et exemples |
| [04 Pipeline Design](04_Pipeline_Design.md) | DAG, algorithmes, anomalies, triage, training, tests |
| [05 Persistence Design](05_Persistence_Design.md) | SQLite/blob, audit, idempotence, sécurité |
| [06 Project Structure](06_Project_Structure.md) | Plan 63 h, Day 3 et tests |
| [07 References](07_References.md) | Sources techniques et justification |
| [08 Traceability](08_Traceability.md) | Tous FR/NFR/BR/UC/AC/CR et tests SD |
| [ADRs](ADRs/README.md) | 12 décisions et alternatives |
| [Diagrams](diagrams/README.md) | 8 diagrammes Draw.io + aperçus SVG |
| [Examples](examples/README.md) | Exemples structurels fictifs |
| [Validation](validation/RESULTS.md) | Contrôles effectués sur la conception |

**Utilisation :** lire 01–04, ouvrir Workflow et Domain_Model dans diagrams.net, puis commencer Day 3 avec les schémas `claim_snapshot` et `dataset_manifest`. Ne pas confondre le manifeste observé et le GT privé. Pour vérifier les artefacts : `python -m pip install jsonschema` puis `python docs/02_System_Design/validation/check_design.py` depuis la racine (Python avec SQLite JSON1).

**Gate** : conception suffisante pour commencer le générateur synthétique, sous réserve de revoir les seuils et cas avec l'expert. Q01–Q15, accès données et API GAM, charge et sécurité industrielle non validés. Les 65 AC restent à implémenter/exécuter. Les schémas sont structurels ; validations croisées et logique métier à implémenter. Le classeur initial n'est pas modifié. Le budget 63 h total demeure un objectif, non un engagement de livraison à la date actuelle.
