#!/usr/bin/env python3
"""Where the gaps between the points are, and how deep they are.

A gap is a spot of the ball that is equally far from three points and has no nearer point.  Its depth is
this distance, as an angle.  When equal caps grow around the points, the deepest gaps are covered last, so
their depth is the covering radius.  There is one gap for every triangle of the convex hull.

    python3 animation/gaps.py          the gaps of the arrangement of 62 points
    python3 animation/gaps.py 96       the same for 63, 65, 67, 81 or 96 points

Points and triangles are read from the published files; the gaps are tested and sorted with exact fractions.
The animation (scene.py) takes everything from here.  Python 3.8 or later, nothing to install.
"""
import sys
from fractions import Fraction
from math import acos, degrees, sqrt
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "unpacked/sphere_coverings_6_records_v1/certificates"


def rows(name, separator=None):
    return [line.split(separator) for line in (DATA / name).read_text(encoding="utf-8").splitlines()]


def points(n):
    """The n published points; every coordinate is an exact fraction."""
    return [tuple(Fraction(c) for c in row) for row in rows(f"exact/N{n}_points_exact.txt", ",")]


def listed_before(n):
    """The value of the record table on 23 December 2026 as text, for example 16.4906597°."""
    return next(row[1].strip() for row in rows("table_values_2026-12-23.txt", "|") if row[0].strip() == str(n))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def gaps(n):
    """All gaps, the deepest first: (exact squared cosine of the depth, direction of the spot, three points)."""
    p, found = points(n), []
    for i, j, k in (map(int, row) for row in rows(f"triangles/N{n}_triangles.txt")):
        u, v = [b - a for a, b in zip(p[i], p[j])], [b - a for a, b in zip(p[i], p[k])]
        spot = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        if dot(spot, p[i]) < 0:
            spot = [-c for c in spot]
        height = dot(spot, p[i])
        if any(dot(spot, q) > height for q in p):
            raise SystemExit(f"a point is nearer to the spot between {i}, {j} and {k}: this is not a gap")
        found.append((height ** 2 / dot(spot, spot), spot, (i, j, k)))
    return sorted(found, key=lambda gap: gap[0])        # a smaller cosine means a larger angle


def depth(squared_cosine):
    """The depth in degrees."""
    return degrees(acos(sqrt(squared_cosine)))


def main():
    n = sys.argv[1] if len(sys.argv) > 1 else "62"
    if n not in ("62", "63", "65", "67", "81", "96"):
        raise SystemExit("the note has arrangements of 62, 63, 65, 67, 81 and 96 points")
    found = gaps(n)
    depths = [depth(gap[0]) for gap in found]
    ties = [d for d in depths if depths[0] - d < 1e-12]
    print(f"{n} points, {len(found)} gaps")
    print(f"{len(ties)} gaps are {depths[0]:.10f} degrees deep (they differ by less than 1e-12 degrees)")
    print("in exact fractions, the deepest of them lies between the points {}, {} and {} (counted from 0)".format(*sorted(found[0][2])))
    print(f"the other {len(found) - len(ties)} gaps are {depths[-1]:.4f} to {depths[len(ties)]:.4f} degrees deep")


if __name__ == "__main__":
    main()
