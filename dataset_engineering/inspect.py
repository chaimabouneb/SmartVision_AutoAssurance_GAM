"""Non-destructive native annotation audit. No labels are synthesized or remapped."""
import argparse
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image
import yaml

from .acquire import sha


IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
MASK_DIRS = {"masks_human", "masks_machine"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def polygon_error(points, width, height):
    """Return a specific validation error, or None for a valid area polygon."""
    if not isinstance(points, (list, tuple)) or len(points) < 3:
        return "POLYGON_TOO_FEW_POINTS"

    for point in points:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            return "POLYGON_INVALID_COORDINATES"

        for value in point:
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                return "POLYGON_INVALID_COORDINATES"

        x, y = point
        if not (0 <= x <= width and 0 <= y <= height):
            return "POLYGON_OUT_OF_BOUNDS"

    if len({(point[0], point[1]) for point in points}) < 3:
        return "POLYGON_TOO_FEW_DISTINCT_POINTS"

    twice_area = abs(
        sum(
            a[0] * b[1] - b[0] * a[1]
            for a, b in zip(points, list(points[1:]) + [points[0]])
        )
    )

    if twice_area <= 1e-9:
        return "POLYGON_ZERO_AREA"

    return None


def valid_poly(points, width, height):
    return polygon_error(points, width, height) is None


def audit(root, out):
    if not __debug__:
        raise RuntimeError("Run annotation audit without Python -O")

    root = Path(root).resolve()
    out = Path(out).resolve()
    raw = root / "raw"

    receipt = read_json(root / "receipt.json")
    source = receipt["source_id"]
    fmt = receipt["source"]["format"]

    if out.exists():
        raise FileExistsError(out)
    if root == out or root in out.parents:
        raise ValueError("Report must be outside raw intake")

    expected = {item["path"]: item for item in receipt["files"]}
    actual = {
        path.relative_to(raw).as_posix(): path
        for path in raw.rglob("*")
        if path.is_file()
    }

    if set(expected) != set(actual) or any(
        sha(path) != expected[name]["sha256"]
        for name, path in actual.items()
    ):
        raise ValueError("Raw source has changed since import")

    issues = []
    images = {}
    counts = Counter()
    covered = defaultdict(set)
    hashes = defaultdict(list)
    native_files = 0

    asset_image_counts = Counter()
    asset_image_files = 0
    source_image_files = 0

    def issue(path, code, detail=""):
        issues.append({
            "path": str(path),
            "code": code,
            "detail": str(detail),
        })

    # Supervisely exports can contain original photographs and derived masks.
    # If an img/ tree exists, only images inside img/ are source photographs.
    has_supervisely_img_tree = (
        fmt == "supervisely"
        and any("img" in Path(name).parts for name in actual)
    )

    for name, path in sorted(actual.items()):
        if path.suffix.lower() not in IMAGE_EXT:
            continue

        asset_image_files += 1
        lower_parts = {part.lower() for part in Path(name).parts}

        if "masks_human" in lower_parts:
            asset_image_counts["human_masks"] += 1
            continue

        if "masks_machine" in lower_parts:
            asset_image_counts["machine_masks"] += 1
            continue

        if fmt == "supervisely":
            if "img" in lower_parts:
                asset_image_counts["original_photos"] += 1
            else:
                asset_image_counts["other_images"] += 1

            if has_supervisely_img_tree and "img" not in lower_parts:
                continue
        else:
            asset_image_counts["source_images"] += 1

        source_image_files += 1

        try:
            with Image.open(path) as image:
                image.verify()

            with Image.open(path) as image:
                image.load()
                width, height = image.size
                exif = image.getexif()
                orientation = exif.get(274, 1)
                gps_present = 34853 in exif

            images[name] = {
                "path": name,
                "width": width,
                "height": height,
                "sha256": expected[name]["sha256"],
                "exif_orientation": orientation,
                "gps_tag_present": gps_present,
            }

            hashes[expected[name]["sha256"]].append(name)

            if orientation != 1:
                issue(
                    name,
                    "EXIF_ORIENTATION_REVIEW",
                    "Annotation coordinate orientation not established",
                )

            if gps_present:
                issue(name, "PRIVACY_GPS_REVIEW")

        except Exception as exc:
            issue(name, "UNREADABLE_IMAGE", type(exc).__name__)

    by_stem = defaultdict(list)
    for name in images:
        by_stem[Path(name).stem].append(name)

    def resolve(filename, preferred=None):
        normalized = str(filename).replace("\\", "/")
        hits = [
            name for name in images
            if name == normalized or name.endswith("/" + normalized)
        ]

        if preferred in images:
            return preferred

        if len(hits) == 1:
            return hits[0]

        return None

    def count(task, label, geometry, name):
        counts[(task, str(label), geometry)] += 1
        covered[name].add(task)

    if fmt == "syndcar":
        for task, folder, yaml_name in [
            ("damage", "labels_damage", "data_damage.yaml"),
            ("part", "labels_parts", "data_parts.yaml"),
        ]:
            yaml_files = [
                path for path in actual.values()
                if path.name == yaml_name
            ]

            if len(yaml_files) != 1:
                issue(yaml_name, "MISSING_OR_AMBIGUOUS_CLASS_CONFIG")
                continue

            try:
                class_data = yaml.safe_load(
                    yaml_files[0].read_text(encoding="utf-8-sig")
                )
                names = class_data["names"]
                if isinstance(names, list):
                    names = dict(enumerate(names))
                else:
                    names = {int(key): value for key, value in names.items()}
            except Exception as exc:
                issue(yaml_name, "INVALID_CLASS_CONFIG", exc)
                continue

            for label_path, path in actual.items():
                if path.suffix.lower() != ".txt":
                    continue
                if folder not in Path(label_path).parts:
                    continue

                native_files += 1
                candidates = by_stem[path.stem]
                name = candidates[0] if len(candidates) == 1 else None

                if name is None:
                    issue(label_path, "UNRESOLVED_IMAGE")
                    continue

                covered[name].add(task)

                for line_number, line in enumerate(
                    path.read_text(encoding="utf-8-sig").splitlines(), 1
                ):
                    if not line.strip():
                        continue

                    try:
                        values = line.split()
                        label = names[int(values[0])]
                        coordinates = list(map(float, values[1:]))

                        assert all(
                            math.isfinite(value) and 0 <= value <= 1
                            for value in coordinates
                        )

                        if task == "damage":
                            assert len(coordinates) == 4
                            x, y, box_width, box_height = coordinates
                            assert box_width > 0 and box_height > 0
                            assert x - box_width / 2 >= -1e-6
                            assert y - box_height / 2 >= -1e-6
                            assert x + box_width / 2 <= 1 + 1e-6
                            assert y + box_height / 2 <= 1 + 1e-6
                            geometry = "bbox"
                        else:
                            assert len(coordinates) % 2 == 0
                            points = list(zip(
                                coordinates[::2], coordinates[1::2]
                            ))
                            assert valid_poly(points, 1, 1)
                            geometry = "polygon"

                        count(task, label, geometry, name)

                    except (
                        ValueError, KeyError, AssertionError, IndexError
                    ):
                        issue(label_path, "INVALID_YOLO_ROW", line_number)

    elif fmt in ("supervisely", "coco"):
        damage_classes = {
            "dent", "cracked", "scratch", "flaking", "broken part",
            "paint chip", "missing part", "corrosion",
        }
        part_classes = {
            "windshield", "back-windshield", "front-window",
            "back-window", "front-door", "back-door", "front-wheel",
            "back-wheel", "front-bumper", "back-bumper", "headlight",
            "tail-light", "hood", "trunk", "license-plate", "mirror",
            "roof", "grille", "rocker-panel", "quarter-panel", "fender",
    "rear windshield",
        }

        for label_path, path in sorted(actual.items()):
            if path.suffix.lower() != ".json":
                continue

            try:
                obj = read_json(path)
            except Exception as exc:
                issue(label_path, "INVALID_JSON", type(exc).__name__)
                continue

            if not isinstance(obj, dict):
                continue

            if (
                fmt == "supervisely"
                and "objects" in obj
                and "size" in obj
            ):
                native_files += 1
                parts = Path(label_path).parts
                preferred = None

                if "ann" in parts:
                    index = parts.index("ann")
                    preferred = Path(
                        *parts[:index],
                        "img",
                        *parts[index + 1:-1],
                        path.name[:-5],
                    ).as_posix()

                name = resolve(path.name[:-5], preferred)

                if not name:
                    issue(label_path, "UNRESOLVED_IMAGE")
                    continue

                width = images[name]["width"]
                height = images[name]["height"]
                size = obj["size"]

                if (size.get("width"), size.get("height")) != (
                    width, height
                ):
                    issue(label_path, "ANNOTATION_DIMENSION_MISMATCH")
                    continue

                for annotation in obj["objects"]:
                    label = str(annotation.get("classTitle", ""))
                    normalized = (
                        label.strip().lower().replace("_", " ")
                    )

                    if normalized in damage_classes:
                        task = "damage"
                    elif normalized in part_classes:
                        task = "part"
                    else:
                        task = "unknown"
                        issue(label_path, "UNMAPPED_NATIVE_CLASS", label)

                    if annotation.get("geometryType") != "polygon":
                        issue(
                            label_path,
                            "UNSUPPORTED_GEOMETRY",
                            label,
                        )
                        continue

                    points = annotation.get(
                        "points", {}
                    ).get("exterior", [])

                    geometry_problem = polygon_error(
                        points, width, height
                    )

                    if geometry_problem:
                        issue(label_path, geometry_problem, label)
                        continue

                    invalid_hole = False
                    for hole in annotation.get(
                        "points", {}
                    ).get("interior", []):
                        hole_problem = polygon_error(
                            hole, width, height
                        )
                        if hole_problem:
                            issue(
                                label_path,
                                "INVALID_POLYGON_HOLE",
                                f"{label}: {hole_problem}",
                            )
                            invalid_hole = True
                            break

                    if invalid_hole:
                        continue

                    count(task, label, "polygon", name)

                if not obj["objects"]:
                    issue(label_path, "EMPTY_LABEL_TASK_UNKNOWN")

            elif (
                fmt == "coco"
                and {"images", "annotations", "categories"} <= obj.keys()
            ):
                native_files += 1
                ids = {}
                categories = {
                    item["id"]: item["name"]
                    for item in obj["categories"]
                }
                annotation_ids = set()

                for image_record in obj["images"]:
                    name = resolve(image_record["file_name"])
                    image_id = image_record["id"]

                    if image_id in ids:
                        issue(label_path, "DUPLICATE_IMAGE_ID", image_id)
                        continue

                    ids[image_id] = name

                    if not name:
                        issue(
                            label_path,
                            "UNRESOLVED_IMAGE",
                            image_record["file_name"],
                        )
                        continue

                    if (
                        image_record.get("width"),
                        image_record.get("height"),
                    ) != (
                        images[name]["width"],
                        images[name]["height"],
                    ):
                        issue(
                            label_path,
                            "ANNOTATION_DIMENSION_MISMATCH",
                            name,
                        )
                        ids[image_id] = None
                        continue

                    covered[name].add("damage")

                for annotation in obj["annotations"]:
                    try:
                        assert annotation["id"] not in annotation_ids
                        annotation_ids.add(annotation["id"])

                        name = ids[annotation["image_id"]]
                        assert name is not None

                        label = categories[annotation["category_id"]]
                        width = images[name]["width"]
                        height = images[name]["height"]

                        x, y, box_width, box_height = annotation["bbox"]
                        assert all(math.isfinite(v) for v in (
                            x, y, box_width, box_height
                        ))
                        assert (
                            x >= 0 and y >= 0
                            and box_width > 0 and box_height > 0
                            and x + box_width <= width + 1e-6
                            and y + box_height <= height + 1e-6
                        )

                        segmentation = annotation.get("segmentation")
                        geometry = "bbox"

                        if isinstance(segmentation, list) and segmentation:
                            for ring in segmentation:
                                assert len(ring) % 2 == 0
                                points = list(zip(
                                    ring[::2], ring[1::2]
                                ))
                                assert valid_poly(points, width, height)
                            geometry = "polygon"

                        elif isinstance(segmentation, dict):
                            geometry = "rle_unvalidated"
                            issue(
                                label_path,
                                "RLE_REQUIRES_DECODER",
                                annotation["id"],
                            )

                        count("damage", label, geometry, name)

                    except (
                        KeyError, TypeError, ValueError, AssertionError
                    ):
                        issue(
                            label_path,
                            "INVALID_COCO_ANNOTATION",
                            annotation.get("id"),
                        )

    else:
        issue(
            source,
            "INVENTORY_ONLY_FORMAT",
            "Pairing/identity adapter pending source access",
        )

    if not native_files:
        issue(
            source,
            "NO_RECOGNIZED_ANNOTATIONS",
            "Inspect actual archive layout before conversion",
        )

    for name in images:
        if not covered[name]:
            issue(name, "NO_RESOLVED_TASK_LABEL", "Not a verified negative")

        if fmt == "syndcar":
            for task in ("damage", "part"):
                if task not in covered[name]:
                    issue(name, "MISSING_TASK_LABEL", task)

    duplicates = [
        paths for paths in hashes.values()
        if len(paths) > 1
    ]

    out.mkdir(parents=True, exist_ok=False)

    report = {
        "source_id": source,
        "status": "AUDIT_ONLY_NOT_TRAINING_READY",
        "domain": receipt["source"]["domain"],
        "image_files": source_image_files,
        "asset_image_files": asset_image_files,
        "asset_image_counts": dict(asset_image_counts),
        "mask_asset_files": (
            asset_image_counts["human_masks"]
            + asset_image_counts["machine_masks"]
        ),
        "readable_images": len(images),
        "native_annotation_files": native_files,
        "images_with_resolved_task": sum(
            bool(covered[name]) for name in images
        ),
        "task_image_counts": dict(Counter(
            task
            for tasks in covered.values()
            for task in tasks
        )),
        "duplicate_groups": len(duplicates),
        "duplicate_extra_images": sum(
            len(group) - 1 for group in duplicates
        ),
        "class_counts": [
            {
                "task": task,
                "native_class": label,
                "geometry": geometry,
                "instances": instances,
            }
            for (task, label, geometry), instances
            in sorted(counts.items())
        ],
        "issue_counts": dict(Counter(
            item["code"] for item in issues
        )),
        "median_width": (
            statistics.median(
                item["width"] for item in images.values()
            ) if images else None
        ),
        "median_height": (
            statistics.median(
                item["height"] for item in images.values()
            ) if images else None
        ),
    }

    (out / "summary.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    (out / "duplicates.json").write_text(
        json.dumps(duplicates, indent=2),
        encoding="utf-8",
    )

    csv_outputs = [
        (
            "images.csv",
            [
                dict(
                    item,
                    tasks=";".join(sorted(covered[name])),
                )
                for name, item in images.items()
            ],
            [
                "path", "width", "height", "sha256",
                "exif_orientation", "gps_tag_present", "tasks",
            ],
        ),
        (
            "issues.csv",
            issues,
            ["path", "code", "detail"],
        ),
        (
            "classes.csv",
            report["class_counts"],
            ["task", "native_class", "geometry", "instances"],
        ),
    ]

    for filename, rows, fields in csv_outputs:
        with (out / filename).open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("intake", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    print(json.dumps(
        audit(args.intake, args.out),
        indent=2,
    ))


if __name__ == "__main__":
    main()
