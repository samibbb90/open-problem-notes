#!/usr/bin/env python3
"""Exact verifier for coverings of S^2 by N equal caps (w5_cohn_cover).

Run with:  python3 -I verify_cover.py POINTS TRIANGLES RECORD_DEG [REF_DEG] [MARGIN_DEG]

POINTS     one point per line, 3 comma-separated rationals (p/q or exact decimals).
TRIANGLES  one triangle per line, 3 0-based indices (any orientation; any triangulation:
           it is repaired by exact Lawson flips and then checked exactly).
RECORD_DEG the table value R(N) in degrees (decimal string).
REF_DEG    optional: the covering radius our own polisher reaches from the posted file.
MARGIN_DEG default 1e-6.

All checks are exact (Python integers / fractions.Fraction). The only non-rational
quantities (pi, cos) are enclosed rigorously: pi in a 40-digit rational interval, cos by
its Taylor polynomial with the Lagrange remainder bound.

Mathematics (see SEARCH_REPORT.md):
  * every point is exactly on S^2: x^2+y^2+z^2 = 1;
  * the triangles form a closed oriented surface (each directed edge once, its reverse once),
    every triangle positively oriented (det(a,b,c) > 0). Then radial projection is onto S^2
    (degree argument), and for x in the spherical triangle abc,
    max(x.a, x.b, x.c) >= h_abc := det(a,b,c)/|(b-a)x(c-a)|, so the covering radius is
    <= max_T arccos(h_T)  (upper bound; this direction is all a record needs);
  * every triangle is a hull facet (n.(p-a) <= 0 for all p): then its circumcentre is at
    distance exactly arccos(h_T) from the set, so the covering radius EQUALS max_T arccos h_T;
  * cos^2 R* = min_T h_T^2 = min_T det^2/|n|^2 is an exact rational.
"""
import sys
from fractions import Fraction as Fr

PI_LO = Fr('3.141592653589793238462643383279502884197')
PI_HI = Fr('3.141592653589793238462643383279502884198')


def parse_q(s):
    s = s.strip()
    if '/' in s:
        p, q = s.split('/')
        return Fr(int(p), int(q))
    return Fr(s)  # exact decimal


def read_points(fn):
    pts = []
    with open(fn) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.replace(' ', ',').split(',')
            parts = [p for p in parts if p]
            if len(parts) != 3:
                raise ValueError('bad line: ' + line[:80])
            pts.append(tuple(parse_q(p) for p in parts))
    return pts


def read_tris(fn):
    tris = []
    with open(fn) as fh:
        for line in fh:
            p = line.split()
            if len(p) == 3:
                tris.append(tuple(int(x) for x in p))
    return tris


def homog(pts):
    """integer homogeneous coordinates (X,Y,Z,W), W>0, x = X/W"""
    out = []
    for (x, y, z) in pts:
        W = x.denominator
        # lcm of denominators
        from math import gcd
        for c in (y, z):
            W = W * c.denominator // gcd(W, c.denominator)
        out.append((int(x * W), int(y * W), int(z * W), W))
    return out


def det3(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


def orient_sign(H, i, j, k, l):
    """sign of det(b-a, c-a, d-a) for points i,j,k,l, exact via homogeneous integers.
    det(b-a,c-a,d-a) = -det4[(a,1);(b,1);(c,1);(d,1)], and the homogeneous rows (X,W)
    scale the 4x4 determinant by Wa*Wb*Wc*Wd > 0."""
    rows = [H[i], H[j], H[k], H[l]]
    # 4x4 determinant by cofactor expansion along the last column
    def m3(r):
        return det3(r[0][:3], r[1][:3], r[2][:3])
    d4 = 0
    for idx in range(4):
        minor = [rows[r] for r in range(4) if r != idx]
        sgn = (-1) ** (idx + 3)
        d4 += sgn * rows[idx][3] * m3(minor)
    v = -d4
    return (v > 0) - (v < 0)


def h2(pts, t):
    a, b, c = (pts[i] for i in t)
    D = det3(a, b, c)
    ba = tuple(b[k] - a[k] for k in range(3))
    ca = tuple(c[k] - a[k] for k in range(3))
    n = (ba[1] * ca[2] - ba[2] * ca[1], ba[2] * ca[0] - ba[0] * ca[2], ba[0] * ca[1] - ba[1] * ca[0])
    nn = n[0] * n[0] + n[1] * n[1] + n[2] * n[2]
    return D, D * D / nn


def cos_enclosure(x, K=40):
    """rigorous [lo, hi] for cos(x), x rational, 0 <= x <= 2"""
    s = Fr(0)
    term = Fr(1)
    for k in range(K + 1):
        s += term
        term = -term * x * x / ((2 * k + 1) * (2 * k + 2))
    rem = abs(term)  # |x|^{2K+2}/(2K+2)! bounds the Lagrange remainder
    return s - rem, s + rem


def cos2_bounds_deg(d):
    """rigorous [lo, hi] for cos^2(d degrees), 0 < d < 90 (d rational)"""
    th_lo = d * PI_LO / 180
    th_hi = d * PI_HI / 180
    c_lo, _ = cos_enclosure(th_hi)   # cos decreasing: cos(theta) >= cos(th_hi) >= c_lo
    _, c_hi = cos_enclosure(th_lo)
    assert c_lo > 0
    return c_lo * c_lo, c_hi * c_hi


def main():
    pfn, tfn, rec = sys.argv[1], sys.argv[2], Fr(sys.argv[3])
    ref = Fr(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != '-' else None
    margin = Fr(sys.argv[5]) if len(sys.argv) > 5 else Fr(1, 10 ** 6)
    pts = read_points(pfn)
    N = len(pts)
    # 1. exactly on the sphere, distinct
    for i, p in enumerate(pts):
        if p[0] ** 2 + p[1] ** 2 + p[2] ** 2 != 1:
            print('FAIL: point %d not exactly on S^2' % i)
            return 2
    if len(set(pts)) != N:
        print('FAIL: repeated points')
        return 2
    H = homog(pts)
    for (X, Y, Z, W) in H:
        assert X * X + Y * Y + Z * Z == W * W
    tris = read_tris(tfn)
    # orient every triangle positively (det > 0); reject degenerate
    T = []
    for t in tris:
        a, b, c = t
        if len({a, b, c}) != 3 or not all(0 <= v < N for v in t):
            print('FAIL: bad triangle', t)
            return 2
        D = det3(pts[a], pts[b], pts[c])
        if D == 0:
            print('FAIL: degenerate triangle', t)
            return 2
        T.append((a, b, c) if D > 0 else (a, c, b))

    def edge_map(T):
        em = {}
        for f, (a, b, c) in enumerate(T):
            for (u, v) in ((a, b), (b, c), (c, a)):
                if (u, v) in em:
                    return None
                em[(u, v)] = f
        return em

    # 2. exact Lawson flips until every edge is locally a hull edge
    flips = 0
    while True:
        em = edge_map(T)
        if em is None:
            print('FAIL: a directed edge occurs twice')
            return 2
        bad = None
        for (u, v), f in em.items():
            if u > v:
                continue
            g = em.get((v, u))
            if g is None:
                print('FAIL: surface not closed at edge', (u, v))
                return 2
            w = [x for x in T[f] if x != u and x != v][0]
            x = [y for y in T[g] if y != u and y != v][0]
            # T[f] contains u->v ; orientation of (u,v,w) as stored
            fu = T[f]
            k = fu.index(u)
            if fu[(k + 1) % 3] != v:
                print('FAIL: edge map inconsistent')
                return 2
            if orient_sign(H, u, v, w, x) > 0:   # x strictly outside plane (u,v,w)
                bad = (u, v, w, x, f, g)
                break
        if bad is None:
            break
        u, v, w, x, f, g = bad
        T[f] = (u, x, w)
        T[g] = (x, v, w)
        flips += 1
        if flips > 100000:
            print('FAIL: too many flips')
            return 2
    # 3. combinatorics: closed oriented surface, all points, Euler, connected
    em = edge_map(T)
    for (u, v) in em:
        if (v, u) not in em:
            print('FAIL: not closed')
            return 2
    used = set(x for t in T for x in t)
    V, E, F = len(used), len(em) // 2, len(T)
    if V != N:
        print('FAIL: %d of %d points used' % (V, N))
        return 2
    if V - E + F != 2:
        print('FAIL: Euler characteristic %d' % (V - E + F))
        return 2
    adj = {i: set() for i in range(N)}
    for (u, v) in em:
        adj[u].add(v)
    seen, stack = {0}, [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    if len(seen) != N:
        print('FAIL: not connected')
        return 2
    # 4. orientation and hull-facet (empty circumcap) property, exact
    for (a, b, c) in T:
        if det3(pts[a], pts[b], pts[c]) <= 0:
            print('FAIL: negatively oriented triangle')
            return 2
    nviol = 0
    for (a, b, c) in T:
        for p in range(N):
            if p in (a, b, c):
                continue
            if orient_sign(H, a, b, c, p) > 0:
                nviol += 1
    exact = (nviol == 0)
    # 5. exact cos^2 of the covering radius
    hmin2 = None
    for t in T:
        D, q = h2(pts, t)
        if hmin2 is None or q < hmin2:
            hmin2 = q
    # 6. rigorous enclosure of R* in degrees
    import math
    approx = math.degrees(math.acos(math.sqrt(float(hmin2))))
    centre = Fr(format(approx, '.13f'))
    lo = centre - Fr(1, 10 ** 11)
    hi = centre + Fr(1, 10 ** 11)
    c2lo_lo, _ = cos2_bounds_deg(lo)
    _, c2hi_hi = cos2_bounds_deg(hi)
    # R* >= lo  iff  hmin2 <= cos^2(lo); certified if hmin2 <= lower bound of cos^2(lo)
    lo_ok = hmin2 <= c2lo_lo
    hi_ok = hmin2 >= c2hi_hi
    # 7. record test: R* <= R(N) - margin  iff  hmin2 >= cos^2(R(N)-margin)
    tgt = rec - margin
    _, tgt_up = cos2_bounds_deg(tgt)
    beats_rec = hmin2 >= tgt_up
    beats_ref = None
    if ref is not None:
        _, ref_up = cos2_bounds_deg(ref - margin)
        beats_ref = hmin2 >= ref_up
    print('points=%d triangles=%d edges=%d exact_flips=%d empty_caps=%s (violations %d)'
          % (N, F, E, flips, 'yes' if exact else 'NO', nviol))
    print('cos^2(R*) = %s/%s  (%d/%d digits)' % (str(hmin2.numerator)[:25] + '...', str(hmin2.denominator)[:25] + '...',
                                                  len(str(hmin2.numerator)), len(str(hmin2.denominator))))
    print('R* %s in [%.13f, %.13f] deg (certified lo:%s hi:%s)' % ('=' if exact else '<=', float(lo), float(hi), lo_ok, hi_ok))
    line = 'VERIFY N=%d R*_upper=%.13f deg record=%s margin=%s -> %s' % (
        N, float(hi), str(float(rec)), str(float(margin)),
        'BEATS RECORD BY MARGIN' if (beats_rec and hi_ok) else 'does NOT beat record by margin')
    if ref is not None:
        line += '; vs own polish of posted file %s: %s' % (str(float(ref)), 'BEATS' if (beats_ref and hi_ok) else 'does NOT beat')
    print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
