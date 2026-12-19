# 3.5–3.8 — Generalized longitudinal regression generator (batch-0.2.0)

## Integration

Additive upgrade to the tested pilot. Keep all Phase 1/2 files, existing synthetic_data/generate.py, renderer.py, validate.py, contracts, and pilot dataset unchanged. The new entry point is `synthetic_data.batch`; `synthetic_data.validate_batch` validates its own private annotation format. Both use the original frozen 0.2.1 claim and manifest contracts. Existing pilot test command remains valid. No new dependency is required beyond the pilot requirements. Run from repository root with the existing activated virtual environment.

```powershell
python -m synthetic_data.batch --out data/synthetic/batch-v1 --runtime-out data/runtime/batch-v1
python -m synthetic_data.validate_batch data/synthetic/batch-v1 --require-full
python -m unittest discover -s tests/dataset -v
```

The first command refuses existing directories. Choose a new version name for subsequent runs; use `--seed 20261213` for a different deterministic batch. Same seed and environment reproduces records. A different seed is NOT an independent asset lineage. Select a smoke subset with `--families SC-04 SC-23 HD-03`; SC-23 automatically adds its source fixture SC-02. `--no-controls` suppresses counterexamples, so do not use `--require-full` on such subsets.

## Implementation boundaries

`scenarios.py` contains explicit physical timelines, expected temporal statuses, acquisition/integrity mutations and hidden findings, with 48 primary families and 12 paired controls. `batch_renderer.py` generates panel masks, per-instance masks, synchronized perspective transforms and acquisition artefacts. `batch.py` builds observable snapshots, historical documents, external-service input mocks, private labels and immutable provenance. `validate_batch.py` independently checks schema, hashes, mask containment, source linkage, chronology with declared exceptions, temporal prerequisites and injected conditions. `batch_export.py` builds isolated inputs or raw negative fixtures. `tests/dataset/test_batch.py` checks reproducibility, failure paths and export isolation. The pilot remains unchanged.

## Data and oracle model

1. Choose seeded opaque IDs, vehicle appearance and shared-renderer geometry variant.
2. Define actual latent timeline and expected evidence-limited classification independently. Render each state; model post-repair inspection where applicable. Compensation does not reset physical state.
3. Render masks and photo observations; project with the same homography (nearest neighbour for masks). Generate new images rather than copying current pixels into history unless deliberately injecting a reuse fixture. Obscured pixels remain physically present in private state but not visible masks.
4. Inject anomaly separately from physical truth: for reused image, annotation source follows the actual source photograph; for a substituted vehicle the original vehicle's latent damages are not assigned to the substitute; contradictory view can deliberately hide a physical instance in its observed evidence.
5. Write observable claim JSON and supporting docs, private labels/masks, manifest, provenance and regression split. Only copy referenced blobs into the runtime export. No real identities, photos or claims.
6. Validate. A scenario expected result is a test oracle, not a product prediction. Full business acceptance tests still await implementation.

### Directory layout

```
batch-v1/
  serving/<opaque-sample-id>.json
  blobs/<sha256>.png
  documents/<opaque-id>.(txt|csv)
  integration_inputs/<opaque-sample-id>.json  # observable mock responses only
  labels_private/<opaque-sample-id>.json
  masks_private/<opaque-photo-id>/*.png
  negative_inputs/<opaque-sample-id>/upload.png
  manifest.json
  splits/regression.json
  provenance_private.json
```

All 60 records are REGRESSION, excluded from training. Five schematic geometry aspect variants share one base asset family; no honest 70/15/15 independent-template split can be produced from this batch. The validator rejects non-regression assignments. The next dataset must contain independent authorized source assets and enforce identity/template/image-lineage connected-component grouping before train/validation/test assignment. Preserve this batch as a fixed regression corpus. A hash check detects accidental corruption, not a malicious actor able to rewrite all hashes; production authorization/audit are distinct requirements.

### Scoped runtime export and fault injection

The optional full runtime export is an evaluation corpus, not an authenticated multi-tenant store. Never expose the complete corpus to one claim-processing context when testing cross-claim authorization. Use the sample UUID in `08_Case_Coverage.csv`:

```powershell
python -m synthetic_data.batch_export data/synthetic/batch-v1 --sample <UUID> --out data/runtime/one-case
```

Only the selected claim, its referenced documents/blobs and its permitted mock index are exported. SC-23 primary has a matching authorized row; control has the same reused source photo but no authorized row. The app must later honor the mock API boundary; this fixture does not implement application authorization. For SC-28 use `--fault` with its sample UUID and a fresh output directory: the selected photo is replaced with a genuinely undecodable PNG payload and its content hash, so the ingestion layer must reject the image while preserving other evidence. The ordinary regression snapshot remains schema-valid and decodable. This is a raw ingestion test, not a normal clean manifest record. Stage-only oracles remain private and must be injected by test harness at the correct stage; never send these to normal inference.

### Critical limitations / fixture fidelity

- SC-05: crack→breakage uses the same track, but different shape footprints have different areas; separate controlled stage input holds extent at 0.08 for the nature-only test. SC-30 matches nominal extent/severity settings; true mask area varies by class and part. Exact equal-extent criticality comparison still needs a controlled stage fixture.
- SC-14: simulated measurement interval is explicitly illustrative and crosses the frozen example tolerance; not calibrated on real data.
- SC-15/18: overlapping near-angle views are homographies of a planar image, not independent real 3D projections. SC-16 simulates non-comparability with severe perspective/degradation/obscuration; real alignment failure needs actual 3D or photographic views.
- SC-23: scoped mock authorization input tests the integration boundary, not production permissions. SC-24: metadata lives in the snapshot, not embedded EXIF; actual EXIF ingestion remains future work.
- SC-26/36: schematic rain, dirt, glare, blur and night simulate visual variation. Device models, optical physics, 10 independent geometry families and real weather are not established.
- SC-28: separate corrupt upload, not corruption of the valid normal manifest. SC-33: malformed CSV and candidate historical report; no PDF/OCR/NLP parser is implemented. SC-34: simple image overlay, not an actual generative-AI forgery or a validated forensic detector.
- HD-06: schematic wheel-area damage, not evidence of real mechanical failure. HD-07: duplicate evidence across views and multi-zone evidence, not a validated vehicle-specific force propagation model. HD-11: topology is a mock. HD-12: three private staged expert dispositions, not live UI review or actual expert evidence. HDR is not implemented; no automated severity diagnosis or safety clearance.
- Expected statuses assume independent sufficiently accurate perception and policy prerequisites. A fixture does not establish real prediction accuracy, precision, recall, safety, fraud or compensation decisions.

## Technical references

- OpenCV, Geometric Image Transformations: https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html — same geometry for masks/images; nearest-neighbor interpolation for categorical masks.
- Pillow Image API: https://pillow.readthedocs.io/en/stable/reference/Image.html — decode/verify image integrity and dimensions.
- scikit-learn GroupShuffleSplit: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html — group-based splits for future independent assets; no forced split on this regression corpus.
- Existing Phase 3 research and annotation specification remain the source for the wider external dataset acquisition plan. No internet images incorporated in this batch.

## Next task

Freeze this regression corpus. Obtain authorized CarDD / parts datasets; inspect licenses, archive checksums, class mapping, instance mask quality, duplicates, image lineage and usable real-image data. Only scrape authorized sources to fill demonstrated gaps. Real perception and regression data remain separate; do not train on this batch or use test cases to tune thresholds.
