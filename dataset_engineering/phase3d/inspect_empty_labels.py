"""Contact sheet of images whose YOLO label file is EMPTY (observed, not yet assumed negative).

Look at it: if the vehicles are really undamaged, re-run normalize/run_all with
--empty-yolo-as-negative. If damage is visible, the empty files are missing labels: do NOT use the flag.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

from .common import derived_out, load_unified


def run(unified, out=None, cols=4, thumb=420):
    unified = Path(unified)
    images, _ = load_unified(unified)
    out = derived_out(unified, "empty_labels", out)
    rows = [i for i in images if i.get("empty_label_tasks")]
    if not rows:
        # unified-v1 predates this field: fall back to "declared nothing for a task the source always labels"
        rows = [i for i in images if i["source"] == "syndcar" and "damage" not in i["tasks_valid"]]
    n = len(rows)
    ncols = max(1, min(cols, n))
    nrows = max(1, -(-n // ncols))
    sheet = Image.new("RGB", (ncols * thumb, nrows * (thumb * 3 // 4 + 18)), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for k, im in enumerate(rows):
        t = Image.open(unified / im["file"]).convert("RGB")
        t.thumbnail((thumb, thumb * 3 // 4))
        x, y = (k % ncols) * thumb, (k // ncols) * (thumb * 3 // 4 + 18)
        sheet.paste(t, (x, y + 18))
        d.text((x + 3, y + 3), Path(im["source_paths"][0]["path"]).name, fill=(255, 255, 0))
    sheet.save(out / "empty_label_sheet.jpg", quality=90)
    rep = dict(images=n, tasks=sorted({t for i in rows for t in i.get("empty_label_tasks", ["damage?"])}),
               sheet=str(out / "empty_label_sheet.jpg"))
    (out / "report.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--unified", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    print(json.dumps(run(a.unified, a.out), indent=2))


if __name__ == "__main__":
    main()
