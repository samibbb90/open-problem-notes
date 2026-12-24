#!/usr/bin/env python3
"""The shape and the solid of the film, and closed billiard paths in them.

    python3 animation/paths.py                      (Python 3.8 or later, nothing to install)

This is not part of the published note, and it does not check the proof.  It computes the three paths of the film,
tests the law of reflection at every bounce, and then looks for more closed paths in the solid.  It does not find all of them.

The solid is given by the distance from its centre to the plane that touches it on the side of the direction
u = (x, y, z), a vector of length 1.  This distance is 1/2 + K x y z, and 1/2 - K x y z for the opposite direction.
So these two planes always have the distance 1: the solid has the width 1 in every direction.

The flat shape of the film is the outline of this solid, seen in the direction (1, 1, 1); its touching lines have the
distance 1/2 + cos(3 t)/20 from the centre.  The points of this outline lie in one plane.  So the shape is also a slice of
the solid, and a billiard path in the shape is a billiard path in the solid.
"""
import random
from math import cos, dist, radians, sin, sqrt

K = 0.05 * 4 * 1.5**1.5                             # 0.367...; the solid is convex as long as K < 0.459


def touch(u):
    """The point where the plane on the side of the direction u touches the solid."""
    x, y, z = u
    q = 2 * K * x * y * z
    return x / 2 + K * y * z - q * x, y / 2 + K * x * z - q * y, z / 2 + K * x * y - q * z


def flat(angle):
    """The directions at a right angle to (1, 1, 1).  The shape has its three round corners at 0, 120 and 240 degrees."""
    c, s = cos(radians(angle)) / sqrt(6), sin(radians(angle)) / sqrt(2)
    return 2 * c, s - c, -s - c


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def follow(directions):
    """Follow a closed path from touch(directions[0]) to touch(directions[1]) and so on, back to the start, with speed 1.
    Returns the sides of the path and, for every bounce, the change of the velocity (before minus after)."""
    points = [touch(u) for u in directions]
    ends = list(zip(points, points[1:] + points[:1]))
    sides = [max(dist(p, q), 1e-12) for p, q in ends]
    velocity = [[(b - a) / side for a, b in zip(p, q)] for (p, q), side in zip(ends, sides)]
    return sides, [[a - b for a, b in zip(velocity[i - 1], velocity[i])] for i in range(len(points))]


def error(directions):
    """The law of reflection: at a bounce the velocity changes at a right angle to the wall, that is, by a positive
    multiple of the direction u.  This is equation (1) of the note.  Returns the largest error of all bounces."""
    worst = 0
    for u, change in zip(directions, follow(directions)[1]):
        push = dot(u, change)
        worst = max(worst, dist(change, [push * a for a in u]) if push > 1e-6 else 9)
    return worst


# ---- the three paths of the film -------------------------------------------------------------------
def four_flat_sides():
    """A path that meets each of the four flatter sides of the solid once.  Its directions are (s, s, t), (-s, s, -t),
    (-s, -s, t) and (s, -s, -t).  Then the law of reflection is one equation for t; it is solved by halving."""
    low, high = -0.6, 0.0
    for _ in range(60):
        t = (low + high) / 2
        low, high = (t, high) if t / 2 + K * (1 - 3 * t**2 + t**4) < 0 else (low, t)
    s = sqrt((1 - t * t) / 2)
    return [(s, s, t), (-s, s, -t), (-s, -s, t), (s, -s, -t)]


TWO = [flat(-70), flat(110)]                        # back and forth; every other direction does it as well
THREE = [flat(60), flat(180), flat(300)]            # through the middles of the three flatter sides of the shape
FOUR = four_flat_sides()                            # not in one plane


# ---- a search for more closed paths ----------------------------------------------------------------
def unit(a):
    return [x / sqrt(dot(a, a)) for x in a]


def across(u):
    """Two directions at a right angle to u and to each other."""
    x, y, z = u
    a = unit([0, z, -y] if abs(x) < 0.7 else [z, 0, -x])
    return a, [y * a[2] - z * a[1], z * a[0] - x * a[2], x * a[1] - y * a[0]]


def misses(directions):
    """Two numbers for every bounce; the path obeys the law of reflection if all of them are 0."""
    return [dot(change, a) for u, change in zip(directions, follow(directions)[1]) for a in across(u)]


def moved(directions, step):
    return [unit([x + step[2 * i] * a + step[2 * i + 1] * b for x, a, b in zip(u, *across(u))])
            for i, u in enumerate(directions)]


def solve(matrix, right):
    """A system of linear equations (Gauss)."""
    rows, n = [row + [b] for row, b in zip(matrix, right)], len(right)
    for i in range(n):
        best = max(range(i, n), key=lambda k: abs(rows[k][i]))
        rows[i], rows[best] = rows[best], rows[i]
        for k in range(i + 1, n):
            factor = rows[k][i] / rows[i][i]
            rows[k] = [a - factor * b for a, b in zip(rows[k], rows[i])]
    result = [0] * n
    for i in reversed(range(n)):
        result[i] = (rows[i][n] - dot(rows[i][i + 1:n], result[i + 1:])) / rows[i][i]
    return result


def find_path(bounces, chance):
    """Start with random directions and correct them (method of Levenberg and Marquardt).  Often this leads to nothing."""
    path, damping = [unit([chance.gauss(0, 1) for _ in range(3)]) for _ in range(bounces)], 0.01
    now = misses(path)
    for _ in range(60):
        columns = []
        for j in range(2 * bounces):
            step = [1e-7 * (i == j) for i in range(2 * bounces)]
            columns.append([(b - a) / 1e-7 for a, b in zip(now, misses(moved(path, step)))])
        square = [[dot(a, b) + damping * (a is b) for b in columns] for a in columns]
        better = moved(path, solve(square, [-dot(a, now) for a in columns]))
        then = misses(better)
        if dot(then, then) < dot(now, now):
            path, now, damping = better, then, damping / 10
        else:
            damping *= 8
        if max(map(abs, now)) < 1e-11 or damping > 1e6:
            break
    return path if error(path) < 1e-9 and min(follow(path)[0]) > 1e-3 else None


def main():
    print("The paths of the film (1 is the width of the solid)")
    for path in (TWO, THREE, FOUR):
        print(f"  {len(path)} bounces: length {sum(follow(path)[0]):.6f}, largest error in the law of reflection {error(path):.0e}")
    print("More closed paths in the solid, from 80 random starts each")
    shortest, chance = 9, random.Random(1)
    for bounces in (3, 4, 5, 6):
        found = [path for path in (find_path(bounces, chance) for _ in range(80)) if path]
        lengths = sorted({round(sum(follow(path)[0]), 5) for path in found})
        shortest = min(shortest, *lengths)
        print(f"  {bounces} bounces: found {len(lengths):2} different lengths, the shortest of them {lengths[0]:.5f}")
    print("None of them is as short as 2" if shortest > 2 else f"A PATH OF LENGTH {shortest}: please report it")


if __name__ == "__main__":
    main()
