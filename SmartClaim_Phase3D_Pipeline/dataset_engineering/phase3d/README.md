# Phase 3D — Unified perception dataset (HITL + SYNDCAR)

Read-only on `data/external/`. Every output goes to a NEW directory and is never overwritten.
Python 3.12/3.13, deps already in your venv (Pillow, PyYAML, numpy).

## 0. Install (from AutoClaim_AI root, venv active)
Copy `dataset_engineering/phase3d/`, `tests/dataset/test_phase3d.py`, `docs/…` from this bundle into the project. No existing file is modified.

```powershell
python -m unittest discover -s tests/dataset -p test_phase3d.py -v      # 8 fixture tests, seconds
```

## 1. Run everything (single command, stages run in parallel)
```powershell
python -m dataset_engineering.phase3d.run_all `
  --hitl-root data/external/hitl-v1 --hitl-audit data/audits/hitl-v2 `
  --syndcar-root data/external/syndcar-v1 --syndcar-audit data/audits/syndcar-v2 `
  --out data/processed/unified-v1 --deep-validate
```
Pipeline: `normalize` → `[link_parts | splits | qc_visual]` in parallel → `validate` → `[export parts | export damage det | export damage seg (HITL)]` in parallel.
Add `--verify-raw-hashes` once for a full re-hash of raw files against `receipt.json` (slow). Add `--images hardlink` to save disk.

## 2. Gate: it must say COMPLETED and validation PASSED
```powershell
Get-Content data/processed/unified-v1/derived/phase3d_run_report.json
Get-Content data/processed/unified-v1/derived/validation/validation_report.json
Get-Content data/processed/unified-v1/stats.json
```
Expected (from your audits): HITL unique images **1371** (1812 − 441), 441 with both tasks; SYNDCAR **245**; quarantined = **4** (POLYGON_ZERO_AREA). `validate` enforces exact equality with the audit `classes.csv` per class.

## 3. Human step (≈15 min): taxonomy sign-off
Open `data/processed/unified-v1/derived/qc/review_sheet.html`. For each PROVISIONAL class check the red outline matches the proposed name. Record decisions in `derived/qc/taxonomy_signoff.csv` (ACCEPT / CHANGE:<CLASS>). Send it back; changes are made in `taxonomy.py` and the dataset regenerated to a new `--out` (e.g. `unified-v2`).
Also look at `derived/qc/overlays/QUARANTINE__*.jpg` (the 4 zero-area polygons, drawn red).

## 4. Outputs
| Path | Content |
|---|---|
| `images.jsonl`, `annotations.jsonl` | unified index (1 row per unique image / per instance), native class + canonical + group kept |
| `quarantine.csv` | invalid instances (kept, excluded from training) |
| `images/` | materialised copy of each unique image |
| `taxonomy_v1.csv/json` | all 61 native classes resolved |
| `derived/links/damage_part_links.jsonl` | damage → overlapping part (feeds temporal engine) |
| `derived/splits/` | PROVISIONAL grouped split (see warning) |
| `derived/qc/` | overlays, review sheet, sign-off CSV |
| `derived/yolo_*/` | ready-to-train YOLO datasets + `data.yaml` |

## 5. Honest limits (do not claim more)
* **Splits are provisional.** No verified vehicle/template lineage exists. Groups = exact duplicates + near duplicates (dHash ≤ 5) + SYNDCAR capture sessions (same `ID<n>`, ≤ 10 min apart). This blocks the known leakage routes but does NOT prove vehicle-level separation. Use for development only; never report final metrics, never mark a frozen test set.
* SYNDCAR `ID1..ID5` look like subject IDs (177/47/7/1/13 images) — unverified; check the dataset documentation.
* Images without a label for a task are NOT negatives; they are excluded from that task's export.
* HITL has no side (left/right) for doors/mirrors/wheels; SYNDCAR has no front/rear for doors. Joint training therefore uses `group_class` (DOOR, WHEEL…). Fine-level classes are kept for later.
* No severity, no temporal labels: these datasets teach perception only. Aggravation comes from the synthetic/longitudinal data and the temporal engine.
* HITL license is declared CC0 by the publisher with provenance to verify; SYNDCAR is CC BY 4.0 (keep attribution, DOI 10.17632/hzpj48krdt.1). `LICENSE_PLATE` regions: privacy review before any redistribution.

## 6. Next (Phase 4A) — start as soon as the gate passes
```powershell
python -m pip install ultralytics   # check its licence (AGPL-3.0) before any commercial use
yolo segment train data=data/processed/unified-v1/derived/yolo_part_seg_group/data.yaml model=yolo11n-seg.pt imgsz=640 epochs=60 project=runs name=parts_baseline
yolo detect  train data=data/processed/unified-v1/derived/yolo_damage_det_group/data.yaml model=yolo11n.pt imgsz=640 epochs=60 project=runs name=damage_baseline
```
Report per-source metrics (HITL real vs SYNDCAR synthetic) separately; a model good only on SYNDCAR is not evidence for real photos.
