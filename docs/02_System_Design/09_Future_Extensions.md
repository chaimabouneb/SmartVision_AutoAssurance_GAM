# Extension — Hidden Damage Risk Assessment (HDR)

**Status:** accepted design extension by project owner; Should-have, rule-based implementation after core perception/evolution; not implemented or validated. Baseline v0.2 and Phase 2 contracts/diagrams remain frozen. This document is additive, not a claim that the old schemas already support every new field.

## Scope and requirements

| ID | Requirement |
|---|---|
| EXT-HD-01 | Infer potential hidden damage zones from visible damage, impact characteristics and evidence quality. |
| EXT-HD-02 | Identify potentially affected component groups via versioned, vehicle-aware expert rules. |
| EXT-HD-03 | Separate risk indication, potential criticality, confidence and supporting evidence. Actual severity remains unknown pending inspection. |
| EXT-HD-04 | Recommend targeted physical inspection or diagnostics using applicable expert/OEM procedures. |
| EXT-HD-05 | Route significant safety-related indications to HUMAN_REVIEW; no automatic safety clearance or compensation. |
| EXT-HD-06 | Record confirmed, dismissed and inconclusive findings with inspection provenance for future supervised learning. |
| EXT-HD-07 | No alert is not evidence of absence; distinguish no specific indication, unknown and not assessed. |

## Integration and logic

Optional stage HDR after S05/S07 (consolidated current damage, temporal context) and scenario/history evidence S08, before S09 decision. S04 observations, S03 identity, S02 usability, part/zone, type, extent and severity S1–S3/UNKNOWN are reused; M08/M09/M10 and M11 consume results. Inputs include declared impact direction (may be unknown/untrusted), vehicle configuration/component presence and a versioned rule catalogue. The current observation may justify inspection even if historical comparison is indeterminate. Do not require AGGRAVATED or infer current-accident causality from an old or undated finding. No use of private truth at serving time.

1. Check evidence attribution and local usability; uncertain identity blocks attribution; missing or conflicting evidence → UNKNOWN with reasons, not low risk. Do not suppress unrelated valid findings.
2. For each affected zone, evaluate candidate rules (three-valued predicates: true/false/unknown); preserve all matching component groups and evidence. Unavailable vehicle topology → generic zone-level inspection suggestion, not component-specific assertion. Known absent component is excluded; unknown presence explicitly recorded.
3. Aggregate by component and zone, preserving contributing observation IDs, dates, rule versions and contradictory evidence; don't add duplicate indications as independent probabilities. A minor exterior defect can hide a serious problem.
4. Output heuristic indication NONE_SPECIFIC / POSSIBLE / HIGH / UNKNOWN / NOT_ASSESSED; separately potential criticality LOW/HIGH/UNKNOWN and evidence confidence (nullable, not a calibrated probability). NONE_SPECIFIC means no rule triggered with adequate available evidence, never clearance. Actual internal severity is null until independently inspected. Existing report's alert severity INFO/REVIEW/BLOCKING is a routing concept, not physical severity.
5. For significant safety-related indications require HUMAN_REVIEW; insufficient evidence can require review/recapture under existing policy. Do not mix with fraud scores, alter exterior temporal status, infer cost, declare drivability or automatically approve/refuse a claim. Expert review records findings; no model self-training from alerts.

## Candidate mappings (not OEM diagnostics or approved rules)

| Exterior evidence | Candidate groups to inspect | Constraints |
|---|---|---|
| Significant front deformation/breakage | bumper reinforcement, cooling system, front rails, front sensors | actual presence/configuration; possible secondary damage even with small apparent extent |
| Lateral deformation/door intrusion indications | door reinforcement, pillar, restraint system | impact location and vehicle design |
| Rear deformation | rear reinforcement, trunk floor, rear rails, sensors | component presence and geometry |
| Wheel-area impact or wheel displacement | steering, suspension, wheel mounting | no inference of actual alignment or safety |
| Multiple zones | union of relevant groups | independent evidence, deduplicate by zone/component |
| Poor visibility or uncertain attribution | unknown; request targeted evidence/inspection | never a negative diagnosis |

## Additive future interface (proposal)

`HiddenDamageRiskEngine.evaluate(damage_states, observations, quality, identities, scenario, historical_context, vehicle_topology, rules) -> HiddenDamageAssessment[]`

Fields: assessment_id, run_id, scope (vehicle/inspection/zone), suspected_component_code nullable, presence (PRESENT/ABSENT/UNKNOWN), indication, potential_criticality, confidence nullable, actual_damage_severity nullable (null for automated assessment), status UNCONFIRMED, evidence_refs, reasons, temporal_attribution UNKNOWN unless independently verified, rule_id/version, inspection_recommendation, human_review_required. Expert finding is a separate record: assessment_id, component, CONFIRMED/DISMISSED/INCONCLUSIVE, verification method, source, reviewer, date, validated actual severity nullable. A candidate output is not a confirmed DamageState.

At implementation time add the typed result/sidecar and alert catalogue, schema migrations/versioning, routing checks, report section, tests and affected diagrams. Existing strict schemas must not receive arbitrary fields. The existing Alert can carry a summarized warning through a compatible adapter after rule/alert vocabulary review; detailed typed assessment is an extension. Disabled module is NOT_ASSESSED; do not advertise safety coverage. Reference: I-CAR, [Indirect Damage](https://rts.i-car.com/crn-1406.html), 2020; OEM procedures required for specific diagnoses.

## Tests and future learning

HD-01 cosmetic scratch no specific indication; HD-02 concealed defect with minor exterior evidence (may be missed, never declare absence); HD-03 frontal major deformation; HD-04 lateral; HD-05 rear; HD-06 wheel impact; HD-07 multiple regions; HD-08 poor visibility/unknown identity; HD-09 severe historical damage with unknown repair; HD-10 severe exterior without hidden defect; HD-11 missing topology/absent component; HD-12 expert confirmation/dismissal/inconclusive and audit. Synthetic truths vary independently from exterior severity; expected alerts separate from actual simulated defect labels. Later validate against real independent post-disassembly/diagnostic records, component-level recall, precision and review burden; account for verification bias. No actual hidden-damage performance claimed from synthetic rules.

Other previously discussed extensions (guided capture overlay, real-time guidance, visible interior perception, total loss, drivability) remain future scope; no change to frozen baseline. Capture guidance reuses quality/coverage/recapture; total loss and drivability require separate validated business/safety data and are not inferred by HDR.
