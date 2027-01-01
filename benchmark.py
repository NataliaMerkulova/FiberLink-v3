"""Replay the exterior-only comparison on six pinned, local AFV v2 tiles.

Usage: python -B benchmark.py ../assets
The output contains aggregate measurements only. No downloads, edits or joins.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sqlite3

import numpy as np

from caution import shortlist
from exterior import visible
from masked import compare
from strictview import afv, digest, nearby

METHODS = ("combined", "two_way", "shortlist")
PINS = Path(__file__).with_name("pins.json")


def origin(path, pin):
    """Verify the input before opening SQLite and return its native XYZ origin."""
    if path.stat().st_size != pin["size"] or digest(path) != pin["sha256"]:
        raise ValueError(f"Input does not match pins.json: {path.name}")
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        meta = {k: json.loads(v) for k, v in db.execute("SELECT key,value FROM metadata")}
        if meta["frame"]["vc_open_data_coordinate_space"] != pin["frame"]:
            raise ValueError("Unexpected coordinate frame")
        low, high = np.array(meta["tile_box_zyx"]).reshape(3, 2)[::-1].T
        if not np.all(high - low == 4096):
            raise ValueError("Expected a complete 4096-cubed native tile")
        return low
    finally:
        db.close()


def windows(curves, z, start):
    """Use exterior geometry alone for sampling, aperture assignment and order."""
    banks = defaultdict(lambda: [[], []])
    for source, curve in enumerate(curves):
        for side, sign in enumerate((-1, 1)):
            for arm, _ in visible(curve, z, sign):
                cell = np.floor((arm[0] - start[:2]) / 256).astype(int)
                if np.any(cell < 0) or np.any(cell >= 16):
                    continue
                if nearby(arm[0], start[:2] + 128 + cell * 256):
                    banks[tuple(cell)][side].append((arm, source))
    for sides in banks.values():
        for side in sides:
            side.sort(key=lambda item: tuple(item[0].flat))
    return banks


def predict(banks):
    """No source identities, hidden vertices or reference paths enter compare()."""
    decisions = {}
    for cell, (lower, upper) in banks.items():
        if not lower or not upper:
            continue
        left, right = [a for a, _ in lower], [b for b, _ in upper]
        candidates = compare(left, right)
        candidates["shortlist"] = shortlist(left, right)
        if candidates["accepted"] or not candidates["no_match"]:
            raise ValueError("Expected unaccepted proposals with abstention")
        decisions[cell] = candidates
    return decisions


def ordered_reference(curve, z):
    """Require a unique traversal at every integer level from z-32 to z+32."""
    planes = z + np.arange(-32, 33)
    depth = curve[:, 2]
    lo = np.minimum(depth[:-1], depth[1:])[:, None]
    hi = np.maximum(depth[:-1], depth[1:])[:, None]
    segment, level = np.where((lo <= planes) & (planes < hi))
    if len(segment) != len(planes) or len(np.unique(level)) != len(planes):
        return None
    segment = segment[np.argsort(level)]
    frac = (planes - depth[segment]) / (depth[segment + 1] - depth[segment])
    step = np.diff(segment + frac)
    if not (np.all(step > 0) or np.all(step < 0)):
        return None
    a = curve[segment, :2]
    b = curve[segment + 1, :2]
    return (a + frac[:, None] * (b - a))[9:56]


def full_match(predicted, lower, upper, truth, curve, z):
    """Score all hidden integer planes and the original vertices in between."""
    if np.max(np.linalg.norm(np.asarray(predicted) - truth, axis=1)) > 12:
        return False
    hidden = curve[np.abs(curve[:, 2] - z) < 24]
    t = (hidden[:, 2:3] - z + 24) / 48
    xy = lower[0] + (3*t**2 - 2*t**3) * (upper[0] - lower[0])
    xy += 6*t*(1-t)*((1-t)*(lower[0]-lower[8]) + t*(upper[0]-upper[8]))
    return bool(np.all(np.linalg.norm(xy - hidden[:, :2], axis=1) <= 12))


def score(curves, z, start):
    """Fix the full panel's predictions before inspecting any reference identity."""
    banks = windows(curves, z, start)
    predictions = predict(banks)
    count = Counter(apertures=256, empty_side=256-len(predictions))
    for cell, decisions in predictions.items():
        lower, upper = banks[cell]
        sides = (lower, upper)
        frequency = [Counter(k for _, k in side) for side in sides]
        paths = {tuple(p["pair"]): p["xy"] for p in decisions["two_way"]}
        pairs = {"combined": set(map(tuple, decisions["combined"])), "two_way": set(paths)}
        pairs["shortlist"] = set(decisions["shortlist"])
        if not pairs["combined"] <= pairs["shortlist"] <= pairs["two_way"]:
            raise ValueError("Combined baseline includes an unexpected extra pair")
        for i, j in np.ndindex(len(lower), len(upper)):
            a, key = lower[i]
            b, other = upper[j]
            pair = (i, j)
            if key != other:
                for method in METHODS:
                    count[method + "_different_id"] += int(pair in pairs[method])
                continue
            curve = curves[key]
            truth = ordered_reference(curve, z)
            if truth is None or any(f[key] != 1 for f in frequency):
                count["unscored_same_id_pairs"] += 1
                continue
            count["eligible"] += 1
            fits = pair in paths and full_match(paths[pair], a, b, truth, curve, z)
            hit = {}
            for method in METHODS:
                offered = pair in pairs[method]
                hit[method] = offered and fits
                count[method + "_full"] += int(hit[method])
                count[method + "_held"] += int(not offered)
                count[method + "_position_miss"] += int(offered and not fits)
            count["gains"] += int(hit["two_way"] and not hit["combined"])
            count["losses"] += int(hit["combined"] and not hit["two_way"])
            count["shortlist_gains"] += int(hit["shortlist"] and not hit["combined"])
            count["shortlist_losses"] += int(hit["combined"] and not hit["shortlist"])
    return count


def report(count):
    result = {key: count[key] for key in
              ("apertures", "empty_side", "eligible", "unscored_same_id_pairs", "gains", "losses")}
    for method in METHODS:
        result[method] = {key: count[method + "_" + key] for key in
                          ("full", "held", "position_miss", "different_id")}
    result["shortlist"]["gains"] = count["shortlist_gains"]
    result["shortlist"]["losses"] = count["shortlist_losses"]
    return result


def measure(tile, pin, depths=(1024, 2048, 3072)):
    """Return additive statistics for Z offsets relative to the tile origin."""
    path = Path(tile)
    start = origin(path, pin)
    depths = tuple(depths)
    if not depths or len(set(depths)) != len(depths) or any(
            not isinstance(d, (int, np.integer)) or not 40 <= d < 4056 for d in depths):
        raise ValueError("Use distinct integer depths with space for exterior arms")
    count = Counter()
    for delta in depths:
        z = int(start[2] + delta)
        curves = list(afv(path, pin["sha256"], z))
        count.update(score(curves, z, start))
    return count


def run(folder, pins_path=PINS, depths=(1024, 2048, 3072)):
    pins = json.loads(Path(pins_path).read_text(encoding="utf-8"))
    if not pins or len({p["sha256"] for p in pins}) != len(pins):
        raise ValueError("Expected distinct pinned tiles")
    if Path(pins_path).resolve() == PINS.resolve() and len(pins) != 6:
        raise ValueError("Expected six tiles for the bundled comparison")
    totals = defaultdict(Counter)
    for pin in pins:
        path = folder / Path(pin["url"]).name
        totals[pin["frame"].split("/")[0]].update(measure(path, pin, depths))
    return {scan: report(count) for scan, count in sorted(totals.items())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local folder containing the six pinned AFV tiles")
    parser.add_argument("--pins", type=Path, default=PINS, help="Alternative JSON manifest")
    parser.add_argument("--depths", type=int, nargs="+", default=(1024, 2048, 3072),
                        help="Alternative native offsets from tile origin")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.folder, args.pins, args.depths), indent=2, allow_nan=False))
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))
