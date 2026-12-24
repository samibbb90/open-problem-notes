#!/usr/bin/env python3
"""The numbers in the film: shortest ways over the bent cube in dimensions 3, 4, 5 and 6.

The bent cube is X = {x : |x_i| + phi(x without x_i)/10 <= 1 for i = 1, ..., n}, where phi(z) is the mean of |<s,z>| over all sign
vectors s = (+-1, ..., +-1).  For n = 6 it is the example of the note, for n = 3 it is the body in the film.

1. A point x whose largest coordinate (in absolute value) is x_i lies, after scaling, on the face with the normal vector +-e_i + b/10.
   Here b is the mean of the vectors sgn<s,z>*s, and z is x without x_i (formula (9) of the note).  The program takes all points x with
   coordinates from -3 to 3.  This gives all faces: for n = 6 they are compared with the published list, and for a smaller n this
   follows if one adds zeros to x.
2. Two faces of one side are neighbours if b changes by one term, that is, by +-4/2^(n-1)*s (formula (11)).  Two faces of different
   sides are neighbours if they belong to the same point x, with two largest coordinates.
3. A step costs the angle between the two normal vectors.  Dijkstra's algorithm finds the cheapest way from the side x_1 < 0 to x_1 > 0.

    python3 animation/paths.py             prints the table (5 seconds; Python 3.8 or later, nothing to install)
    python3 animation/paths.py --save      also writes data.json, which scene.py reads
"""
import heapq
import json
import sys
from itertools import combinations, product
from math import atan2, degrees, pi, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def bent_cube(n):
    """All faces {normal vector: side} and all neighbours {normal vector: set of normal vectors}.
    The vectors are multiplied by 10*2^(n-2) and are integers.  A side is a pair (i, is x_i positive?)."""
    signs = [(1, *s) for s in product((1, -1), repeat=n-2)]              # s and -s count together

    def face(x, i):
        z, b = x[:i] + x[i+1:], [0]*(n-1)
        for s in signs:
            value = dot(s, z)
            if value == 0:
                return None                                             # x lies on the border of two faces
            b = [c + (e if value > 0 else -e) for c, e in zip(b, s)]
        return (*b[:i], 10*len(signs)*(1 if x[i] > 0 else -1), *b[i:])

    side, near = {}, {}
    for x in product(range(-3, 4), repeat=n):
        largest, here = max(map(abs, x)), []
        for i in range(n) if largest else ():
            normal = face(x, i) if abs(x[i]) == largest else None
            if normal:
                side[normal] = (i, x[i] > 0)
                near.setdefault(normal, set())
                here.append(normal)
        for a, b in combinations(here, 2):
            near[a].add(b)
            near[b].add(a)
    for normal, (i, _) in side.items():
        for s, sign in product(signs, (2, -2)):
            other = tuple(c + sign*e for c, e in zip(normal, (*s[:i], 0, *s[i:])))
            if side.get(other) == side[normal]:
                near[normal].add(other)
    return side, near


def angle(a, b):
    return atan2(sqrt(dot(a, a)*dot(b, b) - dot(a, b)**2), dot(a, b))


def shortest_way(side, near):
    """Dijkstra's algorithm.  Returns the normal vectors of the faces on a shortest way between the two sides with i = 0."""
    known = {normal: (0.0, None) for normal in side if side[normal] == (0, False)}
    queue = [(0.0, normal) for normal in sorted(known)]
    while queue:
        length, normal = heapq.heappop(queue)
        if length > known[normal][0]:
            continue
        if side[normal] == (0, True):
            way = [normal]
            while known[way[0]][1]:
                way.insert(0, known[way[0]][1])
            return way
        for other in sorted(near[normal]):
            new = length + angle(normal, other)
            if other not in known or new < known[other][0]:
                known[other] = (new, normal)
                heapq.heappush(queue, (new, other))


def compare_with_the_note(side, near):
    """For n = 6: are these the 22,584 faces of the published example, and the 85,980 pairs of neighbours?"""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE.parent/"zenodo"))
    from check_polytope import EXPECT, PATTERNS, orbit
    published = {tuple(2*c for c in w) for pattern in PATTERNS for w in orbit(pattern)}
    if set(side) != published or sum(map(len, near.values())) != 2*EXPECT["pairs"]:
        sys.exit("FAIL: this is not the example of the note")


def main():
    data = {}
    print("dimension   faces   angles on a shortest way         sum")
    for n in (3, 4, 5, 6):
        side, near = bent_cube(n)
        if n == 6:
            compare_with_the_note(side, near)
        way = shortest_way(side, near)
        steps = [angle(a, b) for a, b in zip(way, way[1:])]
        large, small = [a for a in steps if a > 1], [a for a in steps if a < 1]
        print("%5d %11s   2 x %.3f + %d x %.3f degrees   %.2f degrees = pi %+.4f"
              % (n, format(len(side), ","), degrees(sum(large)/2), len(small), degrees(sum(small)/len(small)),
                 degrees(sum(steps)), sum(steps) - pi))
        data[n] = {"faces": len(side), "pairs": sum(map(len, near.values()))//2, "scale": 10*2**(n-2),
                   "normals": way, "degrees": [round(degrees(a), 9) for a in steps]}
    if "--save" in sys.argv[1:]:
        lines = ",\n".join(' "%d": %s' % (n, json.dumps(row)) for n, row in data.items())
        (HERE/"data.json").write_text("{\n" + lines + "\n}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
