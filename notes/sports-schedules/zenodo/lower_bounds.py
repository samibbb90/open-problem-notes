#!/usr/bin/env python3
"""Repeats the proofs of the lower bounds in the note, step by step (section numbers refer to the note).

usage: python3 lower_bounds.py        (needs certificates.txt in the same folder)

Python 3 standard library only, exact integers and fractions, a few seconds. Every check is an assertion;
the last line is ALL LOWER BOUNDS CHECKED.  1 = home, 0 = away.  mir = True means mirrored schedules.
"""
import itertools, math, os
from fractions import Fraction as F

CERT, block = {}, None                                    # certificates.txt: blocks of cones (s, t, r, w)
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'certificates.txt')):
    item = line.split('#')[0].split()
    if len(item) == 2: block = CERT.setdefault((item[0], int(item[1])), [])
    elif item: block.append(tuple(map(int, item)))

def phi(R):                                               # max of c(R+1-c) over c = 0, 1, 2, ...
    c = math.floor((R+1)/F(2)); return max(c*(R+1-c), (c+1)*(R-c))
def number_of_runs(n, mir): return (n+1)//3 if mir else 2*n//3                                # l in the note
def old_bound(n): return n*(n-1)+n*((n+1)//3)             # n(n-1)+nQ, the bound of 2006

# ---------------------------------------------------------------- Section 3: patterns as points, Lemma 2
def points(n, mir):
    l = number_of_runs(n, mir)
    if mir: return [(x, y) for x in range(1, l+1) for y in range(x, l+1)]
    return [(x, y) for x in range(1, l+1) for y in range(x+1, l+1) if (x+y) % 2]
def word(n, mir, s, t):                                   # the sequence w(s,t)
    w = []
    for i in range(1, number_of_runs(n, mir)+1): w += [i % 2]*(3-(i == s)-(i == t))
    return w+[1-v for v in w] if mir else w
def dist(p, z, mir=False): return (2 if mir else 1)*(abs(p[0]-z[0])+abs(p[1]-z[1]))

def normal_patterns(n, mir):
    """all normal patterns that start at home, directly from the definition: n-1 home and n-1 away games, runs of
    length at most 3, exactly Q home runs and Q away runs, in the mirrored case second half opposite to the first"""
    N, Q, found = n-1, (n+1)//3, []
    def extend(w, home_runs, away_runs, last):
        h = sum(w); a = len(w)-h
        if home_runs > Q or away_runs > Q or h > N or a > N: return
        if N-h > 3*(Q-home_runs)+(3-last)*w[-1] or N-a > 3*(Q-away_runs)+(3-last)*(1-w[-1]): return    # no room left
        if len(w) == 2*N:
            if home_runs == away_runs == Q: found.append(tuple(w))
            return
        for v in ((1-w[len(w)-N],) if mir and len(w) >= N else (1, 0)):
            if v != w[-1]: extend(w+[v], home_runs+v, away_runs+1-v, 1)
            elif last < 3: extend(w+[v], home_runs, away_runs, last+1)
    extend([1], 1, 0, 1); return found

SIZES = [(n, False) for n in range(6, 37, 6)]+[(n, True) for n in range(8, 39, 6)]
for n, mir in SIZES:
    l = number_of_runs(n, mir); P = points(n, mir); W = {p: word(n, mir, *p) for p in P}
    assert sorted(map(tuple, W.values())) == sorted(normal_patterns(n, mir))
    for s in range(1, l+1):
        for t in range(s, l+1):
            z = word(n, mir, s, t); assert len(z) == 2*(n-1)
            assert all(sum(a != b for a, b in zip(W[p], z)) == dist(p, (s, t), mir) for p in P)
print('Section 3: patterns and distance formula agree with the definition, n = 6..36 and mirrored n = 8..38')

# ---------------------------------------------------------------- Section 5: Theorem 1
GRID = 30; cones = CERT['grid', GRID]
def G2(a, b): return sum(w*max(0, 2*r-abs(a-2*s)-abs(b-2*t)) for s, t, r, w in cones)          # 2 G(a/2, b/2)
# G is linear on the four triangles cut out of each unit square by its diagonals: test corners and centres of the squares
m2 = min(G2(a, b) for a in range(2*GRID+1) for b in range(a, 2*GRID+1) if (a+b) % 2 == 0)
assert m2 == 2*27 and [sum(w*r**i for s, t, r, w in cones) for i in (2, 1, 0)] == [2019, 103, 14]
def scale(n, mir): return F(n-2 if mir else n-3, 45)                                           # lambda
def at_most(n, mir):                                      # inequality (5): largest possible number of normal teams that start at home
    lam = scale(n, mir); return math.floor(sum(w*phi(lam*r) for s, t, r, w in cones)/(27*lam))
def excess(n, mir): return max(0, n//2-at_most(n, mir))   # lower bound for e
def claimed(n, mir): return (n-2)//12 if mir else n//12
weak = [(n, mir) for mir in (False, True) for n in range(8 if mir else 6, 2001, 6) if excess(n, mir) < claimed(n, mir)]
assert weak == [(12, False), (14, True), (26, True)]
# the four rows of Table 2: n = 12q+a, (5) gives k < 5q+b for all q >= q0, so e >= 6q+a/2-(5q+b-1) = q
for a, b, mir, q0 in ((0, 1, False, 2), (6, 4, False, 1), (2, 2, True, 4), (8, 5, True, 1)):
    lam = lambda q: scale(12*q+a, mir)
    left = lambda q: 108*(5*q+b)-2019*lam(q)-206          # k < 5q+b follows from left(q) > 14/lam(q)
    assert all(left(q+1)-left(q) == F(8, 5) for q in range(1, 9)) and lam(q0+1) > lam(q0) > 0  # left grows, 14/lam falls
    assert left(q0) > 14/lam(q0) and claimed(12*q0+a, mir) == q0 and 6*q0+a//2-(5*q0+b-1) == q0
print('Section 5: G >= 27; Theorem 1 follows from (5) for all n except', [('mirrored ' if m else '')+str(n) for n, m in weak])
first = [next(n for n in range(6, 2001, 6) if excess(n, False) > -(-n//12)), next(n for n in range(8, 2001, 6) if excess(n, True) > (n-2)//12)]
print('           first n with excess > ceil(n/12):', first[0], '; mirrored, first n with excess > floor((n-2)/12):', first[1])

def certificate(n, mir):                                  # total sum of w*phi(r), minimum of f over all patterns, f itself
    c = CERT['mirrored' if mir else 'plain', n]
    f = {p: sum(w*max(0, r-dist(p, (s, t), mir)) for s, t, r, w in c) for p in points(n, mir)}
    return sum(w*phi(r) for s, t, r, w in c), min(f.values()), f
low = {}
for n, mir, total, least, k in ((12, False, 76, 14, 5), (14, True, 66, 10, 6), (26, True, 348, 30, 11)):
    T, m, f = certificate(n, mir); assert (T, m, T//m) == (total, least, k); low[n, mir] = n//2-k
    assert low[n, mir] == claimed(n, mir)
print('           small certificates: at most 5, 6, 11 normal teams for n = 12, mirrored 14, mirrored 26')

# ---------------------------------------------------------------- Section 6: 18 and 30 teams (not mirrored)
def deficit(C):                                           # c(c-1) minus the least value of the sum of distances; > 0 violates Lemma 3(a)
    c = len(C); X = sorted(p[0] for p in C); Y = sorted(p[1] for p in C); s, t = X[c//2], Y[c//2]
    return c*(c-1)-sum(dist(p, (s, t)) for p in C)
def possible(T): return all(deficit(C) <= 0 for c in range(2, len(T)+1) for C in itertools.combinations(T, c))
def value(p, cone): return max(0, cone[2]-dist(p, cone))
def fillings(n, cs):
    """all sets of patterns inside the given cones for which every cone is full and Lemma 3(a) holds for all subsets"""
    P = [p for p in points(n, False) if any(value(p, c) for c in cs)]; found = []
    rest = [[sum(value(q, c) for q in P[i:]) for c in cs] for i in range(len(P)+1)]
    def choose(i, T, room):
        if min(room) < 0 or any(a > b for a, b in zip(room, rest[i])): return
        if i == len(P):
            if possible(T): found.append(tuple(T))
            return
        choose(i+1, T+[P[i]], [a-value(P[i], c) for a, c in zip(room, cs)]); choose(i+1, T, room)
    choose(0, [], [phi(c[2]) for c in cs]); return found
def mirror(T, l): return tuple(sorted((l+1-y, l+1-x) for x, y in T))
def symmetric(c, l): return sorted(c) == sorted((l+1-t, l+1-s, r, w) for s, t, r, w in c)

# n = 18: eight normal teams would have to fill all cones exactly
T, m, f = certificate(18, False); c18 = CERT['plain', 18]
assert (T, m) == (192, 24) and T == 8*m and symmetric(c18, 12)
corner = fillings(18, [c for c in c18 if c[:2] in ((1, 2), (1, 3), (1, 4))]); assert corner == [((1, 2), (1, 4))]
assert fillings(18, [c for c in c18 if c[:2] == (1, 12)]) == [((1, 12),)]
big = (4, 9, 16); five = corner[0]+mirror(corner[0], 12)+((1, 12),)
others = {value(p, big) for p in f if f[p] == 24 and all(value(p, c) == 0 for c in c18 if c[2] < 16)}
assert others == {12} and sum(value(p, big) for p in five)+3*12 == 74 > phi(16) == 72
low[18, False] = 9-7; print('Section 6: n = 18: at most 7 normal teams start at home')

# n = 30: thirteen normal teams
T, m, f = certificate(30, False); c30 = CERT['plain', 30]; z1, z2 = (6, 15, 26), (7, 14, 26)
assert (T, m) == (496, 38) and T == 13*m+2 and symmetric(c30, 20)
assert all(dist(p, z) % 2 == 0 and dist(p, z) < 26 for p in f for z in (z1, z2))                # Step 1
small = [c for c in c30 if c[2] < 26]; A3 = ((1, 2), (1, 8), (2, 3))                            # Step 2
cornerA = fillings(30, [c for c in small if c[:2] in ((1, 2), (2, 3), (1, 5))])
assert sorted(cornerA) == sorted(tuple(sorted(A3+(q,))) for q in ((2, 7), (3, 6), (4, 5)))
cornerC = fillings(30, [c for c in small if c[:2] == (1, 20)])
assert sorted(cornerC) == [((1, 18), (1, 20)), ((1, 20), (2, 19)), ((1, 20), (3, 20))]
cornerB = [mirror(T, 20) for T in cornerA]
free = [p for p in sorted(f) if f[p] == 38 and all(value(p, c) == 0 for c in small)]            # Step 3
assert free == sorted([(i, i+1) for i in range(7, 14)]+[(j, j+15) for j in range(1, 6)])
cases = set()
for A, B, C in itertools.product(cornerA, cornerB, cornerC):
    for R in itertools.combinations(free, 3):
        S = A+B+C+R; assert len(set(S)) == 13
        if deficit(S) <= 0:
            assert {(7, 8), (13, 14)} <= set(R) and all(y == x+1 for x, y in R)
            if possible(A+((7, 8),)) and possible(B+((13, 14),)): cases.add(tuple(sorted(S)))    # Step 4
A5 = A3+((4, 5), (7, 8)); B5 = mirror(A5, 20)
M = {(c, i): ((1, 20), c, (i, i+1)) for c in ((1, 18), (2, 19), (3, 20)) for i in range(8, 13)}
assert cases == {tuple(sorted(A5+B5+t)) for t in M.values()} and len(cases) == 15
def room(C1, C2):                                         # Step 5: right side of Lemma 5, from the 0/1 patterns
    W1, W2 = ([word(30, False, *p) for p in C] for C in (C1, C2)); r = 0
    for t in range(58):
        h1, h2 = sum(w[t] for w in W1), sum(w[t] for w in W2); a1, a2 = len(W1)-h1, len(W2)-h2
        r += min(h1+h2, a1+h2, a1+a2)
    return r
need = 8*7+5*4+8*5; table = {k: room(A5+t, B5) for k, t in M.items()}; assert need == 116
assert [[table[c, i] for i in range(8, 13)] for c in ((1, 18), (2, 19), (3, 20))] == [[113, 113, 115, 115, 117]]*2+[[115, 115, 117, 117, 119]]
for (c, i), t in M.items():                               # the reflection exchanges the two groups
    c2, i2 = mirror((c,), 20)[0], 20-i; assert room(A5, t+B5) == table[c2, i2] and min(table[c, i], table[c2, i2]) < need
low[30, False] = 15-12; print('           n = 30: at most 12 normal teams start at home;', sum(map(possible, cases)), 'of the 15 last cases satisfy Lemma 3(a) for all subsets')

# ---------------------------------------------------------------- the results
def bound(n, mir): return old_bound(n)+max(excess(n, mir), low.get((n, mir), 0))
R = {(n, mir): bound(n, mir) for n, mir in ((12, False), (18, False), (24, False), (30, False), (36, False), (14, True), (20, True), (26, True), (32, True), (38, True))}
assert R == {(12, False): 181, (18, False): 416, (24, False): 746, (30, False): 1173, (36, False): 1695,
             (14, True): 253, (20, True): 521, (26, True): 886, (32, True): 1346, (38, True): 1903}
assert all(old_bound(n) == ((4*n*n-2*n)//3 if mir else (4*n*n-3*n)//3) for n, mir in SIZES)
print('Lower bounds:', ', '.join(('mirrored ' if mir else '')+'%d teams %d' % (n, v) for (n, mir), v in R.items()))
print('ALL LOWER BOUNDS CHECKED')
