"""Phase 3D step 4: export a YOLO dataset (Phase 4A baseline input) from unified + splits.

  parts  : segmentation, polygons only (SYNDCAR parts + HITL parts)
  damage : --mode seg (HITL polygons only) | det (boxes from all sources)

Only VALID instances of joint-training taxonomy rows are exported. Images are included only
for tasks they actually carry labels for: an image without a label for a task is NOT a negative.
Exports from a PROVISIONAL split are marked as such in export_manifest.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

from . import taxonomy as tx
from .common import derived_out, load_unified, read_json, write_json

CORE_DAMAGE = {"SCRATCH", "DENT", "CRACK", "BREAKAGE"}


def run(unified, splits, task, mode="seg", level="group", sources=("hitl", "syndcar"),
        core_only=False, out=None, name=None):
    unified, splits = Path(unified), Path(splits)
    images, anns = load_unified(unified)
    with (splits / "split_assignments.csv").open(encoding="utf-8", newline="") as f:
        split_of = {r["image_id"]: r["split"] for r in csv.DictReader(f)}
    split_status = read_json(splits / "split_report.json")["status"]
    key = "group_class" if (task == "damage" or level == "group") else "canonical_class"
    if task == "part":
        mode = "seg"
    names = sorted({r[key] for r in tx.ROWS if r["task"] == task and r["joint_training"]
                    and r["source"] in sources and (not core_only or task != "damage"
                                                    or r["group_class"] in CORE_DAMAGE)})
    index = {n: i for i, n in enumerate(names)}
    out = derived_out(unified, name or f"yolo_{task}_{mode}_{level if task == 'part' else 'group'}", out)
    for sp in ("train", "val", "test"):
        (out / "images" / sp).mkdir(parents=True)
        (out / "labels" / sp).mkdir(parents=True)
    by_img = defaultdict(list)
    for a in anns:
        if (a["task"] == task and a["qc_status"] == "VALID" and a["joint_training"] and a["source"] in sources
                and "DUPLICATE_INSTANCE_SAME_IMAGE" not in a["qc_flags"] and a[key] in index):
            by_img[a["image_id"]].append(a)
    counts, skipped = defaultdict(Counter), Counter()
    for im in images:
        neg = task in im.get("tasks_negative", [])
        if im["source"] not in sources or (im["image_id"] not in by_img and not neg):
            continue
        lines = []
        for a in by_img.get(im["image_id"], []):
            c = index[a[key]]
            if mode == "seg":
                if a["geometry_type"] != "polygon":
                    skipped["bbox_only_in_seg_mode"] += 1
                    continue
                pts = " ".join(f"{x / im['width']:.6f} {y / im['height']:.6f}" for x, y in a["exterior"])
                lines.append(f"{c} {pts}")
            else:
                x0, y0, x1, y1 = a["bbox_xyxy_norm"]
                lines.append(f"{c} {(x0 + x1) / 2:.6f} {(y0 + y1) / 2:.6f} {x1 - x0:.6f} {y1 - y0:.6f}")
            counts[split_of[im["image_id"]]][a[key]] += 1
        if not lines and not (neg and im["image_id"] not in by_img):
            skipped["image_without_exportable_label"] += 1
            continue
        if not lines:
            counts[split_of[im["image_id"]]]["__negative_images__"] += 1
        sp = split_of[im["image_id"]]
        ext = Path(im["file"]).suffix
        shutil.copy2(unified / im["file"], out / "images" / sp / f"{im['image_id']}{ext}")
        (out / "labels" / sp / f"{im['image_id']}.txt").write_text(
            "\n".join(lines) + "\n" if lines else "", encoding="utf-8")
        counts[sp]["__images__"] += 1
    yaml_text = (f"path: {out.resolve().as_posix()}\ntrain: images/train\nval: images/val\ntest: images/test\n"
                 f"nc: {len(names)}\nnames:\n" + "".join(f"  {i}: {n}\n" for i, n in enumerate(names)))
    (out / "data.yaml").write_text(yaml_text, encoding="utf-8")
    rep = dict(task=task, mode=mode, class_key=key, classes=names, sources=list(sources),
               taxonomy_version=tx.TAXONOMY_VERSION, split_status=split_status,
               warning="Provisional proxy-grouped split: development only, not a frozen test set.",
               counts={sp: dict(c) for sp, c in counts.items()}, skipped=dict(skipped))
    write_json(out / "export_manifest.json", rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--splits", help="default: <unified>/derived/splits")
    ap.add_argument("--task", choices=["part", "damage"], required=True)
    ap.add_argument("--mode", choices=["seg", "det"], default="seg")
    ap.add_argument("--level", choices=["group", "canonical"], default="group",
                    help="part class level (damage always uses group)")
    ap.add_argument("--sources", default="hitl,syndcar")
    ap.add_argument("--core-only", action="store_true", help="damage: only SCRATCH/DENT/CRACK/BREAKAGE")
    ap.add_argument("--out")
    a = ap.parse_args()
    splits = a.splits or str(Path(a.unified) / "derived" / "splits")
    print(json.dumps(run(a.unified, splits, a.task, a.mode, a.level, tuple(a.sources.split(",")),
                         a.core_only, a.out), indent=2))


if __name__ == "__main__":
    main()
