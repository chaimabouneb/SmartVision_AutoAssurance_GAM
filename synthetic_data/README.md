# Phase 3.4 — Reference dossier generator (pilot 0.1)

**Additive delivery:** merge the `AutoClaim_AI/` folder into the existing repository; no baseline, diagram or existing Phase 3 document is overwritten. The two schemas under `synthetic_data/contracts/` are byte-identical frozen copies for standalone testing. Do not edit them independently of the versioned contract. No downloaded assets, real GAM data or trained model are included.

## Run on Windows / PowerShell

From the `AutoClaim_AI` project root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r synthetic_data/requirements.txt
python -m synthetic_data.validate data/synthetic/pilot-v1
python -m unittest discover -s tests/dataset -v
python -m synthetic_data.generate --out data/synthetic/pilot-v2 --runtime-out data/runtime/pilot-v2
python -m synthetic_data.validate data/synthetic/pilot-v2
```

Use an existing virtual environment if appropriate; prefer a dedicated dataset environment if it already contains incompatible OpenCV or NumPy versions. Do not install both OpenCV variants intentionally. Linux activation is `source .venv/bin/activate`. The generated reference dataset is included, so generation is optional. The generator rejects an existing output directory; choose a new path. Runtime export contains only serving snapshots, blobs and observable documents. Do not mount the private archive/manifest in the inference worker. Access control is a deployment responsibility, not provided by directory names.

## Components

- `renderer.py`: original schematic 2D vehicle geometry, part masks, canonical damage footprints, appearance, acquisition affine transforms, noise, lighting, blur, occlusion and corresponding visible masks.
- `configs/pilot.json`: controlled timeline, explicit test intent and independent simulated hidden-defect counterexample. It is a *pilot-specific* configuration, not a general scenario DSL; the four track keys, three dates and panel topology are fixed in this milestone.
- `generate.py`: deterministic IDs, evidence snapshots, image hashes, historical report, compensation proof, CSV adapter fixture, private physical/visual truth, regression manifest, previews, provenance and allowlisted runtime export.
- `validate.py`: frozen JSON Schema validation with format checks, normal-case chronology, references and digests, pixel-mask and box invariants, coverage and visibility, split consistency, hidden counterexample and provenance inventory checks.
- `tests/dataset/test_pilot.py`: nine executed regression tests for the generator and validator, not application acceptance tests.

## Data contract

`data/synthetic/pilot-v1/` contains `serving/`, `blobs/`, `documents/`, `labels_private/`, `masks_private/`, `previews_private/`, `splits/`, `manifest.json`, `provenance_private.json`. Photo IDs are UUIDs; blob names are SHA-256 of PNG bytes. Documentary refs are relative to the dataset root. All IDs and plates are fictitious. Private IDs, simulated severity/hidden truth and expected statuses must never reach inference. The manifest contains private label refs, so it is not a runtime input. `REGRESSION` split is the only split; do not train on this fixture.

The projected mask retains the region under the occluder, the visible mask excludes it. Bounding boxes use half-open `[xmin,ymin,xmax,ymax]` pixel bounds; normalized boxes divide by width/height; empty visible mask has null box. Canonical extent is damage footprint pixels / canonical modeled part pixels, not physical surface area. The affine transform is ground truth for test evaluation only. A future COCO exporter should use pixel xywh and RLE (not the current custom JSON directly).

## Limitations and next step

The renderer is a schematic vehicle, not a 3D geometry engine; no calibrated shape deformation, realistic camera projection, or true impact physics. Four cardinal views are disjoint, not overlapping 3D projections; this pilot cannot validate multi-view deduplication or registration algorithms. The dents are simulated shading; S1–S3 are independent scenario labels, not physical measurements or validated severity thresholds. No hidden diagnostic inference is implemented. The CSV has blank costs/labor, not fabricated estimates. Reproducibility was checked byte-for-byte within the tested environment; not guaranteed across dependencies/platforms. This pilot validator intentionally rejects invalid chronology/identity rather than accepting intentional anomalies; future anomaly fixtures require an explicit separate validation policy. Remaining work: implement scenario DSL/variant fixtures, additional renderer geometries and overlapping views, stress/negative cases, full leakage audit and authorized real perception dataset. Do not mark Phase 3 complete.
