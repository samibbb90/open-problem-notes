#!/usr/bin/env python3
# Second check of the drums of Theorem 1 of the note "Isospectral drums with four-sided tiles".
# It shares no code with check_drums.py and works the other way round: the gluing rules are read off from the
# coordinates of the tiles, and are compared with the rules of the note afterwards.
# usage: python3 check_drums_2.py [certificate.txt]      Python 3.6 or later, no packages, about a second
# The last line is PASS (exit status 0) or FAIL (exit status 1).
import sys, os
from fractions import Fraction
from itertools import combinations


def fail(text):
    print('error: ' + text)
    print('FAIL')
    sys.exit(1)


path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'certificate.txt')
try:
    with open(path) as source:
        lines = [x.split() for x in source if x.strip() and x[0] != '#']
    count = {}
    for w in lines:
        count[w[0]] = count.get(w[0], 0) + 1
    if count != {'QUAD': 1, 'PAIR': 2, 'TILE': 60, 'CORNER': 80, 'FOURSIDED': 6, 'TREE': 96}:
        fail('wrong numbers of rows: %s' % count)
    Q = [int(c) for c in lines[0][1:]] if lines[0][0] == 'QUAD' else fail('the first row must be QUAD')
    Q = [(Q[0], Q[1]), (Q[2], Q[3]), (Q[4], Q[5]), (Q[6], Q[7])] if len(Q) == 8 else fail('row QUAD')
    rule = {w[1]: w[2:] for w in lines if w[0] == 'PAIR'}
    tile, corner = {}, {}
    for w in lines:
        if w[0] == 'TILE':
            c = [int(z) for z in w[4:]]
            if len(c) != 8:
                fail('row ' + ' '.join(w))
            tile[w[1], w[2], int(w[3])] = [(c[0], c[1]), (c[2], c[3]), (c[4], c[5]), (c[6], c[7])]
        if w[0] == 'CORNER':
            if len(w) != 6:
                fail('row ' + ' '.join(w))
            corner[w[1], w[2], int(w[3])] = (int(w[4]), int(w[5]))
except (OSError, ValueError, IndexError) as e:
    fail('input: %r' % e)
LABELS = list(range(1, 16))
if set(rule) != {'I', 'II'} or set(tile) != {(p, m, k) for p in rule for m in 'AB' for k in LABELS} \
        or set(corner) != {(p, m, k) for p in rule for m in 'AB' for k in range(1, 21)}:
    fail('labels of the rows')
if any(len(r) != 4 or any(len(s) != 4 or set(s) - {'0', '1'} for s in r) for r in rule.values()):
    fail('rows PAIR')


def digits(n):
    return [n // 8 % 2, n // 4 % 2, n // 2 % 2, n % 2]


def left(a, b, p):                 # > 0 if p is to the left of the line from a to b
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def dist(p, q):
    return (p[0]-q[0])**2 + (p[1]-q[1])**2


def apart(S, T):                   # two convex quadrilaterals: does the line of a side of S separate them?
    for i in range(4):
        a, b = S[i-1], S[i]
        inner = [left(a, b, p) for p in S]
        outer = [left(a, b, p) for p in T]
        if min(inner) >= 0 >= max(outer) or max(inner) <= 0 <= min(outer):
            return True
    return False


def common_point(a, b, c, d):      # of the closed segments ab and cd, by solving a+s(b-a) = c+t(d-c)
    ux, uy, vx, vy, wx, wy = b[0]-a[0], b[1]-a[1], d[0]-c[0], d[1]-c[1], c[0]-a[0], c[1]-a[1]
    D = ux*vy - uy*vx
    if D:
        s, t = Fraction(wx*vy - wy*vx, D), Fraction(wx*uy - wy*ux, D)
        return 0 <= s <= 1 and 0 <= t <= 1
    if wx*uy != wy*ux:
        return False
    n = ux*ux + uy*uy
    s, t = Fraction(wx*ux + wy*uy, n), Fraction((d[0]-a[0])*ux + (d[1]-a[1])*uy, n)
    return max(min(s, t), 0) <= min(max(s, t), 1)


def determinant(rows):             # Bareiss elimination, integers only
    a = [r[:] for r in rows]
    n, sign, last = len(a), 1, 1
    for k in range(n-1):
        if a[k][k] == 0:
            i = next((i for i in range(k+1, n) if a[i][k]), None)
            if i is None:
                return 0
            a[k], a[i], sign = a[i], a[k], -sign
        for i in range(k+1, n):
            for j in range(k+1, n):
                a[i][j] = (a[i][j]*a[k][k] - a[i][k]*a[k][j]) // last
        last = a[k][k]
    return sign*a[-1][-1]


sizes = [169**2*dist(p, q) for p, q in combinations(Q, 2)]
if any(left(Q[i-2], Q[i-1], Q[i])*left(Q[i-1], Q[i], Q[(i+1) % 4]) <= 0 for i in range(4)):
    fail('the tile is not convex')
glue = {}
for p in ('I', 'II'):
    for m in 'AB':
        T = {k: tile[p, m, k] for k in LABELS}
        name = 'P(%s,%s)' % (p, m)
        for k in LABELS:
            if [dist(a, b) for a, b in combinations(T[k], 2)] != sizes:
                fail('%s: tile %d is not congruent to Q' % (name, k))
        if not all(apart(T[j], T[k]) or apart(T[k], T[j]) for j, k in combinations(LABELS, 2)):
            fail('%s: two tiles overlap' % name)
        # which sides coincide?
        sides = {}
        for k in LABELS:
            for i in range(4):
                sides.setdefault(frozenset((T[k][i-1], T[k][i])), []).append((k, i))
        g = [{k: k for k in LABELS} for i in range(4)]
        free = []
        for s, owners in sides.items():
            if len(owners) == 1:
                free.append(tuple(s))
            elif len(owners) == 2 and owners[0][1] == owners[1][1]:
                (j, i), (k, i) = owners
                if T[j][i] != T[k][i] or T[j][i-1] != T[k][i-1]:
                    fail('%s: tiles %d and %d are glued with a twist' % (name, j, k))
                g[i][j], g[i][k] = k, j
            else:
                fail('%s: sides with different numbers coincide' % name)
        if len(sides) != 44 or len(free) != 28:
            fail('%s: %d sides, %d unglued' % (name, len(sides), len(free)))
        # the unglued sides cover the 20 edges of the polygon exactly once, and the polygon is simple
        P = [corner[p, m, k] for k in range(1, 21)]
        E = [(P[k], P[(k+1) % 20]) for k in range(20)]
        if len(set(P)) != 20 or any(left(P[k-2], P[k-1], P[k]) == 0 for k in range(20)):
            fail('%s: corners' % name)
        used = 0
        for a, b in E:
            part = []
            for c, d in free:
                if left(a, b, c) == 0 == left(a, b, d):
                    n = dist(a, b)
                    x = sorted(Fraction((q[0]-a[0])*(b[0]-a[0]) + (q[1]-a[1])*(b[1]-a[1]), n) for q in (c, d))
                    if x[0] >= 0 and x[1] <= 1:
                        part.append(x)
            part.sort()
            if not part or part[0][0] != 0 or part[-1][1] != 1 or any(part[k][1] != part[k+1][0] for k in range(len(part)-1)):
                fail('%s: an edge is not covered by unglued sides' % name)
            used += len(part)
        if used != 28:
            fail('%s: some unglued sides are not on the boundary' % name)
        for j, k in combinations(range(20), 2):
            if k - j not in (1, 19) and common_point(*E[j], *E[k]):
                fail('%s: the boundary meets itself' % name)
        area = sum(P[k-1][0]*P[k][1] - P[k-1][1]*P[k][0] for k in range(20))
        if area != 2*15*25*169**2:
            fail('%s: area' % name)
        glue[p, m] = g
    f = [[int(c) for c in s] for s in rule[p]]
    for i in range(4):
        for k in LABELS:
            x = digits(k)
            y, z = x[:], x[:]
            if sum(f[i][j]*x[j] for j in range(4)) % 2:
                y[i] = 1 - y[i]
            if x[i]:
                z = [(x[j] + f[i][j]) % 2 for j in range(4)]
            if digits(glue[p, 'A'][i][k]) != y or digits(glue[p, 'B'][i][k]) != z:
                fail('pair %s: the tiles are not glued by the rules f1, ..., f4' % p)
    M = [[1 if sum(a*b for a, b in zip(digits(h), digits(x))) % 2 == 0 else 0 for x in LABELS] for h in LABELS]
    for i in range(4):
        A = [[1 if glue[p, 'A'][i][x] == y else 0 for x in LABELS] for y in LABELS]
        B = [[1 if glue[p, 'B'][i][x] == y else 0 for x in LABELS] for y in LABELS]
        MA = [[sum(M[a][c]*A[c][b] for c in range(15)) for b in range(15)] for a in range(15)]
        BM = [[sum(B[a][c]*M[c][b] for c in range(15)) for b in range(15)] for a in range(15)]
        if MA != BM:
            fail('pair %s, side %d: M does not intertwine' % (p, i+1))
    if abs(determinant(M)) != 7*4**7:
        fail('determinant')
    spread = [sorted(dist(a, b) for a, b in combinations([corner[p, m, k] for k in range(1, 21)], 2)) for m in 'AB']
    if spread[0] == spread[1]:
        fail('pair %s: the distances between the corners do not show that the polygons are not congruent' % p)
    print('pair %-2s ok: rules read off from 2 x 15 tiles, |det M| = 114688, the distances between the corners differ' % p)

# Proposition 3 (b): pair V and the pentagon with corners (0,0), (10,0), (10,8), (8,9), (0,5)
five, numbered = [(0, 0), (10, 0), (10, 8), (8, 9), (0, 5)], [(4, 0), (0, 1), (1, 2), (3, 4)]      # sides s1, s2, s3, s4
word = next(w[2:] for w in lines if w[0] == 'FOURSIDED' and w[1] == 'V')
f = [[int(c) for c in x] for x in word]
found = []
for m in 'AB':
    g = [{}, {}, {}, {}]
    for i in range(4):
        for k in LABELS:
            x = digits(k)
            if m == 'A' and sum(a*b for a, b in zip(f[i], x)) % 2:
                x[i] = 1 - x[i]
            elif m == 'B' and x[i]:
                x = [(a+b) % 2 for a, b in zip(x, f[i])]
            g[i][k] = 8*x[0] + 4*x[1] + 2*x[2] + x[3]
    T, todo = {15: [(Fraction(x), Fraction(y)) for x, y in five]}, [15]
    for k in todo:
        for i in range(4):
            j = g[i][k]
            if j != k:
                a, b = T[k][numbered[i][0]], T[k][numbered[i][1]]
                ux, uy = b[0]-a[0], b[1]-a[1]
                image = []
                for q in T[k]:
                    t = ((q[0]-a[0])*ux + (q[1]-a[1])*uy)/(ux*ux+uy*uy)
                    image.append((2*(a[0]+t*ux)-q[0], 2*(a[1]+t*uy)-q[1]))
                if j not in T:
                    T[j] = image
                    todo.append(j)
                elif T[j] != image:
                    fail('pair V: the copies of the pentagon do not close up')
    after = {}
    for k in LABELS:
        turn = sum(T[k][i-1][0]*T[k][i][1] - T[k][i-1][1]*T[k][i][0] for i in range(5))
        for a, b in [numbered[i] for i in range(4) if g[i][k] == k] + [(2, 3)]:
            if turn < 0:
                a, b = b, a
            if T[k][a] in after:
                fail('pair V: the boundary passes twice through a point')
            after[T[k][a]] = T[k][b]
    P = [min(after)]
    while after[P[-1]] != P[0]:
        P.append(after[P[-1]])
        if len(P) > len(after):
            fail('pair V: boundary')
    if len(P) != len(after):
        fail('pair V: the boundary has more than one component')
    n = len(P)
    P = [P[k] for k in range(n) if left(P[k-1], P[k], P[(k+1) % n]) != 0]
    E = [(P[k-1], P[k]) for k in range(len(P))]
    for j, k in combinations(range(len(E)), 2):
        if k - j not in (1, len(E)-1) and common_point(*E[j], *E[k]):
            fail('pair V: the boundary meets itself')
    if len(P) != 35:
        fail('pair V: number of corners')
    found.append(sorted(dist(a, b) for a, b in combinations(P, 2)))
if found[0] == found[1]:
    fail('pair V: distances')
print('pair V with a pentagon: two simple polygons with 35 corners, not congruent')
print('PASS')
