# Domain Model — invariants et sémantique

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. Bounded contexts (logiques, pas des microservices)
Evidence & Claims (dossier, véhicule, inspection, preuves) ; Visual Assessment (qualité, identité, pièces, observations, état) ; Longitudinal Expertise (référence, correspondance, évolution) ; Risk & Routing (alertes, risque externe, décision) ; Review & Learning (rapport, corrections, labels, versions). [Diagramme](diagrams/Domain_Model.drawio). Les frontières sont candidates, à valider avec GAM IT.

## 2. Modèle d'entités
| Entité | Identité et relations | Champs indispensables / invariant |
|---|---|---|
| Vehicle | vehicle_id, 1→N Claim/Inspection | identifiants attendus (VIN/plaque fictifs), make/model/color facultatifs ; une observation n'est pas une preuve d'identité |
| Claim | claim_id, vehicle_id attendu | event interval, declaration timestamp, scenario, policy_ref nullable ; une demande de réanalyse ≠ nouveau sinistre |
| Inspection | inspection_id, vehicle_id attendu, claim_id nullable | event_type SUBSCRIPTION/RENEWAL/PRIOR_CLAIM/POST_REPAIR/CURRENT_CLAIM, capture interval ou UNKNOWN ; lots immuables dans snapshot ; recapture liée au dossier courant, pas réécriture historique |
| Photo | photo_id, inspection_id, blob SHA256 | original immuable, received_at, capture source/time trust, media type, dimensions ; même blob peut être référencé plusieurs fois |
| EvidenceDerivative | artifact_id → photo_id | parent/hash, paramètres, repère/transformation, purpose ANALYSIS/REDACTED/ANNOTATED, version ; jamais original remplacé |
| HistoricalReport | report_id → claim/inspection si connu | source, extrait, date, validation, observations importées ; recommandation ≠ réalisation |
| RepairEvent | repair_id → vehicle, part | période, verified, preuve, opération REPAIR/REPLACE/UNKNOWN ; reset de référence conditionnel |
| CompensationEvent | compensation_id → claim | date, état, part/damage link optional, link status ; montant nullable et non utilisé pour décision ; paiement ≠ réparation |
| EvidenceSnapshot | snapshot_id → claim | liste exacte des lots/images/événements/risque/référentiels d'entrée ; immutable, digest ; nouvelle preuve → nouveau snapshot |
| QualityResult | photo_id, region, task, run_id | utilisabilité USABLE/LIMITED/UNUSABLE/UNKNOWN, score nullable, motifs et défauts, dérivé choisi |
| IdentityAssessment | inspection_id + photo checks | MATCH/MISMATCH/UNKNOWN, preuves et conflits ; identité de lot ne valide pas aveuglément chaque photo |
| RegionCoverage | inspection_id, region/part_id, run_id | OBSERVED/PARTIAL/NOT_OBSERVED/OUT_OF_SCOPE/UNKNOWN ; sensibilité par classe ; NO_VISIBLE_DAMAGE séparé |
| DamageObservation | observation_id, run_id, photo_id | type, bbox/masque, part_id/UNKNOWN, confidence, severity, repère, evidence_refs ; candidat faible conservé |
| DamageState | state_id, run_id, inspection_id | observations N→1 (ou ambiguës), part_id, geometry, extent interval, severity, track_id estimé nullable ; plusieurs dommages sur pièce |
| ViewComparison | pair_id, current/ref photo+region | alignement, common visible area, photometric validity, transform, error, reason ; aucune comparaison globale automatique |
| Evolution | evolution_id, run_id, previous/current states 0..N | status, reference, candidates, interval Δ, tolerance, confidence/reasons ; au moins un état ; aucun ID GT |
| Alert | alert_id, run_id | code, severity INFO/REVIEW/BLOCKING, scope, evidence, rule_version ; suspicion ≠ verdict |
| ExternalRisk | source, claim_id, version, scale, issued_at | availability AVAILABLE/MISSING/INVALID/STALE, score nullable ; pas de défaut faible |
| AssessmentRun | run_id, snapshot_id, digest | versions pinned, status, checkpoints, attempts ; invariant d'idempotence |
| AssessmentReport | report_id, run_id, revision | immutable, summary, findings, reasons, routing, artifacts, parent report nullable ; rapport dérivé de run et corrections |
| ReviewRevision | review_id → report | base revision, actor, reason, operations, timestamp ; révision concurrente rejetée |
| AnnotationCandidate | label_id → review/observation | CANDIDATE/VALIDATED/REJECTED, validator + label version, evidence; validation séparée |
| DatasetManifest | dataset_id/version | split, sources/licences, labels, hashes, seed, group keys, test gelé |
| ModelRelease | model_id, manifest/config/code/hash | CANDIDATE/APPROVED/REJECTED/RETIRED ; approbation, métriques, version précédente ; pointeur actif séparé |

Identités UUID/opaque générées côté système, jamais un nom de fichier ni un GT track_id. Un `track_id` est un rapprochement estimé (révisable) et non la vérité physique. Un nouveau run peut produire de nouveaux state_id ; seuls snapshots/rapports et provenance assurent le lien. Une observation peut rester non consolidée (ambiguïté) ; ne pas en faire automatiquement un nouvel état unique. Association many-to-many candidate, confirmée 1:1 pour cas simples, revue pour split/merge.

## 3. Invariants de décision
1. **Identité et chronologie :** seule une preuve admissible du même véhicule antérieure à l'événement (fin intervalle < début événement, horodatage fiable) peut prouver l'état précédent. Horodatages incertains/chevauchants → UNKNOWN. Ne pas utiliser `received_at` comme date de capture. Une photo actuelle doit être cohérente avec l'événement déclaré, contradiction → alerte et exclusion pour comparaison.
2. **Référence par région :** dernière observation antérieure fiable de la même région ; considérer toute réparation/remplacement documenté depuis cette observation. Si rupture de continuité et pas d'état post-réparation fiable, ne pas réutiliser l'ancien état pour conclure. Une réparation documentée ET état cohérent permet REPAIRED, pas le paiement seul. Conserver les références plus anciennes pour l'historique/alertes. Évolution observée ≠ imputabilité.
3. **Absence :** absence d'un candidat faible ≠ absence de dommage. `NO_VISIBLE_DAMAGE` seulement région observable, classes supportées et qualité/sensibilité adéquates, jamais dommage fictif ni garantie de véhicule sain. Dégradation hors périmètre/intérieur/cachée = non évaluée.
4. **Comparabilité :** repère identique ou transformation validée, unité identique, zone commune suffisamment grande, mesure avec incertitude. Surface normalisée = aire du masque dans la zone commune / aire de cette zone de pièce, pas aire image. Δ en fraction (0.05 = 5 points de pourcentage). Ne pas sommer entre pièces/vues non comparables.
5. **Statuts :** voir table moteur ci-dessous. Une évolution a un motif et preuves (ou motif + indication explicite de preuve absente). Aucun statut `FRAUD`. Une aggravation significative est toujours revue dans politique initiale.
6. **Autorité :** expert peut corriger un constat en version suivante ; ne peut lever un verrou sans preuve et revalidation ; décision financière absente. Audit original + correction + raisons. Réparation proposée et heures nullable. Un score de confiance n'est pas une probabilité calibrée ni un risque de fraude.

## 4. Table pure de classification (ordre strict)
| Condition | Status / effet |
|---|---|
| Identité/temps non valides, paire non comparable, état ou lien ambigu, contradiction non résolue | INDETERMINATE ; code motif et candidats |
| Ancien état, réparation/remplacement vérifié et disparition/état cohérent | REPAIRED sur ancien état ; nouvel état comparé à baseline post-réparation admissible |
| Pas d'ancien état correspondant, preuve positive d'absence historique sur région/classe suffisante | NEW depuis référence ; causalité UNKNOWN |
| Ancien état non retrouvé, région actuelle et sensibilité adéquates, pas de réparation établie | DISAPPEARANCE_OBSERVED |
| Match fiable, Δmin > τ, gravité/nature non contradictoire ; OU aggravation de nature/gravité robuste validable non contradictoire | AGGRAVATED |
| Match fiable, Δmax < −τ et absence de changement défavorable contradictoire | IMPROVED_OBSERVED |
| Match fiable, intervalle entièrement dans [−τ,τ], gravité/nature stables | PREEXISTING_STABLE |
| Frontière chevauchée, mesures conflictuelles, données insuffisantes | INDETERMINATE |
| Région saine aux deux dates, adéquatement observable | NO_VISIBLE_DAMAGE (couverture de région seulement, aucune Evolution) |

Cas de mesure inconnue : utiliser seulement une preuve ordinale de changement robuste quand applicable et versionnée, sinon s'abstenir. Un changement de type seul n'établit ni appariement ni gravité. Les statuts affirmatifs doivent être justifiés par des résultats de perception indépendants des labels de simulation.

## 5. Projection GAM et triage
NEW→Nouveau ; PREEXISTING_STABLE→Préexistant stable ; AGGRAVATED→Aggravé ; INDETERMINATE→Non comparable ; REPAIRED/IMPROVED_OBSERVED/DISAPPEARANCE_OBSERVED → conserver le libellé interne dans les détails, mapping GAM à confirmer ; ne pas les transformer en stable. Recommandation distincte du statut : PREVALIDATION_ELIGIBLE, HUMAN_REVIEW, RECAPTURE. Réparation, indemnisation, date de capture et réception restent des événements distincts. Contrat absent n'empêche pas expertise. Les BR-01–22 sont couverts dans [matrice](08_Traceability.md).
