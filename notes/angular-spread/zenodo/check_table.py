#!/usr/bin/env python3
"""Check of Section 5 of the note (the example in R^6, eps = 1/10), with exact rational numbers.

Part 1, the regions of R^5.  S = {1,-1}^5.  A region is given by the signs of <s,z>, s in S.  Since <-s,z> = -<s,z>, there are 2^16 candidates (choose the
signs for the 16 vectors s with s_1 = 1).  A candidate is a region if it is the sign vector of a point; it is not a region if there are s,t,v,w in S with
s+t = v+w such that s,t have the sign + and v,w have the sign -.  The program finds one of the two for every candidate.  Result: 1882 regions, and the
vectors 8*b_C are exactly the vectors that arise from the seven vectors in TABLE by permutations and sign changes.
Part 2, the table.  For every class N of the table the numbers p, b'' are computed from the definition, with the point x'' given in the table.  kappa is
the cosine of the angle at a crossing, and g = sqrt(5)*eps*p/(1+eps^2) - arcsin(kappa).  The program checks the decimals in the table (kappa rounded to
five places, g rounded down to five places), and that pi + g + g' >= pi + 0.0057 and 3*(pi/2 - arcsin(kappa)) > pi + 0.97.
Part 3.  For all pairs of positions (249 classes of positions x''/u in the cube) the program counts the vectors s with (t_s-1)(t'_s+1) < 0 and checks that
there are at least 16*(p+p') of them (the claim in Section 4).
Python 3.8 or later, no other packages.  Ends with PASS (exit status 0) or FAIL (exit status 1)."""
import sys
from fractions import Fraction as F
from itertools import permutations, product
from math import isqrt

#        name of N, (u; x''),        8p, 8b'',         kappa,     g
TABLE = (('{}',          (1, 0, 0, 0, 0), 8, (0, 0, 0, 0), '0.19802', '0.02205'),
         ('{A}',         (3, 1, 1, 1, 1), 7, (1, 1, 1, 1), '0.17418', '0.01864'),
         ('{A,B}',       (2, 1, 1, 1, 0), 6, (2, 2, 2, 0), '0.15074', '0.01472'),
         ('{A,B,C}',     (3, 2, 2, 1, 1), 5, (3, 3, 1, 1), '0.12723', '0.01079'),
         ('{A,B,C,D}',   (2, 2, 1, 1, 1), 4, (4, 2, 2, 2), '0.10366', '0.00684'),
         ('{A,B,C,F}',   (1, 1, 1, 0, 0), 4, (4, 4, 0, 0), '0.10422', '0.00628'),
         ('{A,B,C,D,E}', (1, 1, 1, 1, 1), 3, (3, 3, 3, 3), '0.08006', '0.00287'))
SUMS = {(1, 1, 1, 1): 'A', (1, 1, 1, -1): 'B', (1, 1, -1, 1): 'C', (1, -1, 1, 1): 'D', (-1, 1, 1, 1): 'E', (1, 1, -1, -1): 'F'}
EPS = F(1, 10)
S = list(product((1, -1), repeat=5)); HALF = [s for s in S if s[0] == 1]; T = list(product((1, -1), repeat=4))

def fail(text):
    print(text); print('FAIL'); sys.exit(1)

def dot(a, b):
    return sum(x*y for x, y in zip(a, b))

def images(v):
    return {tuple(e*c for e, c in zip(s, p)) for p in set(permutations(v)) for s in product((1, -1), repeat=len(v))}

def sgn(x):
    if x == 0:
        fail('a sum is zero')
    return 1 if x > 0 else -1

def arcsin_up(c):                                        # arcsin c <= c + c^3/6 + (3/40) c^5/(1-c^2) for 0 <= c < 1
    return c+c**3/6+F(3, 40)*c**5/(1-c*c)

def arcsin_low(c):                                       # partial sum of the series
    return c+c**3/6+F(3, 40)*c**5

ROOT5 = F(isqrt(5*10**40), 10**20)                       # rational bounds for sqrt(5)
ROOT5_UP = ROOT5+F(1, 10**20)

def part1():
    regions = {}
    for row in TABLE:
        for z in images(row[1]):
            key = 0
            for i, s in enumerate(HALF):
                if sgn(dot(s, z)) > 0:
                    key |= 1 << i
            regions.setdefault(key, z)
    # obstructions: s+t = v+w.  With the vectors s of HALF (first coordinate 1) this is a relation between two pairs with the same sum
    pairs = {}
    for i in range(16):
        for j in range(i, 16):
            pairs.setdefault(tuple(a+b for a, b in zip(HALF[i], HALF[j])), []).append(1 << i | 1 << j)
    bad = [(a, b) for L in pairs.values() for a in L for b in L if a != b]
    excluded = 0
    for key in range(1 << 16):
        hit = any(key & a == a and key & b == 0 for a, b in bad)
        if hit == (key in regions):
            fail('candidate %d is not decided, or decided twice' % key)
        excluded += hit
    vectors = set()
    for key, z in regions.items():
        b = [0]*5
        for i, s in enumerate(HALF):                     # 8*b_C = (8/32)*sum over S = (1/2)*sum over HALF
            e = 1 if key >> i & 1 else -1
            for j in range(5):
                b[j] += e*s[j]
        if any(c % 2 for c in b):
            fail('8*b_C is not integral')
        vectors.add(tuple(c//2 for c in b))
    expected = set(); sizes = []
    for row in TABLE:
        o = images((row[2],)+row[3]); sizes.append(len(o)); expected |= o
    if vectors != expected or len(vectors) != len(regions):
        fail('the vectors 8*b_C are not the expected ones')
    print('regions: %d, excluded candidates: %d, sizes of the seven classes: %s' % (len(regions), excluded, sizes))
    if len(regions) != 1882 or sum(sizes) != 1882:
        fail('wrong number of regions')

def part2():
    gs = []; kappas = []
    for name, (u, *x), p8, b8, kap, dec in TABLE:
        N = [t for t in T if dot(t, x) > u]
        if any(abs(dot(t, x)) == u for t in T) or max(x) > u or min(x) < 0 or sorted(x, reverse=True) != x:
            fail('bad position '+str(x))
        if '{%s}' % ','.join(sorted(SUMS[t] for t in N)) != name:
            fail('wrong set N for '+str(x))
        inside = sum(1 for s in S if abs(s[0]*dot(s[1:], x)) < u); p = F(inside, 32)
        bC = [sum(s[j]*sgn(dot(s, [u]+x)) for s in S) for j in range(5)]              # 32*b for the region of (u,x'')
        bD = [sum(s[j]*sgn(dot(s, [-u]+x)) for s in S) for j in range(5)]             # 32*b for the region of (-u,x'')
        if 8*p != p8 or bC != [4*p8]+[4*c for c in b8] or bD != [-4*p8]+[4*c for c in b8] or p != 1-F(len(N), 8):
            fail('wrong p or b in the row '+name)
        n1 = [F(-1), EPS*F(bC[0], 32)]+[EPS*F(c, 32) for c in bC[1:]]                 # -e_1 + eps*b_C
        n2 = [EPS*F(bD[0], 32), F(1)]+[EPS*F(c, 32) for c in bD[1:]]                  # e_2 + eps*b_C'
        if dot(n1, n1) != dot(n2, n2):
            fail('normal vectors of different lengths')
        kappa = dot(n1, n2)/dot(n1, n1); inner = EPS*p/(1+EPS**2)
        low = ROOT5*inner-arcsin_up(kappa); up = ROOT5_UP*inner-arcsin_low(kappa)
        if abs(kappa-F(kap)) > F(1, 2*10**5) or not F(dec) <= low <= up < F(dec)+F(1, 10**5):
            fail('wrong decimals in the row '+name)
        gs.append(low); kappas.append(kappa)
    pi_low, pi_up = F(314159265, 10**8), F(314159266, 10**8)
    print('two crossings: excess over pi at least %d/10^7' % (2*min(gs)*10**7))
    if 2*min(gs) < F(57, 10**4):
        fail('the bound pi + 0.0057 is not reached')
    if 3*(pi_low/2-arcsin_up(max(kappas))) <= pi_up+F(97, 100):
        fail('three crossings are too short')

def part3():
    pos = {}
    for row in TABLE:
        for x in images(row[1][1:]):
            u = row[1][0]
            t = [s[0]*dot(s[1:], x) for s in S]
            minus = sum(1 << i for i, v in enumerate(t) if v > u); plus = sum(1 << i for i, v in enumerate(t) if v > -u)
            small = sum(1 for v in t if abs(v) < u); pos[(minus, plus)] = small       # bits: t_s > 1, t_s > -1
    if len(pos) != 249:
        fail('wrong number of classes of positions')
    items = list(pos.items())
    for (m1, _), small in items:
        for (_, p2), small2 in items:
            if 2*bin(m1 ^ p2).count('1') < small+small2:                              # (t_s-1)(t'_s+1) < 0 iff the two bits differ
                fail('the claim of Section 4 is false for a pair of classes')
    print('claim of Section 4: checked for %d pairs of classes' % len(items)**2)

if __name__ == '__main__':
    part1(); part2(); part3(); print('PASS'); sys.exit(0)
