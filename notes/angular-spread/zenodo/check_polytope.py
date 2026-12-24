#!/usr/bin/env python3
"""Finite check 2 of the note (Section 8): the example in R^6, checked from the definition of the polytope.

W is the set of all vectors in Z^6 that arise from the seven vectors in PATTERNS by permutations and sign changes of the coordinates, and
X = { x in R^6 : <w,x> <= 80 for all w in W }.   Statement: the angular spread of X is at least pi + 0.0068.

The program does not use Sections 2 to 5 of the note.  All decisions are made with exact integers or fractions.
 1. For one w0 of each of the seven kinds the face F(w0) = { x in X : <w0,x> = 80 } is computed by cutting: start with a large simplex in the
    hyperplane <w0,x> = 80; while some vertex violates an inequality of W, cut with it (double description method).  At the end all vertices
    satisfy all inequalities, so the polytope that is left is F(w0).  It has dimension 5, so it is a facet.
 2. The 4-dimensional faces of F(w0) give the facets that are adjacent to F(w0).  By symmetry this gives the complete facet graph of X.
 3. The facet F(w) gets the label (i,+) or (i,-) if the i-th coordinate of w is 80 or -80.  At all vertices of F(w0), w0 = (80,...), the first
    coordinate is the largest absolute value.  So the union A(i,+-) of the facets with one label is { x in the boundary of X : +-x_i = max|x_j| }.
    If ||.|| is the norm with unit ball X, then x -> (||x||/max|x_j|) x is a homeomorphism from X to the cube [-1,1]^6 that maps the A(i,+-) to the
    facets of the cube.  So the angular spread of X is at least the distance from A(i,-) to A(i,+), which by symmetry does not depend on i.
 4. This distance is computed with Dijkstra's algorithm in the complete facet graph.  The length of each step, the angle between w and w', is
    replaced by a rational lower bound.
 5. Every vertex of X lies on a facet, and every facet is an image of one of the seven faces F(w0).  So the vertices of X are the images of the
    vertices of the seven faces under permutations and sign changes.
Python 3.8 or later, no other packages.  Ends with PASS (exit status 0) or FAIL (exit status 1)."""
import sys, heapq
from itertools import permutations, product
from fractions import Fraction
from math import gcd, isqrt

PATTERNS = ((80, 8, 0, 0, 0, 0), (80, 7, 1, 1, 1, 1), (80, 6, 2, 2, 2, 0), (80, 5, 3, 3, 1, 1), (80, 4, 4, 2, 2, 2), (80, 4, 4, 4, 0, 0), (80, 3, 3, 3, 3, 3))
RHS = 80
BOUND = (68, 10000)                                   # the claimed excess over pi
EXPECT = {'facets': 22584, 'pairs': 85980, 'neighbours': (17, 6, 9, 6, 9, 15, 15), 'vertices': 1388,
          'kinds': {(1, 1, 0, 0, 0, 0, 0), (11, 10, 10, 10, 0, 0, 0), (23, 20, 20, 20, 20, 20, 0), (89, 80, 80, 40, 40, 40, 40),
                    (19, 16, 16, 16, 16, 16, 16)}}      # (t; t*x) for one vertex x of each kind
ONE = 10**24                                          # lengths are integers in units of 1/ONE
PI_LOW = 3141592653589793238462643                    # floor(pi*ONE)
PI_UP = PI_LOW+1

def fail(text):
    print(text); print('FAIL'); sys.exit(1)

def orbit(v):
    return {tuple(e*c for e, c in zip(s, p)) for p in set(permutations(v)) for s in product((1, -1), repeat=6)}

def dot(a, b):
    return sum(x*y for x, y in zip(a, b))

def rank(rows):
    rows = [list(r) for r in rows]; r = 0
    for c in range(len(rows[0]) if rows else 0):
        k = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if k is None:
            continue
        rows[r], rows[k] = rows[k], rows[r]
        for i in range(r+1, len(rows)):
            if rows[i][c]:
                a, b = rows[r][c], rows[i][c]
                rows[i] = [a*y-b*x for x, y in zip(rows[r], rows[i])]
        r += 1
    return r

def primitive(v):
    g = 0
    for c in v:
        g = gcd(g, c)
    return tuple(c//g for c in v)

def most_violated(v):
    """v = (t; t*x), t > 0.  Returns (largest <w,x>*t, w) over all w in W.  For a fixed pattern the largest value is attained if the signs agree
    and the absolute values have the same order (rearrangement inequality)."""
    x = v[1:]; order = sorted(range(6), key=lambda j: -abs(x[j])); best = None
    for p in PATTERNS:
        val = sum(c*abs(x[j]) for c, j in zip(p, order))
        if best is None or val > best[0]:
            w = [0]*6
            for c, j in zip(p, order):
                w[j] = c if x[j] >= 0 else -c
            best = (val, tuple(w))
    return best

def facet(w0):
    """vertices (as integer vectors (t; t*x)) of F(w0), and the facets of X that meet F(w0) in dimension 4"""
    # w0 = (80,c): on the hyperplane <w0,x> = 80 the coordinates x_2,...,x_6 are free.  Start: x_j >= -2 (j = 2..6), x_2+...+x_6 <= 10.
    def point(z):                                      # z = (x_2,...,x_6) integers; 80*x_1 = 80-<c,z>
        return primitive((80, 80-dot(w0[1:], z))+tuple(80*a for a in z))
    start = [point((-2,)*5)]+[point(tuple(18 if i == j else -2 for i in range(5))) for j in range(5)]
    cons = [(2,)+tuple(int(i == j) for i in range(6)) for j in range(1, 6)]+[(10, 0)+(-1,)*5]           # each (a0;a) means a0+<a,x> >= 0
    V = {v: frozenset(k for k, c in enumerate(cons) if dot(c, v) == 0) for v in start}
    if any(dot(c, v) < 0 for v in V for c in cons) or any(len(t) != 5 for t in V.values()):
        fail('error in the starting simplex')
    while True:
        bad = [(val-RHS*v[0], v[0], w) for v in V for val, w in [most_violated(v)] if val > RHS*v[0]]
        if not bad:
            break
        w = max(bad, key=lambda e: (Fraction(e[0], e[1]), e))[2]                              # any violated inequality would do
        c = (RHS,)+tuple(-a for a in w); k = len(cons); cons.append(c)
        val = {v: dot(c, v) for v in V}
        plus = [v for v in V if val[v] > 0]; minus = [v for v in V if val[v] < 0]
        new = {v: (V[v] | {k} if val[v] == 0 else V[v]) for v in V if val[v] >= 0}
        for a in plus:
            for b in minus:
                common = V[a] & V[b]
                if len(common) >= 4 and not any(common <= V[u] for u in V if u != a and u != b):         # a, b span an edge
                    u = primitive(tuple(val[a]*y-val[b]*x for x, y in zip(a, b)))
                    new[u] = common | {k}
        V = new
    verts = list(V)
    for v in verts:                                    # final test: v is in F(w0)
        if v[0] <= 0 or dot(w0, v[1:]) != RHS*v[0] or most_violated(v)[0] > RHS*v[0]:
            fail('error in the computation of a facet')
    if rank(verts) != 6:
        fail('a face is not a facet')
    neighbours = {}
    for c in cons[6:]:
        on = frozenset(v for v in verts if dot(c, v) == 0)
        if len(on) >= 5 and rank(on) == 5:             # F(w0) and F(w) have a common face of dimension 4
            if on in neighbours:
                fail('a face of dimension 4 in more than two facets')
            neighbours[on] = tuple(-a for a in c[1:])
    neighbours = list(neighbours.values())
    for c in cons[:6]:
        if any(dot(c, v) <= 0 for v in verts):
            fail('the starting simplex is too small')
    return verts, neighbours

def angle_low(w, v):
    """integer L with L/ONE <= angle(w,v), for vectors with <w,v> >= 0"""
    a = dot(w, v); A = dot(w, w); B = dot(v, v)
    if a < 0:
        fail('an angle larger than a right angle')
    if 2*a*a >= A*B:                                   # angle <= pi/4: angle = arcsin(s) >= s + s^3/6
        s = isqrt((A*B-a*a)*ONE*ONE//(A*B))
        return s+s*s*s//(6*ONE*ONE)
    c = isqrt(a*a*ONE*ONE//(A*B))+1                    # angle = pi/2 - arcsin(c), arcsin(c) <= c + c^3/6 + (3/40) c^5/(1-c^2)
    c2 = c*c//ONE+1; c3 = c2*c//ONE+1; c5 = c3*c2//ONE+1
    return PI_LOW//2-(c+c3//6+1+3*c5*ONE//(40*(ONE-c2))+1)

def main():
    W = set(); kinds = {}
    for k, p in enumerate(PATTERNS):
        o = orbit(p); W |= o
        for w in o:
            kinds[w] = k
    if len(W) != EXPECT['facets'] or len(kinds) != len(W):
        fail('wrong number of vectors')
    N = []; counts = []; corners = set()
    for p in PATTERNS:
        verts, nb = facet(p)
        if any(v[1] < max(abs(c) for c in v[2:]) for v in verts):
            fail('x_1 is not the largest coordinate on a facet with the label (1,+)')
        if any(w not in W for w in nb):
            fail('a neighbour is not in W')
        N.append([(w, angle_low(p, w)) for w in nb]); counts.append(len(nb))
        corners |= {(v[0],)+tuple(sorted((abs(c) for c in v[1:]), reverse=True)) for v in verts}
        print('facet with normal vector %s: %d vertices, %d adjacent facets' % (p, len(verts), len(nb)), flush=True)
    if tuple(counts) != EXPECT['neighbours']:
        fail('unexpected numbers of adjacent facets')
    # complete graph: a signed permutation g with g(p) = w maps the neighbours of p to those of w
    graph = {}
    for w in W:
        p = PATTERNS[kinds[w]]; used = [False]*6; g = []
        for j in range(6):                             # position j of w takes its entry from position g[j] of p, with sign
            i = next(i for i in range(6) if not used[i] and p[i] == abs(w[j])); used[i] = True; g.append((i, 1 if w[j] >= 0 else -1))
        graph[w] = [(tuple(s*v[i] for i, s in g), L) for v, L in N[kinds[w]]]
    pairs = 0
    for w in W:
        for v, L in graph[w]:
            pairs += 1
            if not any(u == w and M == L for u, M in graph[v]):
                fail('the adjacency relation is not symmetric')
    if pairs != 2*EXPECT['pairs']:
        fail('wrong number of adjacent pairs')
    print('%d facets, %d pairs of adjacent facets' % (len(W), pairs//2))
    number = sum(len(orbit(v[1:])) for v in corners)
    if corners != EXPECT['kinds'] or number != EXPECT['vertices']:
        fail('unexpected vertices')
    print('%d vertices of %d kinds: %s' % (number, len(corners), ', '.join('%s/%d' % (v[1:], v[0]) for v in sorted(corners))))
    dist = {w: 0 for w in W if w[0] == -80}; heap = [(0, w) for w in dist]; heapq.heapify(heap); D = None
    while heap:
        d, w = heapq.heappop(heap)
        if d > dist[w]:
            continue
        if w[0] == 80:
            D = d; break
        for v, L in graph[w]:
            if v not in dist or d+L < dist[v]:
                dist[v] = d+L; heapq.heappush(heap, (d+L, v))
    if D is None:
        fail('no path found')
    excess = D-PI_UP                                   # a lower bound for (distance - pi)*ONE
    print('angular distance of opposite labels: at least pi + 0.%08d' % (excess*10**8//ONE) if excess > 0 else 'distance not larger than pi')
    if excess*BOUND[1] >= BOUND[0]*ONE:
        print('PASS'); sys.exit(0)
    fail('the claimed bound is not reached')

if __name__ == '__main__':
    main()
