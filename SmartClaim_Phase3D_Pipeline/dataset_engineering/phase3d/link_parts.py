"""Phase 3D step 2a: link every damage instance to the vehicle part(s) it overlaps.

Only images carrying BOTH valid part and valid damage annotations are linkable
(441 HITL merged pairs + 245 SYNDCAR images). Result feeds the temporal engine
(damage -> part_id) and is evidence, not ground truth: overlap fractions are reported.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .common import default_jobs, derived_out, load_unified, write_json, write_jsonl

LINK_MIN = 0.5


def _mask(inst, W, H, s):
    w, h = max(1, round(W * s)), max(1, round(H * s))
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    if inst["geometry_type"] == "bbox":
        x0, y0, x1, y1 = inst["bbox_xyxy_px"]
        d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], fill=1)
    else:
        d.polygon([(x * s, y * s) for x, y in inst["exterior"]], fill=1)
        for hole in inst["interior"]:
            d.polygon([(x * s, y * s) for x, y in hole], fill=0)
    return np.asarray(im, dtype=bool)


def link_image(args):
    image_id, W, H, parts, damages = args
    s = min(1.0, 512.0 / max(W, H))
    pm = [(p, _mask(p, W, H, s)) for p in parts]
    out = []
    for d in damages:
        dm = _mask(d, W, H, s)
        area = int(dm.sum())
        cands = []
        if area:
            for p, m in pm:
                inter = int((dm & m).sum())
                if inter:
                    cands.append(dict(part_ann_id=p["ann_id"], canonical_class=p["canonical_class"],
                                      group_class=p["group_class"], overlap_fraction=round(inter / area, 4)))
        cands.sort(key=lambda c: -c["overlap_fraction"])
        best = cands[0]["overlap_fraction"] if cands else 0.0
        status = ("TOO_SMALL_TO_LINK" if not area else "LINKED" if best >= LINK_MIN
                  else "PARTIAL_OVERLAP" if cands else "NO_PART_OVERLAP")
        out.append(dict(damage_ann_id=d["ann_id"], image_id=image_id, damage_group=d["group_class"],
                        status=status, primary_part=cands[0] if status == "LINKED" else None,
                        candidates=cands[:4]))
    return out


def run(unified, out=None, jobs=None):
    jobs = jobs or default_jobs()
    images, anns = load_unified(unified)
    out = derived_out(unified, "links", out)
    by = defaultdict(lambda: dict(part=[], damage=[]))
    for a in anns:
        if a["qc_status"] == "VALID" and a["task"] in ("part", "damage"):
            by[a["image_id"]][a["task"]].append(a)
    work = [(im["image_id"], im["width"], im["height"], by[im["image_id"]]["part"], by[im["image_id"]]["damage"])
            for im in images if by[im["image_id"]]["part"] and by[im["image_id"]]["damage"]]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        links = [l for res in pool.map(link_image, work, chunksize=8) for l in res]
    links.sort(key=lambda l: l["damage_ann_id"])
    write_jsonl(out / "damage_part_links.jsonl", links)
    src = {im["image_id"]: im["source"] for im in images}
    rep = dict(linkable_images=len(work), damage_instances_linked_or_checked=len(links),
               status_counts=dict(Counter(l["status"] for l in links)),
               status_by_source={s: dict(Counter(l["status"] for l in links if src[l["image_id"]] == s))
                                 for s in sorted(set(src.values()))},
               primary_part_group_counts=dict(Counter(l["primary_part"]["group_class"]
                                                      for l in links if l["primary_part"])),
               link_min_overlap=LINK_MIN,
               note="Evidence only: derived from annotation overlap, not independently verified.")
    write_json(out / "links_report.json", rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=default_jobs())
    a = ap.parse_args()
    print(json.dumps(run(a.unified, a.out, a.jobs), indent=2))


if __name__ == "__main__":
    main()
