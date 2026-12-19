# Phase 3.4 — Pilot reference dossier & validation report

## Scope and result

One generated longitudinal REGRESSION dossier; no training, no deployment, no GAM data. Baseline v0.2 and Phase 2 design remain frozen. The first pilot is a controlled test harness for evidence ingestion and future temporal rules. No acceptance test for the actual CV or business engine has yet been executed.

### Timeline (physical truth, not input)

| Physical part / damage | T0 subscription | T1 prior claim | T2 current claim | Expected assessment T1→T2 |
|---|---:|---:|---:|---|
| Rear bumper scratch | 1.502% | 1.502% | 1.502% | PREEXISTING_STABLE |
| Front-left door dent | Absent | 5.953% (S1) | 40.359% (S2) | AGGRAVATED |
| Front bumper dent | Absent | Absent | 21.675% (S3) | NEW |
| Front-right door scratch | 1.597% | 1.597% | 1.597%, occluded | INDETERMINATE |

Percentages are canonical panel-mask fractions, not physical measurements. The worsening dent increases by 34.406 percentage points, well beyond the illustrative 5-point tolerance, but a real algorithm must estimate and justify its own interval and matching. Status expectations are independently authored in the pilot config, conditional on adequate perception and comparison. The new damage is not automatically attributed to the declared event. The previously compensated left-door dent has no repair record: payment does not reset its history. Candidate compensation link is distinct from a fraud finding. External risk is MISSING. Expected dossier routing HUMAN_REVIEW (aggravation and required external risk missing under the illustrative policy). No claim is accepted, rejected or priced by the generator.

### Hidden damage test intent (HDR, future)

Front bumper dent marked S3 in latent simulator state; simulated radiator damage PRESENT/true/S2 and simulated front rail damage PRESENT/false/null. Both share the same exterior evidence, illustrating that a potential inspection indication is not confirmation. Candidate alert expectation POSSIBLE_OR_HIGH if adequate independent evidence and applicable validated rules; inspection and human review requested. Actual hidden severity is inaccessible to runtime; simulated component labels are not mechanical ground truth validated by experts. No safety clearance or automatic indemnity. This is a partial HD-03/HD-10 fixture, not the entire HDR suite.

## Measured output

| Metric | Count |
|---|---:|
| Dossiers | 1 |
| Inspections | 3 |
| PNG photos / distinct SHA256 blobs | 12 / 12 |
| Canonical template families | 1 |
| Physical damage tracks | 4 |
| Per-view instance records | 9 |
| Visible instances | 8 |
| Fully occluded instances | 1 |
| Part-view records / not observed | 24 / 1 |
| Simulated hidden-component fixtures | 2 |

Manual review: annotated contact sheet inspected; intended left dent growth and front dent onset visible schematically; right door covered at T2. Small scratches are deliberately subtle. Shape/background are illustrative and not realistic; no claim of suitability for real-world training. Only one family, so train/test generalization cannot be evaluated. The provenance ledger inventories every generated file excluding itself.

## Executed checks

- Both frozen JSON schemas: valid snapshots and manifest; format checking active.
- All photo IDs and references, sizes, PNG integrity, capture/receipt chronology, SHA256, part/damage mask containment, occlusion geometry, boxes and areas verified.
- Nine unittest tests passed: expected counts/status fixtures, deterministic same-environment byte equality, refusal to overwrite, runtime allowlist, private-field and invalid-time rejection, corrupted blob detection, changed bounding-box detection even with recomputed label digest, hidden truth not present in observable documents/snapshot.
- Split consistency check passes for one REGRESSION group only (not evidence of multi-group leakage prevention). No split to train/validation/test yet.
- Exact copies of Phase 2 schemas verified by SHA256.

## Scenario coverage and residual risk

Pilot covers test intent for SC-02/03/04/09/11/35 and HD-03/10 in part; SC-26 only simple brightness/noise/blur, not recovery or broader adverse weather. All other 48-matrix families remain to implement and test (including overlap, repair reset, identity mismatch, duplicate photo, fraudulent chronology, scenario inconsistency, malformed/corrupt input, multi-view fusion, rare classes and HDR variants). Validator corruption unit test is not the application's corrupt-input handling test. No CV accuracy metrics computed. Domain gap substantial. No authorization or true deployment security test. Do not use this dataset for training or claim Phase 3 exit gate passed.

## Technical references and design decisions

- OpenCV, [Geometric Image Transformations](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html): shared affine transform, linear image interpolation and nearest-neighbor masks.
- Pillow, [ImageDraw](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html): procedural polygons and lines, original synthetic assets.
- Albumentations, [Semantic Segmentation](https://albumentations.ai/docs/3-basic-usage/semantic-segmentation/): preserve mask labels during geometric augmentation; used as design guidance, not installed for pilot.
- COCO API, [Mask utilities](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/mask.py): future RLE and bbox/area conversion; current private format is not claimed to be COCO.
- NumPy, [Random compatibility policy](https://numpy.org/doc/stable/reference/random/compatibility.html): same-environment deterministic check and dependency recording.
- python-jsonschema, [Validation](https://python-jsonschema.readthedocs.io/en/stable/validate/): Draft 2020-12 and explicit FormatChecker.
- scikit-learn, [GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html): future grouped splits; vehicle/template/source-lineage connected groups must be isolated before augmentation.
- Tobin et al. (2017), [Domain Randomization](https://arxiv.org/abs/1703.06907): future appearance randomization; not proof of transfer for damage detection.
- DLR, [BlenderProc](https://www.dlr.de/en/rm/research/publications-and-downloads/software/blenderproc): future controlled 3D views and segmentation.
- Wang et al., [CarDD](https://cardd-ustc.github.io/): external real damage perception resource, licensing/access pending, no images incorporated.
- I-CAR, [Indirect Damage](https://rts.i-car.com/crn-1406.html): indirect damage motivates inspection indications; specific rules require OEM/automotive expert validation.

Research is targeted literature/documentation review; not exhaustive scraping, no external dataset downloads. Reproduce with the commands in `synthetic_data/README.md`.
