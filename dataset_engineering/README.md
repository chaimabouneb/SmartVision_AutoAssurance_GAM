# Phase 3B intake and inspection

Merge this folder and the accompanying docs/tests into AutoClaim_AI. Existing synthetic files are untouched. Python 3.13 environment can be reused. Commands below are PowerShell from project root.

```powershell
python -m pip install -r dataset_engineering/requirements.txt
New-Item -ItemType Directory -Force data/downloads | Out-Null
```

Download the original dataset archives manually (no credential sharing). See `docs/03_Dataset_Engineering/10_External_Dataset_Registry.md` for publisher links. Save as `data/downloads/hitl.zip` and `data/downloads/syndcar.zip`, or change the commands to match the actual names. Review license, provenance and your intended use before acknowledging. If Download All returns an outer ZIP containing an inner ZIP, manually extract the authorized inner dataset archive and import that instead. Never execute scripts from a downloaded archive. Optional HITL via official Kaggle CLI, after authentication using your own account and verifying publisher/version:

```powershell
python -m pip install kaggle
kaggle datasets download -d humansintheloop/car-parts-and-car-damages -p data/downloads
```

Use actual downloaded name (normally car-parts-and-car-damages.zip). No need to unzip using Kaggle CLI. Manual publisher form remains an option.

```powershell
python -m dataset_engineering.acquire hitl data/downloads/hitl.zip --out data/external/hitl-v1 --license-reviewed
python -m dataset_engineering.acquire syndcar data/downloads/syndcar.zip --out data/external/syndcar-v1 --license-reviewed
python -m dataset_engineering.inspect data/external/hitl-v1 --out data/audits/hitl-v1
python -m dataset_engineering.inspect data/external/syndcar-v1 --out data/audits/syndcar-v1
python -m unittest discover -s tests/dataset -p test_external_intake.py -v
```

Restricted example ONLY after approval covering the intended use, not a workaround:

```powershell
python -m dataset_engineering.acquire cardd data/downloads/cardd.zip --out data/external/cardd-v1 --license-reviewed --permission C:/private/permissions/cardd.pdf
python -m dataset_engineering.inspect data/external/cardd-v1 --out data/audits/cardd-v1
```

Import accepts ZIP or extracted folder, creates immutable-by-convention raw/ and receipt.json, refuses existing destination, checks ZIP paths/symlinks/size and hashes every file. Not an adversarial sandbox; use trusted local downloads and controlled directories. Permission receipt stores digest only; keep evidence securely. User attestation does not prove authorization.

Reports: summary.json, classes.csv (native task/class/geometry counts), images.csv (dimensions, hashes, EXIF orientation, task availability), issues.csv, duplicates.json (exact duplicates within source). No file is repaired or removed. Corrupt images, out-of-range labels, unresolved images, task gaps and RLE requiring decoder are reported. Layout expectations are based on publisher documentation and local representative fixtures, not actual archives. Unrecognized annotations produce issues, not negative labels. Unexpected malformed annotation structure may terminate audit; preserve raw files and share error for adapter correction. Supervisely-style polygons, SYNDCAR flat unique image stems and COCO path suffixes supported; ambiguous names are not guessed. CDDM/VeRi inventory only. No cross-source/perceptual dedup, split, full RLE decoding, privacy masking, conversion or training release yet. Test reports are fixture results, not external dataset quality metrics.

Send the two summary.json files and issues.csv files (review them first for any sensitive identifiers in file names) for next phase. Do not upload original restricted data. Use a new output path on reruns. Keep data/downloads, external, audits and permission files out of git (review .gitignore; no existing file overwritten).
