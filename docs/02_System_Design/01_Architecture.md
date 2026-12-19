# Architecture et décisions de conception

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. Mission et périmètre
Agent d'expertise visuelle longitudinale, pas moteur d'indemnisation. Source normative de travail : [SRS v0.2](../01_Business_Analysis/01_Requirements.md), [UC/BR](../01_Business_Analysis/02_Use_Cases.md), [AC](../01_Business_Analysis/03_Acceptance_Criteria.md), [CR](../01_Business_Analysis/04_Change_Register.md). Les quatre statuts GAM sont une projection de nos sept statuts internes ; aucun verdict de fraude. Contrat GAMIA simulé, pas d'API réelle présumée. Les 63 h sont un budget total, pas 63 h supplémentaires. Q01–Q15 restent ouvertes. Le calendrier du 03–23/12 n'est pas recalculé ; replanifier selon travail réellement effectué.

## 2. Vues C4 et exécution
| Vue | Diagramme | Objet |
|---|---|---|
| C1 | [Context](diagrams/C4_Context.drawio) | Assuré, gestionnaire, expert, fraude, IT/ML, SI et sources |
| C2 | [Container](diagrams/C4_Container.drawio) | Web/API, worker, stockage, entraînement offline |
| C3 | [Component](diagrams/Component.drawio) | Modules du worker et flux de contrats |
| Domaine | [Domain Model](diagrams/Domain_Model.drawio) | Entités, relations, identités |
| Runtime | [Sequence](diagrams/Sequence.drawio) | Soumission, exécution, revue, rejeu |
| Activité | [Workflow](diagrams/Workflow.drawio) | Branches, triage et rapport partiel |
| ML | [Training](diagrams/Training.drawio) | Données, candidat, gate, rollback |
| Données | [Persistence](diagrams/Persistence.drawio) | Snapshots, artefacts, journal et versions |

**Choix de déploiement.** Une machine locale, un dépôt et un paquet Python : processus web FastAPI + HTML/Jinja2 minimal (import, dossier, progression, résultats, revue et export), processus worker CLI mono-consommateur, SQLite WAL local + répertoire d'artefacts, commande offline d'entraînement. Le worker partage les contrats et le code métier, pas une API réseau interne. FastAPI ne lance pas les calculs lourds dans la requête ni dans une tâche volatile. Un job durable est créé transactionnellement ; le worker le réclame, exécute et sauvegarde les checkpoints. Une seule file DB, un seul worker MVP, transactions courtes. Exécution CLI possible pour tests. Pas de broker, pas de Kubernetes, pas de service par algorithme. UI simple choisie à la place d'un Streamlit séparé pour réduire les processus et garder la sécurité/validation au même point. PostgreSQL + object storage + workers GPU indépendants seulement sur mesure de charge.

## 3. Décomposition et dépendances
| Module / owner logique | Responsabilité et port public | Ne doit pas faire |
|---|---|---|
| Intake / Evidence | `import_claim`, `EvidenceStore`, `HistoryGateway` | Interpréter couverture ou déduire date réelle |
| Quality / Identity | `assess_quality`, `enhance`, `verify_identity`, `estimate_view` | Jeter toutes les tâches d'une image ; prouver identité par couleur seule |
| Perception | `DamageDetector`, `PartLocator`, `SeverityEstimator` | Lire GT, décider aggravation ou opération certaine |
| Fusion | `consolidate` | Fusion forcée, addition de pixels |
| Temporal | `select_reference`, `compare_views`, `associate` | Apparier entre véhicules inconnus ou après sinistre |
| Aggravation (domaine pur) | `classify_evolution` | Charger images/modèles, SQL, calculer indemnité |
| Integrity / History | `check_duplicates`, `check_history`, `check_scenario` | Accuser fraude, contourner périmètre autorisé |
| Decision (domaine pur) | `compute_confidence`, `route_claim` | Compenser un verrou avec une moyenne |
| Reporting / Review | `build_report`, `apply_review`, `export_report` | Écraser prédiction, afficher preuve interdite |
| Training / Release | `build_dataset`, `train`, `evaluate`, `approve`, `activate`, `rollback` | Auto-promotion, écrire dans le test gelé |
| Infrastructure | DB repositories, blob store, adapters CV, clock, config, logging | Inverser la dépendance vers le métier |

Dépendances **du code** : présentation → application → domaine ; adaptateurs → ports/domaine ; composition root injecte les adaptateurs. Le domaine utilise uniquement types Python standard et fonctions pures ; application définit ports (Protocol), DTO validés aux frontières ; aucun import FastAPI/OpenCV/SQL dans le domaine. Chaque feature expose une façade ; ne pas importer les implémentations privées d'une autre feature. Orchestrateur seul ordonne les modules ; pas d'appels cycliques. SQLite partagé physiquement au MVP, tables possédées logiquement par les modules. `shared` = IDs, horloge, erreurs, contrats communs seulement.

## 4. Qualité opérationnelle
- P95 cible expérimentale 120 s/18 images, pas SLA : chronométrer par étape et dossier, matériel/versions, chaud/froid, P95 et taux d'échec. 18 est le dossier de benchmark, non la limite d'import. Limites de sécurité proposées : 48 images/dossier, 20 MiB/image, 30 mégapixels, 100 MiB cumulé ; refuser entrée excessive avec motif, traitement par lots et extension sur mesure. Formats JPEG/PNG uniquement au MVP, manifeste JSON, PV texte/CSV autorisés en extension. Pas de chargement d'URL ni ZIP arbitraire.
- Queue locale durable ; job idempotent par snapshot + profil modèles + configuration + version code/pipeline ; blocage de double exécution, lease/heartbeat, reprise des étapes complètes, checkpoint immuable. Timeout par étape, une relance transitoire puis PARTIAL/FAILED, jamais une sortie affirmative issue d'un échec. Les états d'exécution, qualité, identité, évolution et recommandation sont indépendants.
- Sécurité : interface liée à 127.0.0.1, rôles de démo identifiés côté serveur ; simulation explicite, pas d'authentification industrielle. Autorisation sur chaque objet et export, permissions du corpus, protection CSRF pour session navigateur, validation de taille/type/décodage, chemins générés, pas de données sensibles dans logs. Modèles provenant d'une source de confiance avec hash, pas de chargement pickle non fiable. Données synthétiques exclusivement. Déploiement partagé interdit tant que SSO/RBAC, chiffrement, retention, contrôle DPO et tests sécurité non validés.
- Observabilité : `run_id`, `stage`, durée, état, erreurs typées, métriques par classe, taux d'abstention, nombre d'alertes et charge de revue. Pas de VIN/photo brute dans logs. Journal append-only logique, intégrité vérifiée, pas de prétention de non-répudiation cryptographique. Backup DB + blobs + config + modèle ; test de restauration.
- Dégradation : historique absent → analyse courante PARTIAL ; image corrompue → isoler ; identité contradictoire → blocage temporel des preuves concernées et revue ; erreur du détecteur → région non évaluée ; absence de modèle approuvé → pas d'inférence ML, mode déterministe explicite s'il est approuvé séparément ; erreur de rapport → reprendre l'export, pas de résultat déclaré publié.

## 5. Vérification des choix et alternatives
Voir [ADRs](ADRs/README.md), [références](07_References.md), [traceabilité](08_Traceability.md). Les choix de seuils/algorithmes sont des hypothèses à valider sur validation indépendante ; le système ne promet ni reconnaissance universelle des véhicules ni alignement global 3D. Les données privées, l'authentification réelle, la charge et les seuils restent des gates de production, non des exigences prétendument satisfaites.
