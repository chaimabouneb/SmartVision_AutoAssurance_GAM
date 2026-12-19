"""Phase 3D step 1: build the unified dataset from audited external sources.

Read-only on data/external. Output (new directory, never overwritten):
  images.jsonl        one record per UNIQUE image (HITL exact-duplicate pairs merged by SHA-256)
  annotations.jsonl   one record per annotation instance (valid or quarantined)
  quarantine.csv      invalid instances (excluded from training, never deleted)
  images/<image_id>.<ext>   materialised copy of every unique image
  taxonomy_v1.csv/json, manifest.json, stats.json
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import yaml

from dataset_engineering.inspect import polygon_error
from . import taxonomy as tx
from .common import (SCHEMA_VERSION, bbox_of, code_digest, default_jobs, materialize,
                     poly_area, read_csv, read_json, rnd, sha256_file, write_csv,
                     write_json, write_jsonl)

TINY_AREA_PX = 16.0
TINY_AREA_FRACTION = 2e-5


# --------------------------------------------------------------------------- helpers
def _instance(source, task, native, trow, geometry, exterior, interior, bbox, W, H, origin,
              qc_status="VALID", qc_reason="", area=None, raw=None):
    flags = []
    if qc_status == "VALID":
        if area is None:
            area = poly_area(exterior) - sum(poly_area(h) for h in interior)
        if area < TINY_AREA_PX or area / (W * H) < TINY_AREA_FRACTION:
            flags.append("TINY_INSTANCE")
    rec = dict(
        source=source, task=task, native_class=native,
        canonical_class=trow["canonical_class"] if trow else None,
        group_class=trow["group_class"] if trow else None,
        position=trow["position"] if trow else None,
        side=trow["side"] if trow else None,
        taxonomy_status=trow["status"] if trow else "UNMAPPED",
        joint_training=bool(trow and trow["joint_training"]),
        geometry_type=geometry,
        exterior=[[rnd(x), rnd(y)] for x, y in exterior] if exterior else None,
        interior=[[[rnd(x), rnd(y)] for x, y in h] for h in interior] if interior else [],
        bbox_xyxy_px=[rnd(v) for v in bbox] if bbox else None,
        bbox_xyxy_norm=[rnd(bbox[0] / W, 6), rnd(bbox[1] / H, 6),
                        rnd(bbox[2] / W, 6), rnd(bbox[3] / H, 6)] if bbox else None,
        area_px=rnd(area) if area is not None else None,
        area_fraction=rnd(area / (W * H), 8) if area is not None else None,
        qc_status=qc_status, qc_reason=qc_reason, qc_flags=flags, origin=origin)
    if raw is not None:  # keep the offending native geometry for diagnosis (never repaired)
        rec["raw_geometry"] = raw
    return rec


# --------------------------------------------------------------------------- HITL worker
def parse_supervisely(args):
    raw_root, img_rel, W, H, source = args
    raw_root = Path(raw_root)
    parts = list(PurePosixPath(img_rel).parts)
    out = dict(img_rel=img_rel, ann_rel=None, ann_exists=False, instances=[], problems=[])
    if "img" not in parts:
        out["problems"].append("NO_IMG_SEGMENT")
        return out
    i = parts.index("img")
    ann_rel = "/".join(parts[:i] + ["ann"] + parts[i + 1:-1] + [parts[-1] + ".json"])
    out["ann_rel"] = ann_rel
    path = raw_root / ann_rel
    if not path.is_file():
        out["problems"].append("NO_ANNOTATION_FILE")
        return out
    out["ann_exists"] = True
    try:
        obj = read_json(path)
    except Exception as exc:  # noqa: BLE001
        out["problems"].append(f"INVALID_JSON:{type(exc).__name__}")
        return out
    size = obj.get("size", {})
    if (size.get("width"), size.get("height")) != (W, H):
        out["problems"].append("ANNOTATION_DIMENSION_MISMATCH")
        return out
    for idx, ann in enumerate(obj.get("objects", [])):
        native = str(ann.get("classTitle", ""))
        task = tx.task_of(source, native)
        trow = tx.lookup(source, task, native) if task else None
        origin = dict(file=ann_rel, index=idx, native_id=ann.get("id"))
        if trow is None:
            out["instances"].append(_instance(source, "unknown", native, None, "polygon", None, None,
                                              None, W, H, origin, "QUARANTINED", "UNMAPPED_NATIVE_CLASS"))
            continue
        if ann.get("geometryType") != "polygon":
            out["instances"].append(_instance(source, task, native, trow, str(ann.get("geometryType")),
                                              None, None, None, W, H, origin,
                                              "QUARANTINED", "UNSUPPORTED_GEOMETRY"))
            continue
        pts = ann.get("points", {})
        ext = pts.get("exterior", [])
        err = polygon_error(ext, W, H)
        if err:
            out["instances"].append(_instance(source, task, native, trow, "polygon", None, None, None,
                                              W, H, origin, "QUARANTINED", err, raw=ext))
            continue
        holes = pts.get("interior", [])
        bad = next((polygon_error(h, W, H) for h in holes if polygon_error(h, W, H)), None)
        if bad:
            out["instances"].append(_instance(source, task, native, trow, "polygon", None, None, None,
                                              W, H, origin, "QUARANTINED", "INVALID_POLYGON_HOLE:" + bad))
            continue
        out["instances"].append(_instance(source, task, native, trow, "polygon", ext, holes,
                                          bbox_of(ext), W, H, origin))
    return out


# --------------------------------------------------------------------------- SYNDCAR worker
def parse_yolo(args):
    (raw_root, img_rel, W, H, source, dmg_rel, part_rel, dmg_names, part_names) = args
    raw_root = Path(raw_root)
    out = dict(img_rel=img_rel, ann_rel=None, ann_exists=True, instances=[], problems=[],
               label_files=[x for x in (dmg_rel, part_rel) if x], empty_tasks=[])
    for task, rel, names in (("damage", dmg_rel, dmg_names), ("part", part_rel, part_names)):
        if not rel:
            out["problems"].append(f"MISSING_{task.upper()}_LABEL_FILE")
            continue
        text = (raw_root / rel).read_text(encoding="utf-8-sig")
        if not any(x.strip() for x in text.splitlines()):
            out["empty_tasks"].append(task)   # observed fact: label file exists but is empty
        for ln, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            origin = dict(file=rel, index=ln, native_id=None)
            try:
                vals = line.split()
                native = names[int(vals[0])]
                coords = list(map(float, vals[1:]))
                assert all(math.isfinite(c) and 0 <= c <= 1 for c in coords)
                trow = tx.lookup(source, task, native)
                if task == "damage":
                    assert len(coords) == 4
                    cx, cy, bw, bh = coords
                    assert bw > 0 and bh > 0
                    x0, y0, x1, y1 = (cx - bw / 2) * W, (cy - bh / 2) * H, (cx + bw / 2) * W, (cy + bh / 2) * H
                    assert x0 >= -1e-6 and y0 >= -1e-6 and x1 <= W + 1e-6 and y1 <= H + 1e-6
                    box = [max(0, x0), max(0, y0), min(W, x1), min(H, y1)]
                    if trow is None:
                        raise KeyError(native)
                    out["instances"].append(_instance(source, task, native, trow, "bbox", None, None, box,
                                                      W, H, origin, area=(box[2] - box[0]) * (box[3] - box[1])))
                else:
                    assert len(coords) % 2 == 0
                    norm = list(zip(coords[::2], coords[1::2]))
                    assert polygon_error(norm, 1, 1) is None
                    if trow is None:
                        raise KeyError(native)
                    ext = [(x * W, y * H) for x, y in norm]
                    out["instances"].append(_instance(source, task, native, trow, "polygon", ext, [],
                                                      bbox_of(ext), W, H, origin))
            except (ValueError, KeyError, AssertionError, IndexError):
                out["instances"].append(_instance(source, task, line.split()[0] if line.split() else "",
                                                  None, "unknown", None, None, None, W, H, origin,
                                                  "QUARANTINED", "INVALID_YOLO_ROW"))
    return out


def _yolo_names(raw, yaml_name):
    hits = [p for p in raw.rglob(yaml_name)]
    if len(hits) != 1:
        raise ValueError(f"{yaml_name}: expected exactly one file, found {len(hits)}")
    names = yaml.safe_load(hits[0].read_text(encoding="utf-8-sig"))["names"]
    return dict(enumerate(names)) if isinstance(names, list) else {int(k): v for k, v in names.items()}


def _label_index(raw, folder):
    idx = defaultdict(list)
    for p in raw.rglob("*.txt"):
        if folder in p.relative_to(raw).parts:
            idx[p.stem].append(p.relative_to(raw).as_posix())
    return idx


# --------------------------------------------------------------------------- build
def _load_source(name, root, audit, jobs):
    root, audit = Path(root).resolve(), Path(audit).resolve()
    receipt = read_json(root / "receipt.json")
    fmt = receipt["source"]["format"]
    raw = root / "raw"
    rows = read_csv(audit / "images.csv")
    if not rows:
        raise ValueError(f"{name}: audit images.csv is empty")
    tasks = []
    if fmt == "supervisely":
        tasks = [(str(raw), r["path"], int(r["width"]), int(r["height"]), name) for r in rows]
        fn = parse_supervisely
    elif fmt == "syndcar":
        dn, pn = _yolo_names(raw, "data_damage.yaml"), _yolo_names(raw, "data_parts.yaml")
        di, pi = _label_index(raw, "labels_damage"), _label_index(raw, "labels_parts")
        for r in rows:
            stem = Path(r["path"]).stem
            d = di.get(stem, [])
            p = pi.get(stem, [])
            tasks.append((str(raw), r["path"], int(r["width"]), int(r["height"]), name,
                          d[0] if len(d) == 1 else None, p[0] if len(p) == 1 else None, dn, pn))
        fn = parse_yolo
    else:
        raise ValueError(f"{name}: unsupported format {fmt}")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        parsed = list(pool.map(fn, tasks, chunksize=32))
    return dict(name=name, root=root, raw=raw, audit=audit, receipt=receipt, rows=rows,
                parsed={p["img_rel"]: p for p in parsed})


def build(sources, out, jobs=None, image_mode="copy", verify_raw=False, empty_as_negative=False):
    jobs = jobs or default_jobs()
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".unified-", dir=out.parent))
    try:
        loaded = [_load_source(n, r, a, jobs) for n, r, a in sources]
        if verify_raw:
            for s in loaded:
                _verify_raw(s, jobs)
        images, instances = [], []
        for s in loaded:
            by_sha = defaultdict(list)
            for r in s["rows"]:
                by_sha[r["sha256"]].append(r)
            for sha, rws in sorted(by_sha.items()):
                rws = sorted(rws, key=lambda r: r["path"])
                first = rws[0]
                image_id = f"{s['name']}-{sha[:16]}"
                ext = Path(first["path"]).suffix.lower()
                paths, tasks_decl, tasks_valid, flags = [], set(), set(), []
                empty_tasks = set()
                per_task_paths = defaultdict(list)
                for r in rws:
                    p = s["parsed"][r["path"]]
                    ptasks = sorted({i["task"] for i in p["instances"] if i["task"] != "unknown"})
                    for t in ptasks:
                        per_task_paths[t].append(r["path"])
                    paths.append(dict(path=r["path"], folder=r["path"].split("/")[0],
                                      annotation_file=p["ann_rel"], label_files=p.get("label_files"),
                                      tasks=ptasks, problems=p["problems"]))
                    tasks_decl.update(ptasks)
                    empty_tasks.update(p.get("empty_tasks", []))
                    for i in p["instances"]:
                        i["_img_path"] = r["path"]
                        i["image_id"] = image_id
                        instances.append(i)
                        if i["qc_status"] == "VALID":
                            tasks_valid.add(i["task"])
                    flags += [f"{x}" for x in p["problems"]]
                if any(len(v) > 1 for v in per_task_paths.values()):
                    flags.append("DUPLICATE_TASK_CONFLICT")
                if not tasks_decl and not empty_tasks:
                    flags.append("NO_TASK_LABELS_NOT_A_NEGATIVE")
                if int(first["exif_orientation"] or 1) != 1:
                    flags.append("EXIF_ORIENTATION_REVIEW")
                images.append(dict(
                    image_id=image_id, source=s["name"], sha256=sha, width=int(first["width"]),
                    height=int(first["height"]), file=f"images/{image_id}{ext}",
                    exif_orientation=int(first["exif_orientation"] or 1),
                    gps_tag_present=str(first["gps_tag_present"]) == "True",
                    tasks_declared=sorted(tasks_decl), tasks_valid=sorted(tasks_valid),
                    empty_label_tasks=sorted(empty_tasks),
                    tasks_negative=sorted(empty_tasks) if empty_as_negative else [],
                    source_paths=paths, merged_duplicate_paths=len(rws) > 1,
                    flags=sorted(set(flags)), _raw=str(s["raw"] / first["path"])))
        images.sort(key=lambda r: r["image_id"])

        # stable annotation ids + instance-level QC flags
        counters, seen = Counter(), set()
        instances.sort(key=lambda i: (i["image_id"], i["task"], i["origin"]["file"], i["origin"]["index"]))
        for i in instances:
            key = (i["image_id"], i["task"])
            counters[key] += 1
            i["ann_id"] = f"{i['image_id']}-{i['task'][0]}{counters[key]:03d}"
            i.pop("_img_path", None)
            if i["qc_status"] == "VALID":
                sig = (i["image_id"], i["task"], i["native_class"],
                       json.dumps(i["exterior"] or i["bbox_xyxy_px"]))
                if sig in seen:
                    i["qc_flags"].append("DUPLICATE_INSTANCE_SAME_IMAGE")
                seen.add(sig)

        (tmp / "images").mkdir()
        pairs = [(Path(im["_raw"]), tmp / im["file"]) for im in images]
        with ThreadPoolExecutor(max_workers=max(4, jobs)) as pool:
            list(pool.map(lambda sd: materialize(sd[0], sd[1], image_mode), pairs))
        for im in images:
            im.pop("_raw")

        write_jsonl(tmp / "images.jsonl", images)
        write_jsonl(tmp / "annotations.jsonl", instances)
        quarantine = [dict(ann_id=i["ann_id"], image_id=i["image_id"], source=i["source"], task=i["task"],
                           native_class=i["native_class"], reason=i["qc_reason"],
                           file=i["origin"]["file"], index=i["origin"]["index"])
                      for i in instances if i["qc_status"] != "VALID"]
        write_csv(tmp / "quarantine.csv", quarantine,
                  ["ann_id", "image_id", "source", "task", "native_class", "reason", "file", "index"])
        write_csv(tmp / "taxonomy_v1.csv", tx.rows_as_dicts(), tx.FIELDS)
        write_json(tmp / "taxonomy_v1.json", dict(version=tx.TAXONOMY_VERSION, rows=tx.rows_as_dicts()))
        stats = _stats(images, instances)
        write_json(tmp / "stats.json", stats)
        write_json(tmp / "manifest.json", dict(
            schema_version=SCHEMA_VERSION, taxonomy_version=tx.TAXONOMY_VERSION,
            status="UNIFIED_NOT_SPLIT_NOT_TRAINING_APPROVED",
            created_at=datetime.now(timezone.utc).isoformat(),
            raw_external_data_modified=False,
            sources={s["name"]: dict(
                root=str(s["root"]), receipt_sha256=sha256_file(s["root"] / "receipt.json"),
                archive_sha256=s["receipt"].get("archive_sha256"),
                license=s["receipt"]["source"]["license"], domain=s["receipt"]["source"]["domain"],
                audit_dir=str(s["audit"]),
                audit_files_sha256={f.name: sha256_file(f) for f in sorted(s["audit"].glob("*")) if f.is_file()},
            ) for s in loaded},
            policy=dict(empty_yolo_label_is_verified_negative=bool(empty_as_negative)),
            counts=stats["totals"], code_sha256=code_digest()))
        tmp.rename(out)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return stats


def _verify_raw(s, jobs):
    expected = {f["path"]: f["sha256"] for f in s["receipt"]["files"]}
    paths = [s["raw"] / p for p in expected]
    with ThreadPoolExecutor(max_workers=max(4, jobs)) as pool:
        got = list(pool.map(sha256_file, paths))
    bad = [p for p, g in zip(expected, got) if g != expected[p]]
    if bad:
        raise ValueError(f"Raw {s['name']} changed since import: {bad[:5]}")


def _stats(images, instances):
    t = Counter()
    by = defaultdict(Counter)
    for im in images:
        by["images_per_source"][im["source"]] += 1
        if len(im["tasks_valid"]) == 2:
            by["images_with_both_tasks"][im["source"]] += 1
        for tk in im["tasks_valid"]:
            by["images_per_source_task"][f"{im['source']}:{tk}"] += 1
        for tk in im.get("empty_label_tasks", []):
            by["empty_label_images"][f"{im['source']}:{tk}"] += 1
        for tk in im.get("tasks_negative", []):
            by["verified_negative_images"][f"{im['source']}:{tk}"] += 1
    for i in instances:
        if i["qc_status"] == "VALID":
            by["valid_instances_per_source_task"][f"{i['source']}:{i['task']}"] += 1
            by["valid_instances_per_group"][f"{i['source']}:{i['task']}:{i['group_class']}"] += 1
        else:
            by["quarantined"][i["qc_reason"]] += 1
        for f in i["qc_flags"]:
            by["instance_flags"][f] += 1
    t.update(images=len(images), annotations=len(instances),
             valid_annotations=sum(i["qc_status"] == "VALID" for i in instances),
             quarantined_annotations=sum(i["qc_status"] != "VALID" for i in instances),
             merged_duplicate_images=sum(im["merged_duplicate_paths"] for im in images))
    return dict(totals=dict(t), **{k: dict(v) for k, v in by.items()})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hitl-root", required=True)
    ap.add_argument("--hitl-audit", required=True)
    ap.add_argument("--syndcar-root", required=True)
    ap.add_argument("--syndcar-audit", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=default_jobs())
    ap.add_argument("--images", choices=["copy", "hardlink"], default="copy")
    ap.add_argument("--verify-raw-hashes", action="store_true",
                    help="Re-hash every raw file against receipt.json (slow, thorough).")
    ap.add_argument("--empty-yolo-as-negative", action="store_true",
                    help="Treat an EMPTY YOLO label file as a verified negative for that task. "
                         "Only after confirming it visually / in the dataset documentation.")
    a = ap.parse_args()
    stats = build([("hitl", a.hitl_root, a.hitl_audit), ("syndcar", a.syndcar_root, a.syndcar_audit)],
                  a.out, a.jobs, a.images, a.verify_raw_hashes, a.empty_yolo_as_negative)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
