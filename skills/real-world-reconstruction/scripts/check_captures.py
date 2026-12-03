#!/usr/bin/env python3
"""Compare before/after camera metadata in a JSON capture ledger (X/Z ground, Y up, metres)."""
import argparse
import json
import math
from pathlib import Path
import sys


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"Expected a finite number, got {value!r}")
    return value


def vector(value, size):
    if not isinstance(value, list) or len(value) != size:
        raise ValueError(f"Expected an array of {size} numbers")
    return tuple(map(number, value))


def camera(frame, walking):
    eye = vector(frame["eye_m"], 3)
    target = vector(frame["look_at_m"], 3)
    delta = tuple(b - a for a, b in zip(eye, target))
    length = math.hypot(*delta)
    if length == 0:
        raise ValueError("Look-at point coincides with the camera")
    vfov = number(frame["vertical_fov_deg"])
    if not 0 < vfov < 180:
        raise ValueError("Vertical FOV must be between 0 and 180 degrees")
    viewport = vector(frame["viewport_px"], 2)
    if any(v < 1 or v != int(v) for v in viewport):
        raise ValueError("Viewport must have positive integer dimensions")
    height = eye[1] - number(frame["surface_y_m"]) if walking else eye[1]
    return eye, height, tuple(d / length for d in delta), vfov, viewport


def check(rows, metres, degrees):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty JSON list of capture pairs")
    ids, problems = set(), []
    for index, row in enumerate(rows):
        name = f"row {index + 1}"
        try:
            name = row["id"]
            if not isinstance(name, str) or not name.strip() or name in ids:
                raise ValueError("Expected a unique non-empty string ID")
            ids.add(name)
            mode = row["mode"]
            if mode not in ("walking", "fixed"):
                raise ValueError("Mode must be walking or fixed")
            a, b = [camera(row[side], mode == "walking") for side in ("before", "after")]
            horizontal = math.hypot(a[0][0] - b[0][0], a[0][2] - b[0][2])
            # Unit-vector chord is stable for tiny angular differences.
            angle = math.degrees(2 * math.asin(min(1, math.dist(a[2], b[2]) / 2)))
            for label, gap, limit in [("horizontal metres", horizontal, metres),
                                      ("eye height metres", abs(a[1] - b[1]), metres),
                                      ("view angle degrees", angle, degrees),
                                      ("vertical FOV degrees", abs(a[3] - b[3]), degrees)]:
                if gap > limit:
                    problems.append(f"{name}: {label} differ by {gap:.5g} (limit {limit:g})")
            if a[4] != b[4]:
                problems.append(f"{name}: viewport changed")
        except (KeyError, TypeError, ValueError) as error:
            problems.append(f"{name}: invalid capture: {error}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--metres", type=float, default=.03, help="Position tolerance (default 0.03 m)")
    parser.add_argument("--degrees", type=float, default=.10, help="Angle tolerance (default 0.10°)")
    args = parser.parse_args()
    if any(not math.isfinite(v) or v < 0 for v in (args.metres, args.degrees)):
        parser.error("Tolerances must be finite and nonnegative")
    try:
        rows = json.loads(args.ledger.read_text(encoding="utf-8"))
        issues = check(rows, args.metres, args.degrees)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"{len(rows)} capture pair(s) matched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
