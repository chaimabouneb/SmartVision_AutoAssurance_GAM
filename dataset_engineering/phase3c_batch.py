"""
Phase 3C batch analysis for SmartClaim external datasets.

Run from the AutoClaim_AI project root:
python -m dataset_engineering.phase3c_batch `
  --hitl-root data/external/hitl-v1 `
  --hitl-audit data/audits/hitl-v2 `
  --syndcar-root data/external/syndcar-v1 `
  --syndcar-audit data/audits/syndcar-v2 `
  --out data/audits/phase3c-batch-v1

Read-only: never changes files under data/external/.
Reuses existing audit outputs; does not repeat expensive source hashing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import combinations
from pathlib import Path


DAMAGE_MAP = {
    "broken-part": ("broken_part", "direct"),
    "corrosion": ("corrosion", "direct"),
    "cracked": ("crack", "direct"),
    "cracks": ("crack", "direct"),
    "dent": ("dent", "direct"),
    "flaking": ("paint_flaking", "direct"),
    "missing-part": ("missing_part", "direct"),
    "paint-chip": ("paint_chip", "direct"),
    "scratch": ("scratch", "direct"),
    "scratches": ("scratch", "direct"),
    "broken-glass": ("broken_glass", "direct"),
    "broken-lights": ("broken_light", "direct"),
}

PART_MAP = {
    "back-bumper": ("rear_bumper", "direct"),
    "rear-panel": ("rear_body_panel", "candidate"),
    "back-door": ("rear_door", "direct"),
    "right-door": ("right_door", "direct"),
    "left-door": ("left_door", "direct"),
    "back-wheel": ("rear_wheel", "direct"),
    "right-rear-wheel": ("right_rear_wheel", "direct"),
    "left-rear-wheel": ("left_rear_wheel", "direct"),
    "front-wheel": ("front_wheel", "direct"),
    "right-front-wheel": ("right_front_wheel", "direct"),
    "left-front-wheel": ("left_front_wheel", "direct"),
    "back-window": ("rear_side_window", "candidate"),
    "front-window": ("front_side_window", "candidate"),
    "front-windshield": ("windshield", "direct"),
    "back-windshield": ("rear_windshield", "direct"),
    "front-bumper": ("front_bumper", "direct"),
    "front-panel": ("front_body_panel", "candidate"),
    "headlight": ("headlight", "direct"),
    "front-lights": ("front_lighting_assembly", "candidate"),
    "rear-lights": ("rear_lighting_assembly", "candidate"),
    "tail-light": ("tail_light", "direct"),
    "hood": ("hood", "direct"),
    "trunk": ("trunk_lid", "candidate"),
    "license-plate": ("license_plate", "direct"),
    "mirror": ("side_mirror", "candidate"),
    "left-mirror": ("left_side_mirror", "direct"),
    "right-mirror": ("right_side_mirror", "direct"),
    "roof": ("roof", "direct"),
    "grille": ("grille", "direct"),
    "rocker-panel": ("rocker_panel", "direct"),
    "left-rocker-panel": ("left_rocker_panel", "direct"),
    "right-rocker-panel": ("right_rocker_panel", "direct"),
    "quarter-panel": ("quarter_panel", "candidate"),
    "left-front-quarter-panel": ("left_front_quarter_panel", "direct"),
    "right-front-quarter-panel": ("right_front_quarter_panel", "direct"),
    "left-rear-quarter-panel": ("left_rear_quarter_panel", "direct"),
    "right-rear-quarter-panel": ("right_rear_quarter_panel", "direct"),
    "fender": ("fender", "candidate"),
    "windshield": ("windshield", "direct"),
    "left-front-side-window": ("left_front_side_window", "direct"),
    "right-front-side-window": ("right_front_side_window", "direct"),
    "left-rear-side-window": ("left_rear_side_window", "direct"),
    "right-rear-side-window": ("right_rear_side_window", "direct"),
    "left-side-window": ("left_side_window", "direct"),
    "right-side-window": ("right_side_window", "direct"),
    "front-door": ("front_door", "direct"),
    "rear-windshield": ("rear_windshield", "direct"),
}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def slug(value: str) -> str:
    value = value.strip().lower().replace("_", "-").replace(" ", "-")
    return re.sub(r"-+", "-", value)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def raw_path(root: Path, relative: str) -> Path:
    """Audit paths are relative to intake/raw, not intake itself."""
    return (root / "raw" / Path(relative)).resolve()


def annotation_for_image(image: Path) -> Path | None:
    parts = list(image.parts)
    try:
        idx = parts.index("img")
    except ValueError:
        return None
    parts[idx] = "ann"
    return Path(*parts).with_name(image.name + ".json")


def annotation_info(path: Path | None):
    if path is None or not path.is_file():
        return {
            "exists": False, "task": "missing", "classes": [],
            "count": 0, "signature": None, "error": "ANNOTATION_NOT_FOUND",
        }
    try:
        obj = read_json(path)
        objects = obj.get("objects", [])
        classes = sorted({
            str(item.get("classTitle", ""))
            for item in objects if item.get("classTitle")
        })
        normalized = {slug(x) for x in classes}
        damage = {slug(x) for x in DAMAGE_MAP}
        parts = {slug(x) for x in PART_MAP}
        has_damage = bool(normalized & damage)
        has_part = bool(normalized & parts)
        if has_damage and has_part:
            task = "mixed"
        elif has_damage:
            task = "damage"
        elif has_part:
            task = "part"
        else:
            task = "unknown"

        # Sort objects so harmless annotation ordering differences do not
        # produce a false "different" result.
        stable = []
        for item in objects:
            stable.append({
                "classTitle": item.get("classTitle"),
                "geometryType": item.get("geometryType"),
                "points": item.get("points"),
            })
        stable.sort(key=lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False))
        signature = json.dumps(stable, sort_keys=True, ensure_ascii=False)
        return {
            "exists": True, "task": task, "classes": classes,
            "count": len(objects), "signature": signature, "error": "",
        }
    except Exception as exc:
        return {
            "exists": True, "task": "error", "classes": [],
            "count": 0, "signature": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


def validate_audit(root: Path, audit: Path, expected_source: str):
    summary_path = audit / "summary.json"
    images_path = audit / "images.csv"
    issues_path = audit / "issues.csv"
    missing = [str(p) for p in (summary_path, images_path, issues_path) if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing audit artifacts: " + ", ".join(missing))

    summary = read_json(summary_path)
    if summary.get("source_id") != expected_source:
        raise ValueError(
            f"{audit}: expected source_id={expected_source}, "
            f"got {summary.get('source_id')}"
        )

    images = read_csv(images_path)
    issues = read_csv(issues_path)
    if len(images) != summary.get("readable_images"):
        raise ValueError(
            f"{audit}: images.csv rows ({len(images)}) != "
            f"summary readable_images ({summary.get('readable_images')})"
        )

    return {
        "source_id": expected_source,
        "status": summary.get("status"),
        "image_rows": len(images),
        "issue_rows": len(issues),
        "issue_counts": summary.get("issue_counts", {}),
        "task_image_counts": summary.get("task_image_counts", {}),
        "class_count_rows": len(read_csv(audit / "classes.csv"))
            if (audit / "classes.csv").exists() else None,
        "audit_consistent": True,
    }


def reconcile_hitl(root: Path, audit: Path, out: Path):
    duplicate_file = audit / "duplicates.json"
    groups = read_json(duplicate_file)
    image_rows = read_csv(audit / "images.csv")
    metadata = {row["path"]: row for row in image_rows}

    rows = []
    for group_no, group in enumerate(groups, 1):
        for pair_no, (rel_a, rel_b) in enumerate(combinations(group, 2), 1):
            path_a = raw_path(root, rel_a)
            path_b = raw_path(root, rel_b)
            ann_a_path = annotation_for_image(path_a)
            ann_b_path = annotation_for_image(path_b)
            ann_a = annotation_info(ann_a_path)
            ann_b = annotation_info(ann_b_path)

            meta_a = metadata.get(rel_a, {})
            meta_b = metadata.get(rel_b, {})
            actual_hash_a = sha256(path_a) if path_a.is_file() else ""
            actual_hash_b = sha256(path_b) if path_b.is_file() else ""
            expected_hash_a = meta_a.get("sha256", "")
            expected_hash_b = meta_b.get("sha256", "")

            hashes_match = bool(
                actual_hash_a and actual_hash_b
                and actual_hash_a == actual_hash_b
            )
            audit_hashes_match = bool(
                expected_hash_a and expected_hash_b
                and expected_hash_a == expected_hash_b
            )
            if not path_a.is_file() or not path_b.is_file():
                relationship = "IMAGE_MISSING_OR_PATH_ERROR"
            elif not ann_a["exists"] or not ann_b["exists"]:
                relationship = "ANNOTATION_MISSING"
            elif ann_a["error"] or ann_b["error"]:
                relationship = "ANNOTATION_READ_ERROR"
            elif ann_a["signature"] == ann_b["signature"]:
                relationship = "IDENTICAL_ANNOTATIONS"
            elif {ann_a["task"], ann_b["task"]} == {"damage", "part"}:
                relationship = "COMPLEMENTARY_TASKS_CANDIDATE"
            elif ann_a["task"] == ann_b["task"]:
                relationship = "SAME_TASK_DIFFERENT_ANNOTATIONS"
            else:
                relationship = "TASK_CLASSIFICATION_REVIEW"

            rows.append({
                "group_id": group_no,
                "pair_id": f"G{group_no:03d}_P{pair_no:02d}",
                "image_a": rel_a,
                "image_b": rel_b,
                "image_a_exists": path_a.is_file(),
                "image_b_exists": path_b.is_file(),
                "actual_sha256_equal": hashes_match,
                "audit_sha256_equal": audit_hashes_match,
                "audit_hash_a_matches_actual": bool(
                    expected_hash_a and actual_hash_a == expected_hash_a
                ),
                "audit_hash_b_matches_actual": bool(
                    expected_hash_b and actual_hash_b == expected_hash_b
                ),
                "dimensions_a": f'{meta_a.get("width", "")}x{meta_a.get("height", "")}',
                "dimensions_b": f'{meta_b.get("width", "")}x{meta_b.get("height", "")}',
                "task_a": ann_a["task"],
                "task_b": ann_b["task"],
                "classes_a": " | ".join(ann_a["classes"]),
                "classes_b": " | ".join(ann_b["classes"]),
                "instances_a": ann_a["count"],
                "instances_b": ann_b["count"],
                "annotations_identical": (
                    ann_a["signature"] is not None
                    and ann_a["signature"] == ann_b["signature"]
                ),
                "relationship": relationship,
                "annotation_error_a": ann_a["error"],
                "annotation_error_b": ann_b["error"],
            })

    output = out / "hitl_duplicate_reconciliation.csv"
    write_csv(output, rows)
    counts = {}
    for row in rows:
        key = row["relationship"]
        counts[key] = counts.get(key, 0) + 1

    return {
        "duplicate_groups": len(groups),
        "pairs_examined": len(rows),
        "relationship_counts": counts,
        "actual_hash_mismatches": sum(
            not row["actual_sha256_equal"] for row in rows
        ),
        "missing_images": sum(
            not row["image_a_exists"] or not row["image_b_exists"]
            for row in rows
        ),
        "report": str(output),
    }


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def taxonomy_proposal(hitl_audit: Path, syndcar_audit: Path, out: Path):
    rows = []
    for source, audit in (("hitl", hitl_audit), ("syndcar", syndcar_audit)):
        for item in read_csv(audit / "classes.csv"):
            task = item["task"]
            native = item["native_class"]
            key = slug(native)
            mapping = DAMAGE_MAP.get(key) if task == "damage" else PART_MAP.get(key)
            if mapping:
                canonical, confidence = mapping
                status = "PROPOSED_DIRECT" if confidence == "direct" else "PROPOSED_REVIEW"
            else:
                canonical = ""
                status = "UNMAPPED_REVIEW_REQUIRED"
            rows.append({
                "source": source,
                "task": task,
                "native_class": native,
                "geometry": item["geometry"],
                "instances": item["instances"],
                "canonical_candidate": canonical,
                "mapping_status": status,
            })

    output = out / "taxonomy_mapping_proposal.csv"
    write_csv(output, rows)
    return {
        "native_class_rows": len(rows),
        "direct_proposals": sum(r["mapping_status"] == "PROPOSED_DIRECT" for r in rows),
        "review_proposals": sum(r["mapping_status"] == "PROPOSED_REVIEW" for r in rows),
        "unmapped": sum(r["mapping_status"] == "UNMAPPED_REVIEW_REQUIRED" for r in rows),
        "report": str(output),
        "note": "Proposals only; no native labels are changed or discarded.",
    }


def split_feasibility(hitl_root: Path, hitl_audit: Path,
                      syndcar_root: Path, syndcar_audit: Path, out: Path):
    results = {}
    for source, root, audit in (
        ("hitl", hitl_root, hitl_audit),
        ("syndcar", syndcar_root, syndcar_audit),
    ):
        images = read_csv(audit / "images.csv")
        groups = read_json(audit / "duplicates.json")
        duplicate_members = {p for group in groups for p in group}
        tasks = {}
        for row in images:
            for task in filter(None, row.get("tasks", "").split(";")):
                tasks[task] = tasks.get(task, 0) + 1

        results[source] = {
            "readable_images": len(images),
            "duplicate_groups": len(groups),
            "images_in_duplicate_groups": len(duplicate_members),
            "task_image_counts": tasks,
            "duplicate_group_leakage_can_be_prevented": True,
            "vehicle_or_template_lineage_available": False,
            "train_val_test_split_ready": False,
            "blocker": (
                "No verified vehicle/template lineage identifiers. "
                "Grouping exact duplicates alone does not prevent visual "
                "or synthetic-template leakage."
            ),
        }

    report = {
        "sources": results,
        "decision": "DO_NOT_CREATE_TRAIN_VAL_TEST_SPLITS_YET",
        "next_requirement": (
            "Obtain vehicle/template/source lineage IDs or document a "
            "defensible group definition before splitting."
        ),
    }
    path = out / "split_feasibility.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"report": str(path), **report}


def run_tests(project_root: Path):
    test_dir = project_root / "tests" / "dataset"
    if not test_dir.is_dir():
        return {"status": "SKIPPED", "reason": "tests/dataset not found"}
    command = [
        sys.executable, "-m", "unittest", "discover",
        "-s", str(test_dir), "-v",
    ]
    completed = subprocess.run(
        command, cwd=project_root, capture_output=True, text=True
    )
    return {
        "status": "PASSED" if completed.returncode == 0 else "FAILED",
        "return_code": completed.returncode,
        "stdout": completed.stdout[-12000:],
        "stderr": completed.stderr[-12000:],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hitl-root", type=Path, required=True)
    parser.add_argument("--hitl-audit", type=Path, required=True)
    parser.add_argument("--syndcar-root", type=Path, required=True)
    parser.add_argument("--syndcar-audit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()

    project_root = Path.cwd().resolve()
    out = args.out.resolve()
    if out.exists():
        raise FileExistsError(
            f"Output already exists: {out}. Choose a new --out path."
        )
    out.mkdir(parents=True)

    jobs = {
        "hitl_audit_validation": lambda: validate_audit(
            args.hitl_root, args.hitl_audit, "hitl"
        ),
        "syndcar_audit_validation": lambda: validate_audit(
            args.syndcar_root, args.syndcar_audit, "syndcar"
        ),
        "hitl_duplicate_reconciliation": lambda: reconcile_hitl(
            args.hitl_root, args.hitl_audit, out
        ),
        "taxonomy_proposal": lambda: taxonomy_proposal(
            args.hitl_audit, args.syndcar_audit, out
        ),
        "split_feasibility": lambda: split_feasibility(
            args.hitl_root, args.hitl_audit,
            args.syndcar_root, args.syndcar_audit, out
        ),
    }
    if not args.skip_tests:
        jobs["dataset_regression_tests"] = lambda: run_tests(project_root)

    results = {}
    errors = {}
    with ThreadPoolExecutor(max_workers=min(6, len(jobs))) as pool:
        futures = {pool.submit(fn): name for name, fn in jobs.items()}
        for future in as_completed(futures):
            name = futures[future]
            try:
                results[name] = future.result()
            except Exception as exc:
                errors[name] = f"{type(exc).__name__}: {exc}"

    report = {
        "phase": "3C",
        "mode": "READ_ONLY_BATCH_ANALYSIS",
        "raw_external_data_modified": False,
        "parallel_jobs": list(jobs),
        "results": results,
        "errors": errors,
        "overall_status": "COMPLETED_WITH_ERRORS" if errors else "COMPLETED",
    }
    (out / "phase3c_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    lines = [
        "# SmartClaim Phase 3C Batch Report",
        "",
        f"**Overall status:** {report['overall_status']}",
        "",
        "**Raw external data modified:** No",
        "",
        "## Results",
        "",
    ]
    for name, value in results.items():
        lines.append(f"### {name}")
        lines.append("")
        if isinstance(value, dict):
            for key, val in value.items():
                if key in {"stdout", "stderr"}:
                    continue
                lines.append(f"- **{key}:** `{val}`")
        else:
            lines.append(f"`{value}`")
        lines.append("")
    if errors:
        lines.extend(["## Errors", ""])
        for name, error in errors.items():
            lines.append(f"- **{name}:** {error}")
    (out / "phase3c_report.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )

    print(json.dumps(report, indent=2, ensure_ascii=False))
    if errors or any(
        isinstance(v, dict) and v.get("status") == "FAILED"
        for v in results.values()
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
