"""One command for Phase 3D, with the independent stages running in parallel.

  normalize  ->  [ link_parts | splits | qc_visual ] (parallel)  ->  validate  ->  [export parts | export damage]

Each stage is its own process with its own log in <out>/derived/logs/.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

PKG = "dataset_engineering.phase3d"


def _spawn(mod, args, log, label=None):
    f = open(log, "w", encoding="utf-8")
    p = subprocess.Popen([sys.executable, "-m", f"{PKG}.{mod}", *args], stdout=f, stderr=subprocess.STDOUT)
    return label or mod, p, f, time.time()


def _wait(procs):
    res = {}
    for mod, p, f, t0 in procs:
        rc = p.wait()
        f.close()
        res[mod] = dict(return_code=rc, seconds=round(time.time() - t0, 1))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hitl-root", required=True)
    ap.add_argument("--hitl-audit", required=True)
    ap.add_argument("--syndcar-root", required=True)
    ap.add_argument("--syndcar-audit", required=True)
    ap.add_argument("--out", required=True, help="unified dataset directory (must not exist)")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 4) - 1))
    ap.add_argument("--images", choices=["copy", "hardlink"], default="copy")
    ap.add_argument("--verify-raw-hashes", action="store_true")
    ap.add_argument("--deep-validate", action="store_true")
    ap.add_argument("--empty-yolo-as-negative", action="store_true")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    report, t0 = {}, time.time()
    sub_jobs = str(max(1, a.jobs // 3))

    cmd = ["--hitl-root", a.hitl_root, "--hitl-audit", a.hitl_audit, "--syndcar-root", a.syndcar_root,
           "--syndcar-audit", a.syndcar_audit, "--out", str(out), "--jobs", str(a.jobs), "--images", a.images]
    if a.verify_raw_hashes:
        cmd.append("--verify-raw-hashes")
    if a.empty_yolo_as_negative:
        cmd.append("--empty-yolo-as-negative")
    r = subprocess.run([sys.executable, "-m", f"{PKG}.normalize", *cmd])
    report["normalize"] = dict(return_code=r.returncode)
    if r.returncode:
        print("normalize FAILED; stopping.")
        sys.exit(r.returncode)
    logs = out / "derived" / "logs"
    logs.mkdir(parents=True, exist_ok=True)

    par = [_spawn("link_parts", ["--unified", str(out), "--jobs", sub_jobs], logs / "link_parts.log"),
           _spawn("splits", ["--unified", str(out), "--jobs", sub_jobs], logs / "splits.log"),
           _spawn("qc_visual", ["--unified", str(out), "--jobs", sub_jobs], logs / "qc_visual.log")]
    report.update(_wait(par))
    vargs = ["--unified", str(out), "--jobs", str(a.jobs)] + (["--deep"] if a.deep_validate else [])
    report.update(_wait([_spawn("validate", vargs, logs / "validate.log")]))
    if not a.no_export and report["splits"]["return_code"] == 0:
        u = ["--unified", str(out)]
        ex = [_spawn("export_yolo", u + ["--task", "part"], logs / "export_parts.log", "export_parts_seg"),
              _spawn("export_yolo", u + ["--task", "damage", "--mode", "det"],
                     logs / "export_damage_det.log", "export_damage_det"),
              _spawn("export_yolo", u + ["--task", "damage", "--mode", "seg", "--sources", "hitl"],
                     logs / "export_damage_seg.log", "export_damage_seg_hitl")]
        report.update(_wait(ex))
    report["total_seconds"] = round(time.time() - t0, 1)
    failed = [k for k, v in report.items() if isinstance(v, dict) and v.get("return_code")]
    report["overall"] = "COMPLETED" if not failed else f"FAILED: {failed}"
    (out / "derived" / "phase3d_run_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
