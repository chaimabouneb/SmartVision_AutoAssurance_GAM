"""Phase 3D step 2c: visual QC.

Produces (a) annotation overlays stratified by class, (b) every quarantined instance,
(c) a taxonomy REVIEW SHEET (review_sheet.html + taxonomy_signoff.csv) so that the
PROVISIONAL mappings can be confirmed by eye in minutes.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import taxonomy as tx
from .common import default_jobs, derived_out, load_unified, write_csv, write_json

PALETTE = [(230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (145, 30, 180),
           (70, 240, 240), (240, 50, 230), (210, 245, 60), (250, 190, 212), (0, 128, 128), (220, 190, 255),
           (170, 110, 40), (255, 250, 200), (128, 0, 0), (170, 255, 195)]


def _color(key):
    return PALETTE[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(PALETTE)]


def _draw(draw, a, color, width=2, label=True, font=None):
    pts = a["exterior"] or a.get("raw_geometry")
    if a["geometry_type"] == "bbox" and a["bbox_xyxy_px"]:
        draw.rectangle(a["bbox_xyxy_px"], outline=color, width=width)
        anchor = a["bbox_xyxy_px"][:2]
    elif pts and len(pts) >= 2:
        draw.line([tuple(p) for p in pts] + [tuple(pts[0])], fill=color, width=width)
        anchor = pts[0]
    else:
        return
    if label:
        draw.text((anchor[0] + 2, anchor[1] + 2), str(a["native_class"]), fill=color, font=font)


def overlay_job(job):
    path, dst, anns, maxside = job
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default()
    w = max(2, round(max(im.size) / 400))
    for a in anns:
        bad = a["qc_status"] != "VALID"
        _draw(d, a, (255, 0, 0) if bad else _color(a["group_class"] or "?"), w + (2 if bad else 0), True, font)
    s = min(1.0, maxside / max(im.size))
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.Resampling.LANCZOS)
    im.save(dst, quality=88)
    return str(dst)


def crop_job(job):
    path, dst, a, size = job
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    _draw(d, a, (255, 0, 0), max(2, round(max(im.size) / 300)), False)
    bx = a["bbox_xyxy_px"] or [0, 0, im.width, im.height]
    mx, my = (bx[2] - bx[0]) * 0.25 + 10, (bx[3] - bx[1]) * 0.25 + 10
    box = (max(0, bx[0] - mx), max(0, bx[1] - my), min(im.width, bx[2] + mx), min(im.height, bx[3] + my))
    c = im.crop(tuple(map(int, box)))
    s = size / max(c.size)
    c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.Resampling.LANCZOS)
    c.save(dst, quality=88)
    return str(dst)


def _pick(items, k, seed):
    return sorted(items, key=lambda x: hashlib.md5(f"{seed}|{x[0]}".encode()).hexdigest())[:k]


def run(unified, out=None, jobs=None, per_class=2, review_k=6, seed=7, maxside=1100):
    jobs = jobs or default_jobs()
    unified = Path(unified)
    images, anns = load_unified(unified)
    out = derived_out(unified, "qc", out)
    (out / "overlays").mkdir()
    (out / "review").mkdir()
    img = {i["image_id"]: i for i in images}
    by_img = defaultdict(list)
    for a in anns:
        by_img[a["image_id"]].append(a)

    # (a) stratified overlays + (b) quarantined
    chosen = {}
    cls_images = defaultdict(list)
    for a in anns:
        if a["qc_status"] == "VALID":
            cls_images[(a["source"], a["task"], a["group_class"])].append((a["image_id"], a))
    for key, items in sorted(cls_images.items()):
        for image_id, _ in _pick({i[0]: i for i in items}.values(), per_class, seed):
            chosen[(image_id, key[1])] = f"{key[0]}_{key[1]}_{key[2]}"
    jobs_ov = []
    for (image_id, task), tag in sorted(chosen.items()):
        sel = [a for a in by_img[image_id] if a["task"] == task]
        jobs_ov.append((str(unified / img[image_id]["file"]),
                        out / "overlays" / f"{tag}__{image_id}.jpg", sel, maxside))
    for image_id in sorted({a["image_id"] for a in anns if a["qc_status"] != "VALID"}):
        jobs_ov.append((str(unified / img[image_id]["file"]), out / "overlays" / f"QUARANTINE__{image_id}.jpg",
                        by_img[image_id], maxside))

    # (c) taxonomy review sheet
    rows, jobs_cr = [], []
    for r in tx.ROWS:
        if r["status"] == "RESOLVED":
            continue
        cand = [(a["ann_id"], a) for a in anns if a["qc_status"] == "VALID" and a["source"] == r["source"]
                and a["task"] == r["task"] and a["native_class"] == r["native_class"]
                and a["area_fraction"] and a["area_fraction"] > 0.002]
        crops = []
        for ann_id, a in _pick(cand, review_k, seed):
            dst = out / "review" / f"{ann_id}.jpg"
            jobs_cr.append((str(unified / img[a["image_id"]]["file"]), dst, a, 320))
            crops.append(f"review/{dst.name}")
        rows.append(dict(r, crops=crops))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(overlay_job, jobs_ov, chunksize=4))
        list(pool.map(crop_job, jobs_cr, chunksize=4))

    h = ["<html><meta charset='utf-8'><title>Taxonomy review</title><body style='font-family:sans-serif'>",
         "<h1>SmartClaim taxonomy-v1: PROVISIONAL / EXTENSION mappings</h1>",
         "<p>Check that the red outline matches the proposed canonical class. "
         "Fill <code>taxonomy_signoff.csv</code> (ACCEPT or CHANGE:&lt;CLASS&gt;).</p>"]
    for r in rows:
        h.append(f"<h3>{html.escape(r['source'])} / {html.escape(r['task'])} / <b>{html.escape(r['native_class'])}</b>"
                 f" &rarr; {html.escape(r['canonical_class'])} (group {html.escape(r['group_class'])})"
                 f" [{r['status']}{'' if r['joint_training'] else ', excluded from joint training'}]</h3>"
                 f"<p>{html.escape(r['note'])}</p>")
        h += [f"<img src='{c}' style='margin:2px'>" for c in r["crops"]]
    h.append("</body></html>")
    (out / "review_sheet.html").write_text("\n".join(h), encoding="utf-8")
    write_csv(out / "taxonomy_signoff.csv",
              [dict(source=r["source"], task=r["task"], native_class=r["native_class"],
                    proposed=r["canonical_class"], status=r["status"], decision="", reviewer_note="")
               for r in rows],
              ["source", "task", "native_class", "proposed", "status", "decision", "reviewer_note"])
    rep = dict(overlays=len(jobs_ov), review_crops=len(jobs_cr), review_rows=len(rows),
               quarantined_overlays=len({a["image_id"] for a in anns if a["qc_status"] != "VALID"}),
               open=str(out / "review_sheet.html"))
    write_json(out / "qc_report.json", rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=default_jobs())
    ap.add_argument("--per-class", type=int, default=2)
    ap.add_argument("--review-k", type=int, default=6)
    a = ap.parse_args()
    print(json.dumps(run(a.unified, a.out, a.jobs, a.per_class, a.review_k), indent=2))


if __name__ == "__main__":
    main()
