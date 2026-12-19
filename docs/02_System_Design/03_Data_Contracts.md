# Contrats de données, API et interfaces

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. Convention et validation
Contrats candidats SmartClaim Vision, pas API GAMIA. JSON Schema 2020-12 fourni dans `contracts/` ; DTO Pydantic strict à implémenter. JSON utf-8, IDs opaques, dates ISO 8601 avec timezone, null explicite pour inconnus, absence d'un champ requis = erreur de schéma ; `UNKNOWN` est sémantique et non une chaîne substitut pour une valeur numérique. Fractions [0,1], scores externes échelle déclarée, gravité S1/S2/S3/UNKNOWN ; S0 interdit pour instance. `schema_version=0.2.1`. Extensions non reconnues rejetées ; évolution majeure = migration explicite. `availability` différent du score. Validation en deux niveaux : schéma structurel puis invariants inter-champs et références (FK, dates, autorisations, comparabilité). Les exemples sont fictifs et ne contiennent aucune vérité terrain cachée.

## 2. Fichiers de contrat
| Contrat | Fonction |
|---|---|
| [claim_snapshot.schema.json](contracts/claim_snapshot.schema.json) | Dossier + inspections + photos référencées + historique + risque |
| [stage_result.schema.json](contracts/stage_result.schema.json) | Envelope run/stage, status, version, input/output refs, erreurs |
| [assessment_report.schema.json](contracts/assessment_report.schema.json) | Résultat structuré, observations, états, paires, évolutions, alertes et décision |
| [review.schema.json](contracts/review.schema.json) | Correction motivée, base revision, opérations |
| [model_release.schema.json](contracts/model_release.schema.json) | Manifestes, candidat, validation et version |
| [dataset_manifest.schema.json](contracts/dataset_manifest.schema.json) | Données, split groupé, labels séparés et hash |
| [policy.example.json](contracts/policy.example.json) | Configuration illustrative non GAM |
| [expertise_csv.example.csv](examples/expertise_csv.example.csv) | Adaptateur facultatif, schéma non GAM |

Exemples JSON dans `examples/`. Références blobs = SHA256 ou IDs autorisés ; jamais des chemins utilisateur ou URL arbitraires. La présence d'un `expected_vehicle_id` sert au contexte déclaré, pas de preuve de MATCH. Le manifeste d'inférence ne contient ni masques GT ni classe GT ni correspondances GT ni coordonnées de simulation. Le manifeste d'entraînement est inaccessible au worker d'inférence.

## 3. Ports internes (signatures conceptuelles)
| ID | Fonction | Entrées | Sortie | Contrat d'échec |
|---|---|---|---|---|
| M01 | import/resolve history | manifest, authorized user, evidence refs | snapshot, missing sources | validation/rejected file, partial history |
| M02 | assess_quality / enhance | original ref, task, region, policy | quality results + derivative refs + provenance | unreadable → local UNUSABLE |
| M03 | verify_identity / estimate_view | expected attributes, eligible photos, metadata | identity check + view tags/part coverage | UNKNOWN/conflict, block temporal use |
| M04 | detect / segment / locate / severity | usable image ref, approved model, parts taxonomy | observation list, masks/bboxes, class/part/confidence | explicit failure ≠ empty list |
| M05 | consolidate | observations, coverage, view/identity, geometry | states, candidate clusters, conflicts, map | ambiguous, no forced merge |
| M06 | select_reference / register / associate | states current+historical, time, repair evidence, quality, coverage | pairs, reference per region, candidates, comparable measurement | no ref/incompatible/ambiguous → reason |
| M07 | classify_evolution | comparison DTO, policy | Evolution records | INDETERMINATE or error; no CV imports |
| M08 | check_integrity / history / scenario | authorized corpus, photo refs, metadata, states, events, declared scenario | alerts, checked scope, gaps | UNKNOWN when source unavailable |
| M09 | compute_confidence / route | findings, stage errors, alerts, risk, policy | component scores + global + route + reasons | default human, recapture only valid branch |
| M10 | build_report / export | snapshot + results + versions | report + annotated/side-by-side references | persistent error, no false publication |
| M11 | apply_review / validate_label | base report, operations, actor, reason | new report, audit, candidates | conflict 409 or invalid 422; no overwrite |
| M12 | import_expertise | validated structured PV/CSV, provenance | normalized events/observations, quarantine | invalid row isolated; no inference of repair |
| M13 | build_dataset / train / evaluate / release | approved labels, split, model cfg/seed, code | manifest, metrics, candidate, approval | rejected candidate not active |
| M14 | orchestrate / persist | snapshot, stage DAG, pinned versions | checkpoint, run state | retry transient only, lease recovery |
| M15 | optional repair/manipulation | supported evidence + verified catalog/model | nullable recommendation or suspicious indicator | unsupported, never certainty |

Every module output carries `run_id`, `stage_id`, `producer_version`, `input_refs`, `output_refs`, `status` (OK/PARTIAL/SKIPPED/ERROR), reasons and errors (code, retryable, scope). A `SKIPPED` mandatory material stage blocks prevalidation. In-memory typed payloads are persisted as JSON artifacts plus envelope; module-specific field shapes follow domain & report schemas. `EvidenceStore.get(ref,principal)` authorizes each access, `JobRepository.claim/heartbeat/commit` fences worker attempts, `ModelRegistry.resolve_approved(profile)` returns pinned digests. Ports tested with fakes, never use fake predictions as measured inference.

## 4. API surface v1 (HTTP localhost)
| Method/path | Role | Body / response | Semantics |
|---|---|---|---|
| POST /v1/evidence | handler | multipart JPEG/PNG → photo blob ref | 201, hash/content limits; logical photo use linked during snapshot creation |
| POST /v1/claims | handler | claim snapshot → snapshot_id | 201; same digest returns existing snapshot; validate refs and owner |
| POST /v1/claims/{id}/runs | handler | snapshot_id + approved profile → run_id | 202; idempotent key; duplicate returns existing run |
| GET /v1/runs/{id} | handler/expert | status, stages, progress, error | 200; progress count of terminal stages not estimated seconds |
| GET /v1/runs/{id}/report | authorized | report JSON (latest or requested revision) | 200 complete/partial, 409 not ready |
| GET /v1/evidence/{id} | authorized | appropriate original or derivative | 200/404 for unauthorized lookup (avoid existence leak) |
| POST /v1/claims/{id}/recaptures | handler | new image refs + event/time | 201 new snapshot, old unchanged; new run explicit |
| POST /v1/reports/{id}/reviews | expert | review contract → new revision | 201; stale base revision 409; no overwrite |
| GET /v1/reports/{id}/export | authorized | JSON, evidence refs; PDF if implemented | exact report revision; reauthorize cross-case links |
| POST /v1/annotations/{id}/validate | expert approver | validation status + reason | candidate transition audit; no model activation |

Offline CLI for training/promote/rollback (not public API). Errors uniform: `{code,message,request_id,retryable,details}`; 400 malformed, 413 size, 415 type, 422 schema/invariant, 409 revision/state conflict, 503 dependency unavailable. No endpoint for reject/pay/coverage. Rôles démo côté serveur, pas de rôle accepté depuis body. Les clients ne choisissent pas un modèle arbitraire non approuvé. Authentification réelle future obligatoire avant partage réseau.

## 5. Géométrie et mesures
`bbox=[x_min,y_min,x_max,y_max]` fractions de l'image orientée, coins valides, y vers bas ; masque PNG binaire ou polygone (format et frame documentés) ; original EXIF orientation conservée, transform dérivé→original persistée. `frame_id`, `unit` (FRACTION_COMMON_REGION, PIXEL, MM extension), `method`, `validity`, `lower/upper` intervalle déterministe de sensibilité au MVP (pas IC statistique sans estimation). `registration_error_px` dans image cible à résolution documentée, inlier ratio, common area fraction, photometric status. `comparison` valide seulement si repère/zone/échelle compatibles. Une boîte peut localiser, pas justifier seule une mesure de surface précise. 3D = nouvel adaptateur de repère et unité, pas reconstruction obligatoire. Les preuves d'absence ont une sensibilité déclarée par classe et couverture, pas une simple liste de détections vide.

## 6. Contrat CSV / PV et sortie GAM
Colonnes candidates : report_id, claim_id, vehicle_id, part_code, damage_type, severity, extent, extent_unit, repair_operation, labor_hours, labor_rate, part_cost, currency, expert_validated, source_ref. Lignes invalides en quarantaine avec numéro/motif. `recommended_operation` distinct de `performed_operation`. Pas de coût si source non validée ; pas de parser NLP génératif obligatoire. Import texte uniquement si passage source et validation humaine. Export vers GAM = snapshot/run/revision, état d'analyse, observations, changements, alertes, indices et recommandation ; aucun appel réseau réel. Adapter les champs au schéma GAM seulement après Q02/Q06/Q11/Q14.
