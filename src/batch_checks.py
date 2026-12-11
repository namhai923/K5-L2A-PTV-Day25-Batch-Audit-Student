"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
Box rules: rule_base (E2), rule_size (E3), rule_points (E6) from Day 24.
Lot rules (thresholds in audit_plan.md), per class with >= MIN_N boxes, each compared with the other lots:
  batch_rule_z      L-Z    base vs LiDAR ground ring AND vs the object's lowest points
  batch_rule_size   L-SIZE share inside Table 4.3 AND LiDAR extent / box size vs other lots
  batch_rule_xy     L-XY   one (dx, dy) for a whole class that catches more LiDAR points, on >= 2 classes
  batch_rule_yaw    L-YAW  share heading against right-hand traffic, vs the lot's Cars (camera to confirm)
  batch_rule_ecodes        never flags: share of boxes per E code
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----
# Thresholds come from audit_plan.md. A class only votes when it has MIN_N (12) boxes in the lot, so a
# handful of odd Pedestrians cannot turn a whole lot red. ctx.peers (set by run) holds the same
# per-class summary for the OTHER lots, so every rule can say "lệch so với các lô khác" with numbers.

MIN_N = 12            # boxes of one class before that class can raise a lot flag
Z_GROUND_TOL = 0.25   # m, |median(base - ground)| above which a class floats / sinks
Z_REF_TOL = 0.30      # m, |median base - REF_BASE| (absolute check, second opinion)
SIZE_EXTENT_TOL = 0.12  # LiDAR extent / box size, deviation from peers' median
SIZE_INSIDE_MIN = 0.30  # share of boxes inside Table 4.3 below which the class is suspicious
XY_SHIFT_TOL = 0.25   # m, best point-fit shift of the whole class
XY_GAIN_MIN = 0.10    # the shift must catch >= 10 % more LiDAR points than no shift
YAW_WRONG_MIN = 0.65  # share of along-road boxes heading against right-hand traffic
YAW_GAP_MIN = 0.30    # ... and that share minus the same share for Car in the lot
EGO_LANE = 1.75       # m, half a lane: boxes left of this line count as oncoming side


def med(values, nd=3):
    return round(statistics.median(values), nd) if values else None


def angle_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def class_boxes(lot, cls):
    return [b for b in lot if b["label"] == cls]


def ground_offsets(boxes, ctx):
    out = []
    for b in boxes:
        g = ctx.ground_z(b)
        if g is not None:
            out.append(base(b) - g)
    return out


def lowest_point_gap(boxes, ctx):
    """base - 2nd percentile z of LiDAR points in the footprint (from 0.8 m below the box to 0.5 m above).
    About -0.1 when the box bottom touches the object's wheels/feet; > 0 when the box floats."""
    out = []
    for b in boxes:
        pts, u, v = ctx.footprint(b)
        z = pts[(u <= b["l"] / 2) & (v <= b["w"] / 2) & (pts[:, 2] > base(b) - 0.8)
                & (pts[:, 2] < base(b) + b["h"] + 0.5), 2]
        if len(z) >= 15:
            out.append(base(b) - float(np.percentile(z, 2)))
    return out


def point_extent(boxes, ctx):
    """Median LiDAR extent / box size along length, width (BEV) and height above ground."""
    rl, rw, rh = [], [], []
    for b in boxes:
        g = ctx.ground_z(b)
        if g is None:
            continue
        pts = ctx.points(b["frame"])
        dx, dy = pts[:, 0] - b["x"], pts[:, 1] - b["y"]
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        u, v = c * dx + s * dy, -s * dx + c * dy
        m = (np.abs(u) <= b["l"] * 0.75) & (np.abs(v) <= b["w"] * 0.75) & (pts[:, 2] > g + 0.2) & (pts[:, 2] < g + 3)
        if np.count_nonzero(m) < 80:
            continue
        rl.append(float(np.ptp(u[m])) / b["l"])
        rw.append(float(np.ptp(v[m])) / b["w"])
        rh.append(float(pts[m, 2].max() - g) / b["h"])
    return {"n": len(rl), "l": med(rl), "w": med(rw), "h": med(rh)}


def best_shift(boxes, ctx, step=0.1, reach=0.8):
    """Shift (dx, dy) of all boxes that puts the most above-ground LiDAR points inside them."""
    near = []
    for b in boxes:
        pts = ctx.points(b["frame"])
        g = ctx.ground_z(b)
        m = (np.abs(pts[:, 0] - b["x"]) < 6) & (np.abs(pts[:, 1] - b["y"]) < 6) & (np.abs(pts[:, 2] - b["z"]) <= b["h"] / 2)
        if g is not None:
            m &= pts[:, 2] > g + 0.15
        near.append((b, pts[m, :2]))
    grid = np.round(np.arange(-reach, reach + 1e-9, step), 2)
    scores = {}
    for sx in grid:
        for sy in grid:
            total = 0
            for b, pts in near:
                dx, dy = pts[:, 0] - b["x"] - sx, pts[:, 1] - b["y"] - sy
                c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
                total += np.count_nonzero((np.abs(c * dx + s * dy) <= b["l"] / 2) & (np.abs(-s * dx + c * dy) <= b["w"] / 2))
            scores[float(sx), float(sy)] = total
    best = max(scores, key=lambda k: (scores[k], -math.hypot(*k)))
    zero = scores[0.0, 0.0] or 1
    return {"dx": best[0], "dy": best[1], "shift_m": round(math.hypot(*best), 2),
            "gain": round(scores[best] / zero - 1, 3)}


def heading_vs_traffic(boxes):
    """Share of boxes heading against right-hand traffic. LiDAR frame: x forward, y left, so a box in
    our lane or to the right (y < EGO_LANE) should head +x and a box further left (oncoming side)
    should head -x. Only boxes lying along the road (yaw within 45 deg of the x axis, |y| <= 15 m) count."""
    ok = wrong = 0
    for b in boxes:
        d = math.degrees(b["yaw"])
        forward, backward = d < 45 or d > 315, 135 < d < 225
        if not (forward or backward) or abs(b["y"]) > 15:
            continue
        if (b["y"] < EGO_LANE and forward) or (b["y"] >= EGO_LANE and backward):
            ok += 1
        else:
            wrong += 1
    n = ok + wrong
    return {"n": n, "wrong": wrong, "share": round(wrong / n, 3) if n else None}


def reversed_vs_car(boxes, ctx, radius=8.0):
    """Share of boxes whose yaw differs > 135 deg from the nearest Car within radius."""
    diffs = []
    for b in boxes:
        cars = [o for o in ctx.neighbors(b, radius) if o["label"] == "Car"]
        if cars:
            o = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            diffs.append(math.degrees(angle_diff(b["yaw"], o["yaw"])))
    return {"n": len(diffs), "share": round(sum(d > 135 for d in diffs) / len(diffs), 3) if diffs else None}


def lot_summary(lot, ctx):
    """Per-class numbers every lot rule reads; run() also gives each lot its peers' summaries."""
    out = {}
    for cls in SIZES:
        group = class_boxes(lot, cls)
        if not group:
            continue
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls])) for b in group)
        offsets = ground_offsets(group, ctx)
        row = {"n": len(group), "l": med([b["l"] for b in group]), "w": med([b["w"] for b in group]),
               "h": med([b["h"] for b in group]), "inside_4_3": round(inside / len(group), 3),
               "base": med([base(b) for b in group]), "base_minus_ground": med(offsets),
               "n_ground": len(offsets), "base_minus_lowest_point": med(lowest_point_gap(group, ctx)),
               "traffic": heading_vs_traffic(group)}
        if len(group) >= MIN_N:
            row["extent"] = point_extent(group, ctx)
            row["shift"] = best_shift(group, ctx)
            if cls != "Car":
                row["reversed_vs_car"] = reversed_vs_car(group, ctx)
        out[cls] = row
    return out


def peer_median(ctx, cls, *keys):
    values = []
    for summary in getattr(ctx, "peers", {}).values():
        v = summary.get(cls)
        for k in keys:
            v = v.get(k) if isinstance(v, dict) else None
        if v is not None:
            values.append(v)
    return med(values)


def batch_rule_z(lot, ctx):
    """L-Z: a class (n >= MIN_N) whose median base sits > 0.25 m off the LiDAR ground ring around it
    AND whose bottom is off the object's own lowest points (> +0.15 m floating, < -0.40 m sunk).
    The second test stops boxes standing on a kerb or sidewalk (ring = lower road) from voting."""
    evidence, votes = {}, []
    for cls, row in ctx.summary.items():
        off = row["base_minus_ground"]
        if off is None:
            continue
        key = cls.lower()
        low = row["base_minus_lowest_point"]
        evidence[f"{key}_n"] = row["n"]
        evidence[f"{key}_base_minus_ground"] = off
        evidence[f"{key}_peer_base_minus_ground"] = peer_median(ctx, cls, "base_minus_ground")
        evidence[f"{key}_base_minus_lowest_point"] = low
        evidence[f"{key}_peer_base_minus_lowest_point"] = peer_median(ctx, cls, "base_minus_lowest_point")
        if cls in REF_BASE:
            evidence[f"median_base_{key}"] = row["base"]
            evidence[f"ref_base_{key}"] = REF_BASE[cls]
        if row["n"] >= MIN_N and abs(off) > Z_GROUND_TOL and low is not None and (
                (off > 0 and low > 0.15) or (off < 0 and low < -0.40)):
            votes.append((cls, off))
        elif row["n"] >= MIN_N and abs(off) > Z_GROUND_TOL:
            evidence.setdefault("off_ground_but_bottom_on_object", []).append(cls)
    flag = bool(votes)
    if votes:
        evidence["classes_off_ground"] = [c for c, _ in votes]
        evidence["suggested_dz"] = round(-statistics.median(o - (peer_median(ctx, c, "base_minus_ground") or 0)
                                                              for c, o in votes), 2)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: few boxes of a class inside Table 4.3 AND the LiDAR points spill out of the boxes
    (extent / size) by more than SIZE_EXTENT_TOL compared with the other lots, on >= 2 dimensions."""
    evidence, flagged = {}, []
    for cls, row in ctx.summary.items():
        ext = row.get("extent")
        if not ext or not ext["n"]:
            continue
        key = cls.lower()
        devs = {}
        for k in "lwh":
            peer = peer_median(ctx, cls, "extent", k)
            if peer and ext[k]:
                devs[k] = round(ext[k] / peer, 3)
        evidence.update({f"{key}_median_lwh": [row["l"], row["w"], row["h"]],
                         f"{key}_peer_median_lwh": [peer_median(ctx, cls, k) for k in "lwh"],
                         f"{key}_inside_4_3": row["inside_4_3"],
                         f"{key}_peer_inside_4_3": peer_median(ctx, cls, "inside_4_3"),
                         f"{key}_extent_over_box": [ext["l"], ext["w"], ext["h"]],
                         f"{key}_extent_vs_peers": devs})
        off = [k for k, r in devs.items() if abs(r - 1) > SIZE_EXTENT_TOL]
        if row["inside_4_3"] < SIZE_INSIDE_MIN and len(off) >= 2:
            flagged.append(cls)
            scale = [round(peer_median(ctx, cls, k) / row[k], 3) for k in "lwh" if peer_median(ctx, cls, k)]
            evidence[f"{key}_suggested_scale_from_peer_size"] = scale
            evidence[f"{key}_suggested_scale_from_extent"] = [devs.get(k) for k in "lwh"]
    if flagged:
        evidence["classes"] = flagged
    return {"flag": bool(flagged), "type": "L-SIZE" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """L-XY: shifting every box of a class by the same (dx, dy) catches >= 10 % more LiDAR points and
    the shift is >= 0.25 m, for >= 2 classes that agree within 0.2 m (one class alone can come from
    wrong sizes: shrunken boxes also gain points when moved toward the sensor side)."""
    evidence, moved = {}, []
    for cls, row in ctx.summary.items():
        sh = row.get("shift")
        if not sh:
            continue
        evidence[f"{cls.lower()}_best_shift"] = sh
        if sh["shift_m"] >= XY_SHIFT_TOL and sh["gain"] >= XY_GAIN_MIN:
            moved.append((cls, sh))
    flag = any(math.hypot(a["dx"] - b["dx"], a["dy"] - b["dy"]) <= 0.2
               for i, (_, a) in enumerate(moved) for _, b in moved[i + 1:])
    if moved:
        evidence["classes_shifted"] = [c for c, _ in moved]
    if flag:
        evidence["suggested_dx"] = med([s["dx"] for _, s in moved], 2)
        evidence["suggested_dy"] = med([s["dy"] for _, s in moved], 2)
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW: a class whose along-road boxes mostly head against right-hand traffic while the Cars of
    the same lot do not. Cyclist reversed vs nearest Car (> 135 deg, 8 m) is reported as a second sign.
    Only a sign: confirm on camera (>= 2 boxes) before flipping a whole class."""
    evidence, flagged = {}, []
    car_share = (ctx.summary.get("Car", {}).get("traffic") or {}).get("share")
    evidence["car_against_traffic"] = ctx.summary.get("Car", {}).get("traffic")
    for cls, row in ctx.summary.items():
        tr = row["traffic"]
        key = cls.lower()
        if cls != "Car":
            evidence[f"{key}_against_traffic"] = tr
            evidence[f"{key}_peer_against_traffic_share"] = peer_median(ctx, cls, "traffic", "share")
            if "reversed_vs_car" in row:
                evidence[f"{key}_reversed_vs_car"] = row["reversed_vs_car"]
                evidence[f"{key}_peer_reversed_vs_car"] = peer_median(ctx, cls, "reversed_vs_car", "share")
        if tr["n"] >= 8 and tr["share"] >= YAW_WRONG_MIN and (
                cls == "Car" or car_share is None or tr["share"] - car_share >= YAW_GAP_MIN):
            flagged.append(cls)
    if flagged:
        evidence["classes"] = flagged
        evidence["suggested_dyaw"] = round(math.pi, 4)
    return {"flag": bool(flagged), "type": "L-YAW" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_ecodes(lot, ctx):
    """Never flags: share of boxes per E code from the box rules, for the report and the tickets."""
    counts = {}
    for b in lot:
        for code in b.get("codes", ()):
            counts[code] = counts.get(code, 0) + 1
    n = len(lot) or 1
    return {"flag": False, "type": "L-NONE",
            "evidence": {"n_boxes": len(lot), **{f"rate_{c}": round(k / n, 3) for c, k in sorted(counts.items())}}}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    loaded = {}
    # Pass 1: box rules and per-class summary of every lot.
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            box["codes"] = []
            for rule_name, rule in box_rules:
                codes = rule(box, ctx)
                box["codes"].extend(codes)
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name) for code in codes)
        ctx.summary = lot_summary(boxes, ctx)
        loaded[name] = (boxes, ctx)
    # Pass 2: lot rules, each lot compared with the other lots.
    for name, (boxes, ctx) in loaded.items():
        ctx.peers = {other: c.summary for other, (_, c) in loaded.items() if other != name}
        entries, quiet = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            else:
                quiet[rule_name] = result.get("evidence", {})
        if entries:
            for entry in entries:
                entry["evidence"]["other_rules"] = quiet
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": quiet}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
