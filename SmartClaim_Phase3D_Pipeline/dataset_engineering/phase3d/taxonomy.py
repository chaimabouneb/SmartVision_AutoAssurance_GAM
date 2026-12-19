"""SmartClaim canonical taxonomy v1 and resolved mapping of the 61 native classes.

Design rules
- Native labels are NEVER discarded: every annotation keeps `native_class`.
- Two levels: `canonical_class` (finest level supported by the source) and
  `group_class` (side/position-agnostic level used for joint multi-source training).
- Identifiers are aligned with the synthetic contract (FRONT_BUMPER, REAR_BUMPER,
  HOOD, TRUNK, FRONT/REAR_LEFT/RIGHT_DOOR; DENT, SCRATCH, CRACK, BREAKAGE).
- status: RESOLVED (unambiguous) | PROVISIONAL (inferred; confirm with the visual
  review sheet) | EXTENSION (damage type outside the synthetic core, kept).
- joint_training=False rows are kept in the dataset but excluded from joint exports
  until a human confirms them.
"""
from __future__ import annotations

TAXONOMY_VERSION = "taxonomy-v1"

# Synthetic-contract fine part ids -> (position-level class, group)
SYNTHETIC_PART_HIERARCHY = {
    "FRONT_LEFT_DOOR": ("FRONT_DOOR", "DOOR"),
    "FRONT_RIGHT_DOOR": ("FRONT_DOOR", "DOOR"),
    "REAR_LEFT_DOOR": ("REAR_DOOR", "DOOR"),
    "REAR_RIGHT_DOOR": ("REAR_DOOR", "DOOR"),
    "FRONT_BUMPER": ("FRONT_BUMPER", "BUMPER"),
    "REAR_BUMPER": ("REAR_BUMPER", "BUMPER"),
    "HOOD": ("HOOD", "HOOD"),
    "TRUNK": ("TRUNK", "TRUNK"),
}
SYNTHETIC_DAMAGE_TYPES = {"DENT", "SCRATCH", "CRACK", "BREAKAGE"}

FIELDS = ["source", "task", "native_class", "canonical_class", "group_class",
          "position", "side", "status", "joint_training", "note"]

R, P, E = "RESOLVED", "PROVISIONAL", "EXTENSION"
_ = None


def _row(source, task, native, canon, group, pos, side, status, joint=True, note=""):
    return dict(source=source, task=task, native_class=native, canonical_class=canon,
                group_class=group, position=pos, side=side, status=status,
                joint_training=joint, note=note)


H, S = "hitl", "syndcar"
ROWS = [
    # ---------------- HITL damage ----------------
    _row(H, "damage", "Scratch", "SCRATCH", "SCRATCH", _, _, R),
    _row(H, "damage", "Dent", "DENT", "DENT", _, _, R),
    _row(H, "damage", "Cracked", "CRACK", "CRACK", _, _, R),
    _row(H, "damage", "Broken part", "PART_BREAKAGE", "BREAKAGE", _, _, P,
         note="Subtype of synthetic BREAKAGE; confirm on review sheet."),
    _row(H, "damage", "Corrosion", "CORROSION", "CORROSION", _, _, E,
         note="Not in synthetic core taxonomy."),
    _row(H, "damage", "Flaking", "PAINT_FLAKING", "PAINT_FLAKING", _, _, E),
    _row(H, "damage", "Paint chip", "PAINT_CHIP", "PAINT_CHIP", _, _, E),
    _row(H, "damage", "Missing part", "MISSING_PART", "MISSING_PART", _, _, E),
    # ---------------- HITL parts ----------------
    _row(H, "part", "Front-bumper", "FRONT_BUMPER", "BUMPER", "FRONT", _, R),
    _row(H, "part", "Back-bumper", "REAR_BUMPER", "BUMPER", "REAR", _, R),
    _row(H, "part", "Front-door", "FRONT_DOOR", "DOOR", "FRONT", "UNKNOWN", R,
         note="Resolves previously UNMAPPED row. Side not annotated in HITL."),
    _row(H, "part", "Back-door", "REAR_DOOR", "DOOR", "REAR", "UNKNOWN", R,
         note="Side not annotated in HITL."),
    _row(H, "part", "Front-wheel", "FRONT_WHEEL", "WHEEL", "FRONT", "UNKNOWN", R),
    _row(H, "part", "Back-wheel", "REAR_WHEEL", "WHEEL", "REAR", "UNKNOWN", R),
    _row(H, "part", "Front-window", "FRONT_SIDE_WINDOW", "SIDE_WINDOW", "FRONT", "UNKNOWN", P,
         note="Assumed door window (951 instances vs 632 Windshield)."),
    _row(H, "part", "Back-window", "REAR_SIDE_WINDOW", "SIDE_WINDOW", "REAR", "UNKNOWN", P,
         note="Assumed rear door window (1237 instances vs 271 Back-windshield)."),
    _row(H, "part", "Windshield", "FRONT_WINDSHIELD", "WINDSHIELD", "FRONT", _, P,
         note="Assumed front because Back-windshield exists separately."),
    _row(H, "part", "Back-windshield", "REAR_WINDSHIELD", "WINDSHIELD", "REAR", _, R),
    _row(H, "part", "Fender", "FENDER", "FENDER", "FRONT", "UNKNOWN", P,
         note="Front wing. Aligned with SYNDCAR *_front_quarter_panel (provisional)."),
    _row(H, "part", "Quarter-panel", "QUARTER_PANEL", "QUARTER_PANEL", "REAR", "UNKNOWN", P,
         note="Rear quarter. Aligned with SYNDCAR *_rear_quarter_panel (provisional)."),
    _row(H, "part", "Grille", "GRILLE", "GRILLE", "FRONT", _, R),
    _row(H, "part", "Headlight", "HEADLIGHT", "HEADLIGHT", "FRONT", "UNKNOWN", R),
    _row(H, "part", "Tail-light", "TAIL_LIGHT", "TAIL_LIGHT", "REAR", "UNKNOWN", R),
    _row(H, "part", "Hood", "HOOD", "HOOD", "FRONT", _, R),
    _row(H, "part", "Trunk", "TRUNK", "TRUNK", "REAR", _, P,
         note="Synthetic id TRUNK; may include tailgate."),
    _row(H, "part", "License-plate", "LICENSE_PLATE", "LICENSE_PLATE", _, _, R,
         note="Privacy: plates may be legible in real photos."),
    _row(H, "part", "Mirror", "SIDE_MIRROR", "MIRROR", _, "UNKNOWN", P),
    _row(H, "part", "Rocker-panel", "ROCKER_PANEL", "ROCKER_PANEL", _, "UNKNOWN", R),
    _row(H, "part", "Roof", "ROOF", "ROOF", _, _, R),
    # ---------------- SYNDCAR damage ----------------
    _row(S, "damage", "Scratches", "SCRATCH", "SCRATCH", _, _, R),
    _row(S, "damage", "Cracks", "CRACK", "CRACK", _, _, R),
    _row(S, "damage", "Broken_Glass", "GLASS_BREAKAGE", "BREAKAGE", _, _, P,
         note="Subtype of BREAKAGE."),
    _row(S, "damage", "Broken_Lights", "LIGHT_BREAKAGE", "BREAKAGE", _, _, P,
         note="Subtype of BREAKAGE."),
    # ---------------- SYNDCAR parts ----------------
    _row(S, "part", "front_windshield", "FRONT_WINDSHIELD", "WINDSHIELD", "FRONT", _, R),
    _row(S, "part", "rear_windshield", "REAR_WINDSHIELD", "WINDSHIELD", "REAR", _, R,
         note="Resolves previously UNMAPPED row; identical to HITL Back-windshield."),
    _row(S, "part", "left_door", "LEFT_DOOR", "DOOR", _, "LEFT", R),
    _row(S, "part", "right_door", "RIGHT_DOOR", "DOOR", _, "RIGHT", R),
    _row(S, "part", "left_mirror", "LEFT_SIDE_MIRROR", "MIRROR", _, "LEFT", R),
    _row(S, "part", "right_mirror", "RIGHT_SIDE_MIRROR", "MIRROR", _, "RIGHT", R),
    _row(S, "part", "left_front_wheel", "LEFT_FRONT_WHEEL", "WHEEL", "FRONT", "LEFT", R),
    _row(S, "part", "right_front_wheel", "RIGHT_FRONT_WHEEL", "WHEEL", "FRONT", "RIGHT", R),
    _row(S, "part", "left_rear_wheel", "LEFT_REAR_WHEEL", "WHEEL", "REAR", "LEFT", R),
    _row(S, "part", "right_rear_wheel", "RIGHT_REAR_WHEEL", "WHEEL", "REAR", "RIGHT", R),
    _row(S, "part", "left_front_side_window", "LEFT_FRONT_SIDE_WINDOW", "SIDE_WINDOW", "FRONT", "LEFT", R),
    _row(S, "part", "right_front_side_window", "RIGHT_FRONT_SIDE_WINDOW", "SIDE_WINDOW", "FRONT", "RIGHT", R),
    _row(S, "part", "left_rear_side_window", "LEFT_REAR_SIDE_WINDOW", "SIDE_WINDOW", "REAR", "LEFT", R),
    _row(S, "part", "right_rear_side_window", "RIGHT_REAR_SIDE_WINDOW", "SIDE_WINDOW", "REAR", "RIGHT", R),
    _row(S, "part", "left_side_window", "LEFT_SIDE_WINDOW_ALL", "SIDE_WINDOW", _, "LEFT", P, False,
         note="Aggregate overlapping front/rear windows; excluded from joint training to avoid double counting."),
    _row(S, "part", "right_side_window", "RIGHT_SIDE_WINDOW_ALL", "SIDE_WINDOW", _, "RIGHT", P, False,
         note="Aggregate overlapping front/rear windows; excluded from joint training."),
    _row(S, "part", "left_front_quarter_panel", "LEFT_FENDER", "FENDER", "FRONT", "LEFT", P,
         note="Front quarter panel == fender (automotive terminology)."),
    _row(S, "part", "right_front_quarter_panel", "RIGHT_FENDER", "FENDER", "FRONT", "RIGHT", P),
    _row(S, "part", "left_rear_quarter_panel", "LEFT_QUARTER_PANEL", "QUARTER_PANEL", "REAR", "LEFT", P),
    _row(S, "part", "right_rear_quarter_panel", "RIGHT_QUARTER_PANEL", "QUARTER_PANEL", "REAR", "RIGHT", P),
    _row(S, "part", "left_rocker_panel", "LEFT_ROCKER_PANEL", "ROCKER_PANEL", _, "LEFT", R),
    _row(S, "part", "right_rocker_panel", "RIGHT_ROCKER_PANEL", "ROCKER_PANEL", _, "RIGHT", R),
    _row(S, "part", "front_lights", "FRONT_LIGHTING_ASSEMBLY", "HEADLIGHT", "FRONT", _, P,
         note="One region per image in SYNDCAR (178 inst./245 img); may cover both lamps."),
    _row(S, "part", "rear_lights", "REAR_LIGHTING_ASSEMBLY", "TAIL_LIGHT", "REAR", _, P,
         note="One region per image; may cover both lamps."),
    _row(S, "part", "front_panel", "FRONT_BODY_PANEL", "FRONT_BODY_PANEL", "FRONT", _, P, False,
         note="Semantics unknown (fascia vs bumper+grille). Excluded from joint training until reviewed."),
    _row(S, "part", "rear_panel", "REAR_BODY_PANEL", "REAR_BODY_PANEL", "REAR", _, P, False,
         note="Semantics unknown. Excluded from joint training until reviewed."),
    _row(S, "part", "license_plate", "LICENSE_PLATE", "LICENSE_PLATE", _, _, R),
    _row(S, "part", "roof", "ROOF", "ROOF", _, _, R),
]


def _norm(s):
    return str(s).strip().lower().replace("_", "-").replace(" ", "-")


_BY_KEY = {(r["source"], r["task"], _norm(r["native_class"])): r for r in ROWS}


def lookup(source, task, native_class):
    return _BY_KEY.get((source, task, _norm(native_class)))


def task_of(source, native_class):
    """Task is decided by the CLASS, never by the publisher's folder name
    (HITL folders are swapped: 'Car damages dataset' holds part labels)."""
    for task in ("part", "damage"):
        if (source, task, _norm(native_class)) in _BY_KEY:
            return task
    return None


def rows_as_dicts():
    return [dict(r) for r in ROWS]


def group_names(task, joint_only=True, sources=None):
    names = []
    for r in ROWS:
        if r["task"] != task or (joint_only and not r["joint_training"]):
            continue
        if sources and r["source"] not in sources:
            continue
        if r["group_class"] not in names:
            names.append(r["group_class"])
    return sorted(names)
