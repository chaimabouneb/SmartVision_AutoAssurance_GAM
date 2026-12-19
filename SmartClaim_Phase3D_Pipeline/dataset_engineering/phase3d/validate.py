"""Phase 3D validation gate. Exit code 0 only if every invariant holds.

Checks: schema/referential integrity, audit reconciliation (counts must match the Phase 3B
audits exactly), taxonomy coverage, geometry bounds, image files, split leakage (if present).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import taxonomy as tx
from .common import (default_jobs, derived_out, load_unified, read_csv, read_json, sha256_file,
                     write_json)

INVALID_CODES = {"POLYGON_TOO_FEW_POINTS", "POLYGON_INVALID_COORDINATES", "POLYGON_OUT_OF_BOUNDS",
                 "POLYGON_TOO_FEW_DISTINCT_POINTS", "POLYGON_ZERO_AREA", "INVALID_POLYGON_HOLE",
                 "UNSUPPORTED_GEOMETRY", "INVALID_YOLO_ROW"}
REQ_IMG = {"image_id", "source", "sha256", "width", "height", "file", "tasks_declared", "tasks_valid",
           "source_paths", "flags"}
REQ_ANN = {"ann_id", "image_id", "source", "task", "native_class", "canonical_class", "group_class",
           "geometry_type", "qc_status", "origin"}


def run(unified, deep=False, jobs=None, out=None):
    jobs = jobs or default_jobs()
    unified = Path(unified)
    images, anns = load_unified(unified)
    manifest = read_json(unified / "manifest.json")
    fails, notes = [], {}

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    ids = {i["image_id"] for i in images}
    check(len(ids) == len(images), "duplicate image_id")
    check(len({a["ann_id"] for a in anns}) == len(anns), "duplicate ann_id")
    check(all(REQ_IMG <= i.keys() for i in images), "image record missing required field")
    check(all(REQ_ANN <= a.keys() for a in anns), "annotation record missing required field")
    check(all(a["image_id"] in ids for a in anns), "annotation references unknown image")
    check(len({i["sha256"] for i in images}) == len(images), "two unified images share a SHA-256")
    wh = {i["image_id"]: (i["width"], i["height"]) for i in images}

    missing = [i["file"] for i in images if not (unified / i["file"]).is_file()]
    check(not missing, f"missing materialised images: {missing[:3]}")
    if deep and not missing:
        with ThreadPoolExecutor(max_workers=max(4, jobs)) as pool:
            got = list(pool.map(lambda i: sha256_file(unified / i["file"]), images))
        bad = [i["image_id"] for i, g in zip(images, got) if g != i["sha256"]]
        check(not bad, f"materialised image hash mismatch: {bad[:3]}")
    notes["deep_hash_check"] = deep

    for a in anns:
        if a["qc_status"] != "VALID":
            check(a["qc_reason"], f"{a['ann_id']} quarantined without reason")
            continue
        W, H = wh[a["image_id"]]
        check(a["canonical_class"] and a["group_class"] and a["taxonomy_status"] != "UNMAPPED",
              f"{a['ann_id']} valid but unmapped")
        check(tx.lookup(a["source"], a["task"], a["native_class"]) is not None,
              f"{a['ann_id']} native class not in taxonomy")
        b = a["bbox_xyxy_px"]
        check(b and 0 <= b[0] < b[2] <= W + 1e-6 and 0 <= b[1] < b[3] <= H + 1e-6, f"{a['ann_id']} bbox out of bounds")
        check(a["area_px"] and a["area_px"] > 0, f"{a['ann_id']} non-positive area")
        if a["geometry_type"] == "polygon":
            check(len(a["exterior"]) >= 3, f"{a['ann_id']} polygon <3 points")

    # ---- reconciliation with Phase 3B audits (exact counts)
    for name, src in manifest["sources"].items():
        audit = Path(src["audit_dir"])
        classes = read_csv(audit / "classes.csv")
        issues = read_csv(audit / "issues.csv")
        audit_imgs = read_csv(audit / "images.csv")
        dups = json.loads((audit / "duplicates.json").read_text(encoding="utf-8"))
        got = Counter((a["task"], a["native_class"]) for a in anns if a["source"] == name and a["qc_status"] == "VALID")
        want = Counter({(r["task"], r["native_class"]): int(r["instances"]) for r in classes})
        check(got == want, f"{name}: valid instances differ from audit classes.csv "
                           f"(diff: {dict((got - want) + (want - got))})")
        q_got = sum(a["qc_status"] != "VALID" for a in anns if a["source"] == name)
        q_want = sum(r["code"] in INVALID_CODES for r in issues)
        check(q_got == q_want, f"{name}: quarantined {q_got} != audit invalid issues {q_want}")
        n_img = sum(i["source"] == name for i in images)
        n_want = len(audit_imgs) - sum(len(g) - 1 for g in dups)
        check(n_img == n_want, f"{name}: unique images {n_img} != audit {len(audit_imgs)} - duplicates = {n_want}")
        notes[name] = dict(unique_images=n_img, valid_instances=sum(got.values()), quarantined=q_got,
                           audit_rows=len(audit_imgs), exact_duplicate_extra=sum(len(g) - 1 for g in dups))

    # ---- splits (optional, only if produced)
    sp = unified / "derived" / "splits"
    if (sp / "split_assignments.csv").is_file():
        rows = read_csv(sp / "split_assignments.csv")
        check({r["image_id"] for r in rows} == ids and len(rows) == len(ids), "splits do not cover every image once")
        by_group = {}
        for r in rows:
            by_group.setdefault(r["group_id"], set()).add(r["split"])
        check(all(len(v) == 1 for v in by_group.values()), "a group spans several splits (leakage)")
        sha = {i["image_id"]: i["sha256"] for i in images}
        by_sha = {}
        for r in rows:
            by_sha.setdefault(sha[r["image_id"]], set()).add(r["split"])
        check(all(len(v) == 1 for v in by_sha.values()), "identical image content spans several splits")
        notes["splits"] = read_json(sp / "split_report.json")["status"]
    else:
        notes["splits"] = "not produced"

    rep = dict(status="PASSED" if not fails else "FAILED", failures=fails[:50], n_failures=len(fails),
               images=len(images), annotations=len(anns), notes=notes)
    d = derived_out(unified, "validation", out)
    write_json(d / "validation_report.json", rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--deep", action="store_true", help="re-hash every materialised image")
    ap.add_argument("--jobs", type=int, default=default_jobs())
    ap.add_argument("--out")
    a = ap.parse_args()
    rep = run(a.unified, a.deep, a.jobs, a.out)
    print(json.dumps(rep, indent=2))
    sys.exit(0 if rep["status"] == "PASSED" else 1)


if __name__ == "__main__":
    main()
