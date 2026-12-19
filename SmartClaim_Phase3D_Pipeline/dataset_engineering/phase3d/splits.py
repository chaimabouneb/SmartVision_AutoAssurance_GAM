"""Phase 3D step 2b: PROVISIONAL grouped train/val/test assignment.

No verified vehicle/template lineage exists (Phase 3C blocker), so the grouping unit is a
documented PROXY, never claimed leakage-proof:
  1. exact duplicates (same SHA-256)                       -> one group (HITL part/damage pairs)
  2. near duplicates (64-bit dHash Hamming <= threshold)   -> one group (also across sources)
  3. SYNDCAR capture sessions: same ID<n> prefix and capture-time gap <= 10 min  -> one group
Groups are assigned whole, deterministically, per source, to approach the target ratios.
The output is flagged PROVISIONAL and never frozen: do NOT report final test metrics on it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

from .common import default_jobs, derived_out, load_unified, write_csv, write_json

_POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)
_SESSION = re.compile(r"^(ID\d+)_(\d{8})_(\d{6})")


def dhash(path):
    with Image.open(path) as im:
        g = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int.from_bytes(np.packbits(bits).tobytes(), "big")


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def near_pairs(hashes, thr, block=256):
    H = np.array(hashes, dtype=np.uint64)
    n = len(H)
    pairs = []
    for s in range(0, n, block):
        x = H[s:s + block, None] ^ H[None, :]
        b = x.shape[0]
        pc = _POP[np.ascontiguousarray(x).view(np.uint8).reshape(b, n, 8)].sum(axis=2)
        ii, jj = np.nonzero(pc <= thr)
        pairs += [(s + i, j) for i, j in zip(ii, jj) if j > s + i]
    return pairs


def assign(groups, ratios, seed):
    """groups: {gid: size}. Deterministic greedy fill toward target counts."""
    total = sum(groups.values())
    names = ["train", "val", "test"]
    target = {n: r * total for n, r in zip(names, ratios)}
    cur = {n: 0 for n in names}
    out = {}
    order = sorted(groups, key=lambda g: (-groups[g], hashlib.md5(f"{seed}|{g}".encode()).hexdigest()))
    for g in order:
        n = max(names, key=lambda k: (target[k] - cur[k], -names.index(k)))
        out[g] = n
        cur[n] += groups[g]
    return out


def run(unified, out=None, jobs=None, ratios=(0.70, 0.15, 0.15), seed=20261219, hamming=5,
        session_gap_s=600, min_class_instances=10):
    jobs = jobs or default_jobs()
    unified = Path(unified)
    images, anns = load_unified(unified)
    out = derived_out(unified, "splits", out)
    n = len(images)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        hashes = list(pool.map(dhash, [unified / im["file"] for im in images], chunksize=16))
    dsu = DSU(n)
    basis = defaultdict(set)
    by_sha = defaultdict(list)
    for i, im in enumerate(images):
        by_sha[im["sha256"]].append(i)
    for idxs in by_sha.values():
        for j in idxs[1:]:
            dsu.union(idxs[0], j)
    n_near = 0
    for i, j in near_pairs(hashes, hamming):
        if dsu.find(i) != dsu.find(j):
            n_near += 1
        dsu.union(i, j)
        basis[i].add("NEAR_DUPLICATE")
        basis[j].add("NEAR_DUPLICATE")
    sessions = defaultdict(list)
    for i, im in enumerate(images):
        if im["source"] != "syndcar":
            continue
        m = _SESSION.match(Path(im["source_paths"][0]["path"]).name)
        if m:
            dt = datetime.strptime(m.group(2) + m.group(3), "%Y%m%d%H%M%S")
            sessions[m.group(1)].append((dt, i))
    n_sessions = 0
    for sid, items in sessions.items():
        items.sort()
        n_sessions += 1
        for (t0, i0), (t1, i1) in zip(items, items[1:]):
            if (t1 - t0).total_seconds() > session_gap_s:
                n_sessions += 1
            else:
                dsu.union(i0, i1)
                basis[i1].add("SYNDCAR_SESSION")
                basis[i0].add("SYNDCAR_SESSION")

    members = defaultdict(list)
    for i in range(n):
        members[dsu.find(i)].append(i)
    gid_of = {root: f"grp-{k:05d}" for k, root in enumerate(sorted(members, key=lambda r: images[min(members[r])]["image_id"]))}

    split_of_image, rows = {}, []
    for source in sorted({im["source"] for im in images}):
        g_sizes = {gid_of[r]: len(m) for r, m in members.items() if images[m[0]]["source"] == source}
        # a group may mix sources only via cross-source near duplicates: keep it in the first source's pool
        sp = assign(g_sizes, ratios, f"{seed}|{source}")
        for r, m in members.items():
            gid = gid_of[r]
            if gid in sp:
                for i in m:
                    split_of_image[i] = sp[gid]
    for i, im in enumerate(images):
        r = dsu.find(i)
        rows.append(dict(image_id=im["image_id"], source=im["source"], group_id=gid_of[r],
                         group_size=len(members[r]), split=split_of_image[i],
                         group_basis="|".join(sorted(basis[i])) or "EXACT_OR_SINGLETON"))
    write_csv(out / "split_assignments.csv", rows,
              ["image_id", "source", "group_id", "group_size", "split", "group_basis"])

    split_by_img = {r["image_id"]: r["split"] for r in rows}
    group_by_img = {r["image_id"]: r["group_id"] for r in rows}
    img_by_id = {im["image_id"]: im for im in images}
    per = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        per[r["split"]]["images"][r["source"]] += 1
    for a in anns:
        if a["qc_status"] == "VALID":
            per[split_by_img[a["image_id"]]]["instances"][f"{a['source']}:{a['task']}:{a['group_class']}"] += 1
    leaks = [g for g in set(group_by_img.values())
             if len({split_by_img[i] for i, gg in group_by_img.items() if gg == g}) > 1]
    sha_leaks = [s for s, idxs in by_sha.items() if len({split_of_image[i] for i in idxs}) > 1]
    warnings = []
    all_classes = {k for s in per.values() for k in s["instances"]}
    for sp in ("val", "test"):
        for k in sorted(all_classes):
            c = per[sp]["instances"].get(k, 0)
            if c < min_class_instances:
                warnings.append(f"{sp}: {k} has only {c} instances (<{min_class_instances})")
    sizes = sorted((len(m) for m in members.values()), reverse=True)
    if sizes and sizes[0] > 0.05 * n:
        warnings.append(f"largest group has {sizes[0]} images (>5% of dataset): check hash threshold")
    rep = dict(status="PROVISIONAL_PROXY_GROUPS_NOT_FROZEN", frozen_test=False,
               claim="Exact duplicates and near duplicates are kept together; vehicle/template "
                     "leakage is NOT excluded (no verified lineage).",
               seed=seed, ratios=list(ratios), dhash_hamming_threshold=hamming,
               syndcar_session_gap_s=session_gap_s, images=n, groups=len(members),
               near_duplicate_merges=n_near, syndcar_sessions=n_sessions,
               largest_groups=sizes[:5], group_leaks=len(leaks), sha256_leaks=len(sha_leaks),
               split_counts={k: {kk: dict(vv) for kk, vv in v.items()} for k, v in per.items()},
               warnings=warnings)
    write_json(out / "split_report.json", rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=default_jobs())
    ap.add_argument("--ratios", default="0.70,0.15,0.15")
    ap.add_argument("--seed", type=int, default=20261219)
    ap.add_argument("--hamming", type=int, default=5)
    a = ap.parse_args()
    r = run(a.unified, a.out, a.jobs, tuple(map(float, a.ratios.split(","))), a.seed, a.hamming)
    print(json.dumps({k: v for k, v in r.items() if k != "split_counts"}, indent=2))


if __name__ == "__main__":
    main()
