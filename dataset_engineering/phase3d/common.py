"""Shared helpers for Phase 3D. Raw external data is never written to."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import shutil
from pathlib import Path

SCHEMA_VERSION = "unified-0.1"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def code_digest():
    """Digest of the phase3d source files, stored in the manifest for reproducibility."""
    here = Path(__file__).parent
    return {p.name: sha256_file(p) for p in sorted(here.glob("*.py"))}


def poly_area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(points, list(points[1:]) + [points[0]]))) / 2.0


def bbox_of(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return [min(xs), min(ys), max(xs), max(ys)]


def rnd(v, n=2):
    return round(float(v), n)


def materialize(src, dst, mode):
    """copy | hardlink (falls back to copy across volumes). Never touches src."""
    dst = Path(dst)
    if dst.exists():
        return
    if mode == "hardlink":
        try:
            os.link(src, dst)
            return
        except OSError:
            pass
    shutil.copy2(src, dst)


def default_jobs():
    return max(1, (os.cpu_count() or 2) - 1)


def derived_out(unified, name, out=None):
    """Derived artefacts live in <unified>/derived/<name>; never overwritten."""
    d = Path(out) if out else Path(unified) / "derived" / name
    if d.exists():
        raise FileExistsError(f"{d} exists; use a new --out path (outputs are never overwritten)")
    d.mkdir(parents=True)
    return d


def load_unified(unified):
    u = Path(unified)
    return read_jsonl(u / "images.jsonl"), read_jsonl(u / "annotations.jsonl")
