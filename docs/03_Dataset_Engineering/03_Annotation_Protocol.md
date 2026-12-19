# 3.2 — Annotation protocol

## Layers (private unless explicitly observable)

| Layer | Label |
|---|---|
| Vehicle | latent vehicle ID; template group; identity relation vs declared vehicle |
| Physical track | stable private track ID, part ID, damage_type, canonical footprint, extent, S1/S2/S3, validity; evolution per physical event |
| View | image size, pose, part visibility, occlusion, instance visible mask, normalized box, part ID, damage type, track reference, image-quality factors |
| Comparison | common visible region, alignment transform/validity, true physical change, measurement uncertainty, expected evidence-limited temporal status |
| Integrity | actual injected anomaly, evidence availability, expected candidate alert and reasons (not fraud verdict) |
| Hidden damage | zone/component, simulated presence PRESENT/ABSENT/UNKNOWN, simulated actual damage yes/no/unknown, simulated severity if known, separately expected indication and verification outcome |

Use baseline damage types SCRATCH/DENT/CRACK/BREAKAGE/OTHER/UNKNOWN; map source classes only where meaning compatible, preserve source label and mapping version; do not treat unannotated classes as negatives. Baseline severity S1/S2/S3/UNKNOWN and criticality LOW/HIGH/UNKNOWN; no medical/safety inference from score. Part IDs use documented baseline vocabulary; source part ambiguities remain unknown. Store polygon/mask in oriented image coordinates; normalized box uses [x_min,y_min,x_max,y_max] (derive from visible nonempty mask, verify report convention before adapter). COCO export uses pixel xywh, YOLO normalized center xywh or polygon; never interchange formats silently. Clip to image bounds. Store canonical physical footprint separately from projected mask; projected area ratio is not physical area across arbitrary views. For occluded/out-of-frame instances, record visibility and do not create a visible positive box; occluded negatives excluded from evaluable region. All geometric transformations apply to image and mask/parts consistently; appearance transforms leave geometry unchanged; occlusion updates visible masks and evaluation support.

### Temporal labels

NEW only if adequate negative historical evidence for region and class; PREEXISTING_STABLE, AGGRAVATED, IMPROVED_OBSERVED when same track and reliable extent/nature evolution; DISAPPEARANCE_OBSERVED only under adequate current visibility/sensitivity; REPAIRED requires verified repair and coherent evidence; otherwise INDETERMINATE. Truth of physical event remains private even where expected assessment must abstain. Ground truth should be authored from event/state simulation and independent fixture expectations, never copied from application predictions or the HDR rule implementation. Distinguish no visible damage from unobserved regions. No causal attribution solely from time order.

### Validation

Check nonempty masks for visible instances, box agreement, part association, image dimensions, track identity across views, time ordering (except explicitly injected cases), reference integrity, taxonomy, all schema fields, hashes and split separation. Review contact sheets and overlays manually for visual plausibility. Record class/size/quality/view/template counts; report unsupported strata. Label corrections preserve versions. For hidden damage the simulated truth is not physical validation; include severe/no-hidden and minor/hidden counterexamples. Expected alert is a separate test oracle for candidate rules, with actual severity null in serving output pending inspection.
