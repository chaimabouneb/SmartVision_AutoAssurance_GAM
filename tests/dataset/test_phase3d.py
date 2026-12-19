import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from dataset_engineering.acquire import ingest
from dataset_engineering.inspect import audit
from dataset_engineering.phase3d import export_yolo, link_parts, normalize, qc_visual, splits, validate
from dataset_engineering.phase3d import taxonomy as tx

W, H = 120, 90


def noise(seed):
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 255, (H, W, 3), dtype=np.uint8))


def poly(*pts):
    return {"exterior": [list(p) for p in pts], "interior": []}


def obj(cls, pts):
    return {"classTitle": cls, "geometryType": "polygon", "points": poly(*pts)}


class TestPhase3D(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        p = Path(cls.tmp.name)
        # ---------- HITL fixture: one shared photo (swapped folder names) + one part-only photo
        h = p / "hsrc"
        a, b = noise(1), noise(2)
        for folder, im in (("Car damages dataset", a), ("Car parts dataset", a)):
            (h / folder / "File1" / "img").mkdir(parents=True)
            (h / folder / "File1" / "ann").mkdir(parents=True)
            im.save(h / folder / "File1" / "img" / "Car damages 1.png")
        (h / "Car damages dataset/File1/img/Car damages 2.png").write_bytes(b"")
        b.save(h / "Car damages dataset/File1/img/Car damages 2.png")
        size = {"width": W, "height": H}
        parts = [obj("Front-door", [(0, 0), (60, 0), (60, 60), (0, 60)]),
                 obj("Back-door", [(60, 0), (120, 0), (120, 60), (60, 60)])]
        dmg = [obj("Scratch", [(10, 10), (30, 10), (30, 30), (10, 30)]),
               obj("Dent", [(70, 10), (90, 10), (90, 30)]),
               obj("Scratch", [(5, 5), (10, 10), (15, 15)])]           # zero area -> quarantine
        (h / "Car damages dataset/File1/ann/Car damages 1.png.json").write_text(json.dumps({"size": size, "objects": parts}))
        (h / "Car parts dataset/File1/ann/Car damages 1.png.json").write_text(json.dumps({"size": size, "objects": dmg}))
        (h / "Car damages dataset/File1/ann/Car damages 2.png.json").write_text(json.dumps({"size": size, "objects": parts[:1]}))
        # ---------- SYNDCAR fixture: 3 shots of ID1 within minutes + 1 of ID2
        s = p / "ssrc"
        (s / "images").mkdir(parents=True)
        (s / "labels_damage").mkdir()
        (s / "labels_parts").mkdir()
        (s / "data_damage.yaml").write_text("names: [Scratches, Broken_Glass]")
        (s / "data_parts.yaml").write_text("names: [left_door, rear_windshield, front_panel]")
        for k, stem in enumerate(["ID1_20240917_150956", "ID1_20240917_151000", "ID1_20240917_151030", "ID2_20240918_090000"]):
            noise(10 + k).save(s / "images" / f"{stem}.png")
            (s / "labels_damage" / f"{stem}.txt").write_text("0 0.3 0.3 0.2 0.2\n1 0.7 0.7 0.1 0.1\n")
            (s / "labels_parts" / f"{stem}.txt").write_text("0 0.1 0.1 0.5 0.1 0.5 0.6 0.1 0.6\n1 0.6 0.1 0.9 0.1 0.9 0.5\n2 0.1 0.7 0.5 0.7 0.5 0.95\n")
        for name, src in (("hitl", h), ("syndcar", s)):
            ingest(name, src, p / f"{name}-intake", True)
            audit(p / f"{name}-intake", p / f"{name}-audit")
        cls.p = p
        cls.out = p / "unified"
        cls.stats = normalize.build([("hitl", p / "hitl-intake", p / "hitl-audit"),
                                     ("syndcar", p / "syndcar-intake", p / "syndcar-audit")],
                                    cls.out, jobs=2, verify_raw=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def load(self, name):
        return [json.loads(l) for l in (self.out / name).read_text().splitlines()]

    def test_taxonomy_complete_and_unmapped_resolved(self):
        self.assertIsNotNone(tx.lookup("hitl", "part", "Front-door"))
        self.assertIsNotNone(tx.lookup("syndcar", "part", "rear_windshield"))
        self.assertEqual(len(tx.ROWS), 61)
        self.assertEqual(tx.task_of("hitl", "Scratch"), "damage")   # task from class, not folder

    def test_duplicate_pair_merged_with_both_tasks(self):
        imgs = [i for i in self.load("images.jsonl") if i["source"] == "hitl"]
        self.assertEqual(len(imgs), 2)                                # 3 files -> 2 unique images
        both = [i for i in imgs if len(i["tasks_valid"]) == 2]
        self.assertEqual(len(both), 1)
        self.assertTrue(both[0]["merged_duplicate_paths"])
        self.assertEqual(len(both[0]["source_paths"]), 2)

    def test_zero_area_quarantined_not_dropped(self):
        q = [a for a in self.load("annotations.jsonl") if a["qc_status"] != "VALID"]
        self.assertEqual([x["qc_reason"] for x in q], ["POLYGON_ZERO_AREA"])
        self.assertIn("raw_geometry", q[0])
        self.assertEqual(self.stats["totals"]["quarantined_annotations"], 1)

    def test_native_labels_kept_and_syndcar_bbox(self):
        anns = self.load("annotations.jsonl")
        self.assertTrue(all(a["native_class"] for a in anns))
        bb = [a for a in anns if a["source"] == "syndcar" and a["task"] == "damage"]
        self.assertTrue(all(a["geometry_type"] == "bbox" and a["bbox_xyxy_px"] for a in bb))

    def test_no_overwrite_and_raw_untouched(self):
        with self.assertRaises(FileExistsError):
            normalize.build([("hitl", self.p / "hitl-intake", self.p / "hitl-audit")], self.out)
        m = json.loads((self.out / "manifest.json").read_text())
        self.assertFalse(m["raw_external_data_modified"])

    def test_validation_gate_passes_and_detects_tampering(self):
        rep = validate.run(self.out, deep=True, jobs=2)
        self.assertEqual(rep["status"], "PASSED", rep["failures"])
        self.assertEqual(rep["notes"]["hitl"]["exact_duplicate_extra"], 1)

    def test_validation_detects_tampering(self):
        import shutil
        t = self.p / "tampered"
        shutil.copytree(self.out, t, ignore=shutil.ignore_patterns("derived"))
        lines = (t / "annotations.jsonl").read_text().splitlines()
        victim = next(i for i, l in enumerate(lines) if '"qc_status":"VALID"' in l)
        del lines[victim]
        (t / "annotations.jsonl").write_text("\n".join(lines) + "\n")
        rep = validate.run(t, jobs=1)
        self.assertEqual(rep["status"], "FAILED")
        self.assertTrue(any("differ from audit" in f for f in rep["failures"]))

    def test_links_splits_qc_export(self):
        lk = link_parts.run(self.out, jobs=2)
        self.assertGreater(lk["linkable_images"], 0)
        sp = splits.run(self.out, jobs=2, min_class_instances=0)
        self.assertEqual(sp["group_leaks"], 0)
        self.assertEqual(sp["sha256_leaks"], 0)
        self.assertEqual(sp["status"], "PROVISIONAL_PROXY_GROUPS_NOT_FROZEN")
        # the three ID1 shots (<=10 min apart) must be one group
        with (self.out / "derived/splits/split_assignments.csv").open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        g = {r["image_id"]: r["group_id"] for r in rows if r["source"] == "syndcar"}
        self.assertEqual(len(set(g.values())), 2)
        qc = qc_visual.run(self.out, jobs=2)
        self.assertGreater(qc["overlays"], 0)
        self.assertTrue((self.out / "derived/qc/review_sheet.html").is_file())
        ex = export_yolo.run(self.out, self.out / "derived/splits", "part")
        self.assertIn("DOOR", ex["classes"])
        self.assertNotIn("FRONT_BODY_PANEL", ex["classes"])           # excluded until reviewed
        ed = export_yolo.run(self.out, self.out / "derived/splits", "damage", "det")
        self.assertIn("SCRATCH", ed["classes"])
        self.assertTrue((self.out / "derived/yolo_damage_det_group/data.yaml").is_file())
        rep = validate.run(self.out, jobs=2, out=self.p / "val2")
        self.assertEqual(rep["status"], "PASSED", rep["failures"])


class TestEmptyLabelPolicy(unittest.TestCase):
    def test_empty_yolo_label_is_negative_only_when_opted_in(self):
        import shutil
        from dataset_engineering.phase3d import inspect_empty_labels
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            s = p / "ssrc"
            for d in ("images", "labels_damage", "labels_parts"):
                (s / d).mkdir(parents=True)
            (s / "data_damage.yaml").write_text("names: [Scratches]")
            (s / "data_parts.yaml").write_text("names: [left_door]")
            for k, stem in enumerate(["ID1_20240917_150956", "ID2_20240918_090000"]):
                noise(30 + k).save(s / "images" / f"{stem}.png")
                (s / "labels_parts" / f"{stem}.txt").write_text("0 0.1 0.1 0.5 0.1 0.5 0.6 0.1 0.6\n")
            (s / "labels_damage" / "ID1_20240917_150956.txt").write_text("0 0.3 0.3 0.2 0.2\n")
            (s / "labels_damage" / "ID2_20240918_090000.txt").write_text("")      # EMPTY
            ingest("syndcar", s, p / "intake", True)
            audit(p / "intake", p / "audit")
            src = [("syndcar", p / "intake", p / "audit")]
            normalize.build(src, p / "v_default", jobs=1)
            normalize.build(src, p / "v_neg", jobs=1, empty_as_negative=True)
            for name, expect in (("v_default", []), ("v_neg", ["damage"])):
                imgs = [json.loads(l) for l in (p / name / "images.jsonl").read_text().splitlines()]
                self.assertEqual(sum("damage" in i["empty_label_tasks"] for i in imgs), 1)   # fact always recorded
                self.assertEqual(sorted(t for i in imgs for t in i["tasks_negative"]), expect)  # policy only if opted in
            for name, n_neg in (("v_default", 0), ("v_neg", 1)):
                splits.run(p / name, jobs=1, min_class_instances=0)
                rep = export_yolo.run(p / name, p / name / "derived/splits", "damage", "det")
                got = sum(c.get("__negative_images__", 0) for c in rep["counts"].values())
                self.assertEqual(got, n_neg)
            self.assertEqual(validate.run(p / "v_neg", jobs=1)["status"], "PASSED")
            self.assertEqual(inspect_empty_labels.run(p / "v_neg")["images"], 1)


if __name__ == "__main__":
    unittest.main()
