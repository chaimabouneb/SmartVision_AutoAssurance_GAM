# 3.4–3.8 — Generation strategy and execution plan

## Pipeline

Seed/config → assign independent template groups → build vehicle and physical timeline → apply damage/repair events → generate per-view evidence and visibility → apply acquisition variations → generate observable documents/metadata → inject controlled anomaly cases → write serving snapshots + private truth → validate schemas, images, lineage and split → freeze dataset. HDR latent labels generated separately from exterior severity; no risk rule input can access them.

## Renderer choice

V1 procedural 2D/2.5D canonical surfaces with original assets, consistent track geometry and four cardinal views, optional oblique/closeups only if actual geometry supports them. Use OpenCV/Pillow/NumPy, mask-derived annotations, deterministic seed. Distinct scratches (thin irregular lines), dents (shading deformation approximation), cracks (branching), breakage (localized loss); document nonphysical rendering. Apply brightness, contrast, blur, noise, reflections, rain, crop/occlusion, perspective and distance; use realistic limits and maintain ground truth transform. No claim of 3D force/photoreal simulation. Preserve undamaged controls and harmless artefact negatives. Geometric transforms must not fabricate unseen views or silently change left/right semantic labels. Real perception track can use approved public data; if time/rights allow, optional BlenderProc renders with licensed 3D assets as a later backend.

## Implementation sequence (12h total planned, not elapsed)

| Time | Task / output |
|---|---|
| 1h | Research and source decision (desk research recorded) |
| 1h | Data specification + annotation protocol |
| 1h | Scenario matrix + independent expectations |
| 2h | Generator: physical timeline and renderer pilot |
| 2h | Augmentations, visibility/masks and stress cases |
| 2h | Documents, anomaly and HDR fixtures |
| 1h | Schema/semantic validator, provenance and splits |
| 2h | Generate, inspect, fix and record validation report |

First runnable milestone: one vehicle with three inspections, four views each, one worsening track, one stable track, one new track, one unobserved region, plus separate private truth, hashes and contract-compatible snapshots. Then add alternate cases and expand. No training until data gate passed. Regression cases need not all be photos: pure structured inputs for rule tests; infrastructure cases (authorization, concurrency, rollback, job crash, reporting, timing) are later implementation tests, not generated visual samples.

## Exit gate (not yet executed)

All intended fixture expectations specified; generated normal snapshots validate against existing Phase 2 JSON schemas; all blob digests and labels resolve, no unauthorized assets, deterministic reproducibility checked; corrupt/inconsistent fixtures isolated and intentionally identified by test harness; no split leaks; positive/negative/unknown and rare classes present or limitation documented; manual visual inspection; baseline AC links and HDR expectations audited. Write `06_Validation_Report.md` with actual counts, failed checks, domain limitations, source approval status and reproducibility commands only after running. Do not mark Phase 3 complete before this gate.
