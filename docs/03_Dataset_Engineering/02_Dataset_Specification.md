# 3.2 — Dataset specification (proposed v1)

## Compatibility

Use unchanged Phase 2 `claim_snapshot.schema.json` and `dataset_manifest.schema.json` (schema_version 0.2.1). Existing examples are illustrations, not valid generated image evidence by themselves. Private labels have their own version and must never extend the strict serving schema. Each photo's SHA256 is computed from bytes and resolved through a restricted blob store; identifiers are opaque, not filenames encoding labels. All people, plates, identifiers and amounts fabricated; no real GAM data.

## Three datasets

1. **REGRESSION**: deterministic scenario fixtures for business/integration tests; held separately from learning. Small, explicit expected decisions and evidence conditions, including HDR.
2. **SYNTHETIC_PERCEPTION**: rendered assets with mask labels and grouped TRAIN/VALIDATION/TEST. Evaluate only synthetic-domain performance.
3. **REAL_PERCEPTION**: optional authorized external datasets, independent splits by original lineage, identity and source where available. No assumed longitudinal truth or hidden labels. Keep test metrics separate by domain.

Proposed initial budget: 30–40 regression dossiers, 60 longitudinal synthetic vehicles (3 inspections × 4 views typical, up to ~720 images before exceptions), at least 10 genuinely different base template groups targeted; expand only after pilot. These are design targets, not generated counts. If templates insufficient, report limited generalization and do not advertise independent-template test performance. No obligation to force 3 inspections when history absent or 4 views when missing.

## Storage

```
data/synthetic/<version>/serving/<opaque-id>.json
                             blobs/<sha256>.(png|jpg)
                             labels_private/<opaque-id>.json
                             masks_private/<opaque-id>.png
                             manifest.json
                             splits/...
```
Training/evaluation process reads labels; runtime receives only the serving tree and authorized blobs, never full manifest with private refs. Negative fixtures (corrupt files, intentionally invalid snapshot) separate from normal schema-valid dataset, declared by test harness. Manifest stores sample_id, vehicle_group, template_group, split, serving_ref/digest and label_private_ref/digest; supplementary provenance ledger tracks assets, duplicate lineage, scenario IDs and rendering config privately. Cross-dossier reuse cases share split and stay inside authorized test corpus.

## Entities

- Vehicle latent identity, template, geometry, part topology, appearance; serving vehicle record only known/declared attributes.
- Physical timeline: subscription, prior claims, renewal/post-repair when relevant, current claim; immutable latent damage tracks, part, canonical geometry, severity, existence; separate repair and compensation events.
- Acquisition: view and local projection, capture vs receipt time, visibility, noise/occlusion, metadata reliability, camera/device; exposed only as observable evidence and declared metadata in snapshot.
- Documents: fictional scenario, historical PV, CSV, repair and compensation records; availability/validation explicitly modeled, contradictory records possible. No synthetic truth tokens inside documents unless independently available evidence justifies them.
- Ground truth: physical tracks and states, per-view labels, true identity/provenance, physical evolution, evidence-limited expected assessment, integrity indicators, expected routing and hidden findings. Split these concepts; `UNKNOWN` assessment is not a physical truth label.

## Leakage and split

Before augmenting, connect samples sharing physical vehicle, source image/derivative, template family (near-identical geometry), or injected reused photo. Assign connected components to TRAIN/VALIDATION/TEST approximately 70/15/15 by groups, REGRESSION isolated; audit class coverage and disjoint group/hash sets. If grouping creates too few independent groups, regenerate assets or explicitly downgrade evaluation claim. No scenario IDs or answer-encoding filenames, text, overlays, deterministic color/severity shortcuts; randomization independently sampled from truth. Similarity audit for unintended near duplicates. Freeze test once; select thresholds on validation. Keep legitimate duplicates within a designated evaluation group only. Log seed, code version, dependency versions, source licenses and hashes.
