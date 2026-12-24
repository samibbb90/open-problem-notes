#!/usr/bin/env python3
"""Checks the example that the animation shows (data.json).  The example is ours; no proof in the published note depends on it.

usage:  python3 check_example.py        (standard library only; about two seconds)
The last line is PASS (exit status 0) or FAIL (exit status 1).

A curve in space is a closed polygon.  Its crossings in the picture are computed from the coordinates; the strand with the larger z is
the upper one.  They are written as a planar diagram code: the edges between crossings are numbered along the knot, and every crossing
is the list of its four edges, counterclockwise, beginning with the lower strand that comes in.

1. The start is the knot 8_5: three columns with 3, 2 and 3 crossings, and the Jones polynomial that the Knot Atlas gives for 8_5.
2. The start needs three bridges.  The arcs of the picture are labelled with exchanges of two of the numbers 1, 2, 3, 4.  At every
   crossing the lower strand changes its label from a to o*a*o, where o is the label of the upper strand.  These labels define a map
   from the knot group.  If two bridges were enough, two labels would generate all of them.  But two exchanges generate at most 6
   permutations, and the labels generate all 24.  The picture itself has three highest points, so three bridges are enough.
3. The 4-move changes only the left column, from 3 to -1 half twists: four half twists.
4. The motion of the string starts at the curve after the 4-move.  Between two stored moments all corners move on straight lines at
   constant speed.  At no time do two edges of the polygon meet.  So the string never passes through itself.
5. The last curve has no crossings.  So the knot after the 4-move is the unknot.
"""
import itertools
import json
import math
import os
import sys

JONES_8_5 = [1, -1, 3, -3, 3, -4, 3, -2, 1]       # coefficients of t^0, ..., t^8, from katlas.org/wiki/8_5


def need(condition, text):
    if not condition:
        print("problem: " + text)
        print("FAIL")
        sys.exit(1)


# ------------------------------------------------------------------------------------------------------------- diagrams
def diagram(p):
    """The planar diagram code of a closed polygon, and the sign of each crossing."""
    n, found = len(p), []
    for i in range(n):
        a, b = p[i], p[(i+1) % n]
        for j in range(i+2, n - (i == 0)):
            c, d = p[j], p[(j+1) % n]
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]):
                continue
            det = (b[0]-a[0])*(d[1]-c[1])-(b[1]-a[1])*(d[0]-c[0])
            if det == 0:
                continue
            s = ((c[0]-a[0])*(d[1]-c[1])-(c[1]-a[1])*(d[0]-c[0]))/det
            t = ((c[0]-a[0])*(b[1]-a[1])-(c[1]-a[1])*(b[0]-a[0]))/det
            if 0 <= s < 1 and 0 <= t < 1:
                gap = a[2]+s*(b[2]-a[2])-c[2]-t*(d[2]-c[2])
                need(abs(gap) > 0.05, "a crossing without a clear upper strand")
                found.append((i+s, j+t, 1 if det > 0 else -1) if gap > 0 else (j+t, i+s, -1 if det > 0 else 1))
    visits = sorted([(over, k, 1) for k, (over, under, sign) in enumerate(found)]
                    + [(under, k, 0) for k, (over, under, sign) in enumerate(found)])
    edge = {(k, upper): number for number, (_, k, upper) in enumerate(visits, 1)}          # the edge that comes in
    after = lambda e: e % len(visits)+1
    code = []
    for k, (_, _, sign) in enumerate(found):
        u, o = edge[k, 0], edge[k, 1]
        code.append((u, after(o), after(u), o) if sign > 0 else (u, o, after(u), after(o)))
    order = sorted(range(len(code)), key=lambda k: code[k])
    return [code[k] for k in order], [found[k][2] for k in order]


def jones(code, signs):
    """Coefficients {power of t: coefficient} of the Jones polynomial, by the state sum of the Kauffman bracket."""
    total, edges = {}, sorted({e for x in code for e in x})
    for state in itertools.product((0, 1), repeat=len(code)):
        parent = {e: e for e in edges}

        def root(e):
            while parent[e] != e:
                e = parent[e]
            return e
        circles = len(edges)
        for (a, b, c, d), s in zip(code, state):
            for x, y in (((a, b), (c, d)) if s == 0 else ((a, d), (b, c))):
                x, y = root(x), root(y)
                if x != y:
                    parent[x] = y
                    circles -= 1
        circles = max(circles, 1)
        for k in range(circles):                                        # A^(#0-#1) * (-A^2-A^-2)^(circles-1)
            power = len(code)-2*sum(state)+2*(circles-1)-4*k
            total[power] = total.get(power, 0)+(-1)**(circles-1)*math.comb(circles-1, k)
    writhe, result = sum(signs), {}
    for power, c in total.items():
        if c:
            need((power-3*writhe) % 4 == 0, "bad power in the Jones polynomial")
            result[(3*writhe-power)//4] = c*(-1)**(writhe % 2)
    return result


# ------------------------------------------------------------------------------------------------------------- labels
def times(p, q):
    return tuple(p[i] for i in q)


def generated(some):
    """All products of these permutations."""
    group, todo = {(0, 1, 2, 3)}, [(0, 1, 2, 3)]
    for p in todo:
        for q in some:
            r = times(p, q)
            if r not in group:
                group.add(r)
                todo.append(r)
    return group


def labels(code):
    """Labels for the edges of the diagram that satisfy the rule at every crossing and generate all 24 permutations."""
    exchanges = [tuple(j if k == i else i if k == j else k for k in range(4)) for i, j in itertools.combinations(range(4), 2)]
    need(max(len(generated([p, q])) for p in exchanges for q in exchanges) == 6, "two exchanges generate at most 6 permutations")

    def extend(label):
        label = dict(label)
        while True:                                                     # consequences of the labels chosen so far
            size = len(label)
            for u, x, v, y in code:
                for a, b in ((x, y), (y, x)):                           # the upper strand keeps its label
                    if a in label and label.setdefault(b, label[a]) != label[a]:
                        return None
                if x in label:
                    for a, b in ((u, v), (v, u)):
                        if a in label:
                            new = times(times(label[x], label[a]), label[x])
                            if label.setdefault(b, new) != new:
                                return None
            if len(label) == size:
                break
        free = [e for x in code for e in x if e not in label]
        if not free:
            return label if len(generated(set(label.values()))) == 24 else None
        for p in exchanges:
            full = extend({**label, free[0]: p})
            if full:
                return full
        return None
    return extend({})


# ------------------------------------------------------------------------------------------------------------- the motion
def distance(a, b, c, d):
    """Distance of the segments ab and cd in space."""
    u, v, w = [y-x for x, y in zip(a, b)], [y-x for x, y in zip(c, d)], [x-y for x, y in zip(a, c)]
    dot = lambda p, q: p[0]*q[0]+p[1]*q[1]+p[2]*q[2]
    uu, uv, vv, uw, vw = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
    det, best = uu*vv-uv*uv, math.inf
    clip = lambda x: min(1.0, max(0.0, x))
    first = [0.0, 1.0]+([clip((uv*vw-vv*uw)/det)] if det > 1e-12 else [])
    for s in first:                                                     # best t for some s, then best s for this t
        t = clip((uv*s+vw)/vv)
        s = clip((uv*t-uw)/uu)
        best = min(best, math.dist([w[k]+s*u[k] for k in range(3)], [t*v[k] for k in range(3)]))
    return best


def step(p, q):
    """Do the edges of the closed polygon stay apart while every corner moves from p[i] to q[i] on a straight line at constant speed?
    Returns the smallest measured distance of two edges that are more than one unit apart along the string."""
    n, smallest = len(p), math.inf
    unit = n/sum(math.dist(p[i-1], p[i]) for i in range(n))              # number of edges in one unit of length
    at = lambda i, s: [x+s*(y-x) for x, y in zip(p[i], q[i])]
    move = [[y-x for x, y in zip(a, b)] for a, b in zip(p, q)]
    speed = [math.dist(a, b) for a, b in zip(p, q)]
    middle = [[(x+y)/2 for x, y in zip(p[i], p[(i+1) % n])] for i in range(n)]
    size = [math.dist(p[i], p[(i+1) % n])/2+max(speed[i], speed[(i+1) % n]) for i in range(n)]
    for i in range(n):                                                  # neighbours: the angle between them stays below 90 degrees
        a, b, c = p[i-1], p[i], p[(i+1) % n]
        e, f = [y-x for x, y in zip(a, b)], [y-x for x, y in zip(b, c)]
        de, df = [y-x for x, y in zip(move[i-1], move[i])], [y-x for x, y in zip(move[i], move[(i+1) % n])]
        c0, c1, c2 = (sum(x*y for x, y in zip(e, f)), sum(x*y for x, y in zip(e, df))+sum(x*y for x, y in zip(de, f)),
                      sum(x*y for x, y in zip(de, df)))
        times_ = [0.0, 1.0]+([-c1/(2*c2)] if c2 and 0 < -c1/(2*c2) < 1 else [])
        need(min(c0+c1*s+c2*s*s for s in times_) > 0, "the string has a sharp corner")
    for i in range(n):
        mi, si, i1 = middle[i], size[i], (i+1) % n
        for j in range(i+2, n-(i == 0)):
            if math.dist(mi, middle[j]) > si+size[j]+0.3:               # far away during the whole step
                continue
            j1 = (j+1) % n
            relative = max(math.dist(move[a], move[b]) for a in (i, i1) for b in (j, j1))
            todo = [(0.0, 1.0)]
            while todo:                                                 # the distance changes by at most relative*time
                s, t = todo.pop()
                m = (s+t)/2
                d = distance(at(i, m), at(i1, m), at(j, m), at(j1, m))
                if unit < j-i < n-unit:
                    smallest = min(smallest, d)
                if d <= relative*(t-s)/2:
                    need(t-s > 1e-6, "two parts of the string meet")
                    todo += [(s, m), (m, t)]
    return smallest


# ------------------------------------------------------------------------------------------------------------- the check
def main():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")) as f:
        data = json.load(f)
    c = data["column"]
    fixed = [[[x/1000 for x in point] for point in piece] for piece in data["fixed"]]
    motion = [[[x/1000 for x in point] for point in moment] for moment in data["motion"]]

    def strand(half_twists, side, n=80):
        """A strand of the left column from top to bottom, as in scene.py."""
        angle = lambda s: math.pi*half_twists*s
        return [[c["axis"][0]+side*c["half_width"]*math.cos(angle(k/n)), c["top"]+(c["bottom"]-c["top"])*k/n,
                 side*c["half_width"]*math.sin(angle(k/n))] for k in range(n+1)]

    def closed(half_twists):
        pieces = [strand(half_twists, -1), fixed[0], strand(half_twists, 1), fixed[1]]
        for a, b in zip(pieces, pieces[1:]+pieces[:1]):
            need(math.dist(a[-1], b[0]) < 0.002, "the pieces of the string do not fit together")
        return [point for piece in pieces for point in piece[:-1]]

    def show(code):
        return " ".join("X[%d,%d,%d,%d]" % x for x in code)

    # 1. the knot
    start, end = closed(c["half_twists_before"]), closed(c["half_twists_after"])
    code, signs = diagram(start)
    need(len(code) == 8 and jones(code, signs) == dict(enumerate(JONES_8_5)), "the start is not 8_5")
    print("start: 8 crossings, Jones polynomial of the knot 8_5")
    print("       " + show(code))

    # 2. three bridges
    label = labels(code)
    need(label is not None, "no labels with 24 products")
    name = lambda p: "(%s)" % "".join(str(k+1) for k in range(4) if p[k] != k)
    arcs = sorted({name(label[x]) for u, x, v, y in code})
    n = len(start)
    tops = sum(start[i][1] >= start[i-1][1] and start[i][1] > start[(i+1) % n][1] for i in range(n))
    need(tops == 3, "number of highest points")
    print("       labels %s generate all 24 permutations: at least 3 bridges; the picture has %d" % (" ".join(arcs), tops))

    # 3. the 4-move
    def twist(half_twists):
        """Half twists of the left column, measured on the points of its two strands."""
        total, a, b = 0.0, strand(half_twists, 1), strand(half_twists, -1)
        angle = [math.atan2(p[2]-q[2], p[0]-q[0]) for p, q in zip(a, b)]
        for s, t in zip(angle, angle[1:]):
            total += (t-s+math.pi) % (2*math.pi)-math.pi
        return total/math.pi
    before, after = twist(c["half_twists_before"]), twist(c["half_twists_after"])
    need(abs(before-3) < 1e-6 and abs(after+1) < 1e-6, "half twists of the left column")
    print("4-move: the left column goes from %+.0f to %+.0f half twists, nothing else changes" % (before, after))
    code, signs = diagram(end)
    need(len(code) == 6 and jones(code, signs) == {0: 1}, "the knot after the 4-move")
    print("after:  6 crossings, Jones polynomial 1")
    print("       " + show(code))

    # 4. and 5. the motion
    need(diagram(motion[0])[0] == code, "the motion does not start at the knot after the 4-move")
    smallest = min(step(p, q) for p, q in zip(motion, motion[1:]))
    print("motion: %d steps; the string never meets itself (smallest distance of two strands %.2f, thickness in the picture 0.155)"
          % (len(motion)-1, smallest))
    need(diagram(motion[-1])[0] == [], "the last curve has crossings")
    print("end:    no crossings, so this is the unknot")
    print("PASS")


if __name__ == "__main__":
    main()
