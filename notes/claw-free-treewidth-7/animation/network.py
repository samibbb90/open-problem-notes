#!/usr/bin/env python3
"""The network of the film and its round trip, with a check of everything that the film says about them.

The network is a small example, built in the same way as the examples in Section 12 of the note:
1. Take a prism over a hexagon: an outer hexagon A0 ... A5, an inner one B0 ... B5, and the spokes Ai Bi.
2. Every edge of the prism is a point of the network.  Two points are linked if the edges share a corner.
3. Replace the points for the edges A0 A1 and A3 A4 by four points p0, p1, p2, p3 each.  All of them are
   linked with each other, except p0 and p3; p0 and p1 are linked with the neighbours of the old point at
   its first corner, p2 and p3 with those at its second corner.

    python3 animation/network.py          checks the example (less than a second)

The film (scene.py) takes everything from here.  Python 3.8 or later, nothing to install.
"""
from itertools import combinations


def network():
    """For every point the set of the points that it is linked with."""
    corners = {}
    for i in range(6):
        corners["outer", i] = {f"A{i}", f"A{(i+1) % 6}"}
        corners["inner", i] = {f"B{i}", f"B{(i+1) % 6}"}
        corners["spoke", i] = {f"A{i}", f"B{i}"}
    near = {x: {y for y in corners if y != x and corners[x] & corners[y]} for x in corners}
    for i in (0, 3):
        old = near.pop(("outer", i))
        first = {y for y in old if f"A{i}" in corners[y]}
        p = [("outer", i, h) for h in range(4)]
        for h in range(4):
            near[p[h]] = {p[g] for g in range(4) if g != h and {g, h} != {0, 3}} | (first if h < 2 else old - first)
        for y in old:
            near[y] = near[y] - {("outer", i)} | {q for q in p if y in near[q]}
    return near


def opposite(x):
    """The point on the opposite side: half a turn of the prism."""
    return (x[0], (x[1] + 3) % 6) + x[2:]


# The round trip.  Its second half is the first one after half a turn.
HALF = [("spoke", 5), ("outer", 5), ("outer", 0, 0), ("outer", 0, 1), ("spoke", 0), ("inner", 5),
        ("inner", 0), ("inner", 1), ("spoke", 1), ("outer", 0, 3), ("outer", 0, 2), ("outer", 1)]
TRIP = HALF + [opposite(x) for x in HALF]


def steps_from(start, near, removed=()):
    """How many links it takes to go from start to every point that can be reached without the removed points."""
    steps, todo = {start: 0}, [start]
    for x in todo:
        for y in sorted(near[x] - set(removed) - set(steps)):
            steps[y] = steps[x] + 1
            todo.append(y)
    return steps


def groups_like_a_tree(near, order):
    """A tree decomposition.  Remove the points in the given order; whenever a point goes, link its neighbours with each other.
    The group of a point is the point with its neighbours at that moment; the next group is that of the neighbour that goes first."""
    left, groups, following = {x: set(near[x]) for x in near}, {}, {}
    for x in order:
        groups[x] = left[x] | {x}
        following[x] = min(left[x], key=order.index, default=None)
        for y in left.pop(x):
            left[y] = (left[y] | groups[x]) - {x, y}
    return groups, following


def main():
    near = network()
    n = len(near)
    assert all(x not in near[x] and all(x in near[y] for y in near[x]) for x in near)
    print(f"{n} points, {sum(map(len, near.values())) // 2} links")

    triples = [three for x in near for three in combinations(sorted(near[x]), 3)]
    assert all(any(b in near[a] for a, b in combinations(three, 2)) for three in triples)
    print(f"rule 1: no claw; two are linked in each of the {len(triples)} groups of three neighbours of a point")

    cases = list(combinations(sorted(near), 3))
    for removed in cases:
        start = next(x for x in near if x not in removed)
        assert len(steps_from(start, near, removed)) == n - 3
    print(f"rule 2: still in one piece after removing any three points ({len(cases)} cases)")

    # Once around the ring.  A point must lie in groups that hang together: only one of them is followed by a group without the point.
    order = sorted(near, key=lambda x: ((x[1] + (x[0] != "spoke") / 2 - 2) % 6, x))
    groups, following = groups_like_a_tree(near, order)
    assert all(any({x, y} <= group for group in groups.values()) for x in near for y in near[x])
    assert all(sum(x in groups[g] and (following[g] is None or x not in groups[following[g]]) for g in groups) == 1 for x in near)
    size = max(map(len, groups.values()))
    assert [following[g] for g in groups].count(None) == 1 and size <= 8
    print(f"treewidth at most {size - 1}: {len(groups)} groups of at most {size} points, arranged like a tree")

    path = [("outer", 5), *[("outer", 0, h) for h in range(4)], ("outer", 1)]
    assert all((path[b] in near[path[a]]) == (b - a <= 2) for a, b in combinations(range(6), 2))
    print("not a line graph: it contains the pattern of six points from Section 12")

    assert len(TRIP) == n and set(TRIP) == set(near)
    assert all(y in near[x] for x, y in zip(TRIP, TRIP[1:] + TRIP[:1]))
    print(f"round trip: follows the links, visits each of the {n} points once, and comes back")
    print("PASS")


if __name__ == "__main__":
    main()
