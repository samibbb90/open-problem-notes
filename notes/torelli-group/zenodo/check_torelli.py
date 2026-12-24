#!/usr/bin/env python3
"""Tests for the note "The minimal number of generators of the Torelli group" (version 2).

The proof in the note is by hand and does not depend on this program.  The tests are
  1  the automorphisms and word identities of Section 5,
  2  the identities between planes and the Key Lemma of Section 4,
  3  Theorem 8 for h = 3, by means of the list of planes in closure_h3.txt,
  4  the explicit elements (E1) to (E4) of Section 6.1 and the automorphism f in the proof of Corollary 17,
  5  the independence of the classes of the generators in H_1(I_g;F_2) for g = 4, 5, 6, 7.
usage: python3 check_torelli.py [closure_h3.txt]                                    (standard library only)
The last line is PASS (exit status 0).  If a test fails, a line beginning with FAIL is printed (exit status 1)."""
import os
import random
import sys
from itertools import combinations, product
from math import comb


def need(cond, what):
    if not cond:
        print('FAIL:', what)
        sys.exit(1)


# ------------------------------------------------------------------------------------------------ words and automorphisms
# The letters a_i, b_i of the free group are the numbers 2i-1, 2i; the inverse of a letter is its negative.
def red(w):
    out = []
    for t in w:
        if out and out[-1] == -t:
            out.pop()
        else:
            out.append(t)
    return tuple(out)


def inv(w): return tuple(-t for t in reversed(w))
def mul(*ws): return red(t for w in ws for t in w)
def pw(w, k): return red((w if k >= 0 else inv(w))*abs(k))
def com(x, y): return mul(x, y, inv(x), inv(y))                                  # [x,y] = x y x^-1 y^-1
def conj(q, x): return mul(q, x, inv(q))
def a(i): return (2*i-1,)
def b(i): return (2*i,)
def z(i): return com(a(i), b(i))
def zz(i, j): return mul(*[z(k) for k in range(i, j+1)])                         # z_i ... z_j (empty if i > j)


# An automorphism of a free group is a pair (f, g) of dictionaries, letter -> image; g is the inverse of f.
def ap(F, w): return red(s for t in w for s in (F[0][t] if t > 0 else inv(F[0][-t])))
def rev(F): return (F[1], F[0])


def after(*Fs):                                                                  # after(F, G, H): first H, then G, then F
    F = Fs[0]
    for G in Fs[1:]:
        F = ({t: ap(F, G[0][t]) for t in F[0]}, {t: ap(rev(G), F[1][t]) for t in F[0]})
    return F


def aut(rank, loop, f, g):                  # f, g: images of some letters, the other letters are fixed; loop must be fixed by f
    one = {t: (t,) for t in range(1, rank+1)}
    F = tuple({**one, **{k[0]: w for k, w in m.items()}} for m in (f, g))
    need(after(F, rev(F))[0] == one and after(rev(F), F)[0] == one, 'the two maps are not inverse to each other')
    need(ap(F, loop) == loop, 'an automorphism does not fix the loop around the boundary')
    return F


def gamma(h, f, g): return aut(2*h, zz(1, h), f, g)                              # an element of the group Gamma of Section 2.2
def twist_a(h, i): return gamma(h, {b(i): mul(b(i), a(i))}, {b(i): mul(b(i), inv(a(i)))})                         # b_i -> b_i a_i
def twist_b(h, i): return gamma(h, {a(i): mul(a(i), b(i))}, {a(i): mul(a(i), inv(b(i)))})                         # a_i -> a_i b_i
def rotation(h, i): return gamma(h, {a(i): conj(a(i), b(i)), b(i): inv(a(i))}, {a(i): inv(b(i)), b(i): conj(b(i), a(i))})  # rho_i


def kappa(h):                                                                                                     # (3.1)
    Z, W = zz(2, h), zz(1, h-1)
    return gamma(h, {**{x(j): x(j+1) for x in (a, b) for j in range(1, h)}, **{x(h): conj(inv(Z), x(1)) for x in (a, b)}},
                 {**{x(j+1): x(j) for x in (a, b) for j in range(1, h)}, **{x(1): conj(W, x(h)) for x in (a, b)}})


def swap(h, k):                                              # handle k -> z_k (handle k+1) z_k^-1, handle k+1 -> handle k
    return gamma(h, {**{x(k): conj(z(k), x(k+1)) for x in (a, b)}, **{x(k+1): x(k) for x in (a, b)}},
                 {**{x(k): x(k+1) for x in (a, b)}, **{x(k+1): conj(inv(z(k+1)), x(k)) for x in (a, b)}})


def tau_on(h, p):                                               # tau of Section 5.3 on the handles p, p+1 of a surface of genus h
    A, B, C, D = a(p), b(p), a(p+1), conj(a(p+1), b(p+1))
    e = mul(inv(B), D)
    return gamma(h, {A: mul(A, inv(e)), B: conj(e, B), C: mul(e, C)}, {A: mul(A, e), B: conj(inv(e), B), C: mul(inv(e), C)})


def abel(h, w):                                                                  # the class in H = Z^2h
    v = [0]*(2*h)
    for t in w:
        v[abs(t)-1] += 1 if t > 0 else -1
    return tuple(v)


# ----------------------------------------------------------------------------------------------------------- 1. Section 5
def test_section5(rng):
    for h in range(2, 7):
        Z, zeta, L, U = zz(2, h), zz(1, h-1), [x(j) for j in range(1, h) for x in (a, b)], [x(j) for j in range(2, h+1) for x in (a, b)]
        v, q = mul(inv(Z), b(1)), mul(zeta, a(h))
        Psi = gamma(h, {a(1): mul(a(1), Z), b(1): conj(inv(Z), b(1)), **{u: conj(v, u) for u in U}},
                    {a(1): mul(a(1), inv(v), inv(Z), v), b(1): conj(inv(v), b(1)), **{u: conj(inv(v), u) for u in U}})
        Phi = gamma(h, {**{u: conj(q, u) for u in L}, a(h): conj(zeta, a(h)), b(h): mul(b(h), inv(zeta))},
                    {**{u: conj(inv(q), u) for u in L}, a(h): conj(inv(q), a(h)), b(h): mul(b(h), inv(q), zeta, q)})
        need(all(ap(Psi, x) == conj(mul(inv(Z), b(1)), x) for x in U+[b(1)]), 'Psi on <b_1,U>')
        need(all(ap(Phi, x) == conj(mul(zeta, a(h)), x) for x in L+[a(h)]), 'Phi on <L,a_h>')
        K = kappa(h)
        need(all(ap(K, x(j)) == x(j+1) for x in (a, b) for j in range(1, h)) and all(ap(K, x(h)) == conj(inv(Z), x(1)) for x in (a, b)), 'kappa')
        for i in range(1, h+1):
            t1, t2, R = twist_a(h, i), twist_b(h, i), rotation(h, i)
            need(R == after(rev(t1), t2, rev(t1)), 'rho_i as a product of twists')
            need(all(ap(F, z(i)) == z(i) for F in (t1, t2, R)), 'an element of Gamma_i does not fix z_i')
        for _ in range(20):                                                                        # the identity in 5.4 (iii)
            x = red(rng.choice((1, -1, 2, -2)) for _ in range(6))
            r = red(rng.choice((2*h-1, 1-2*h, 2*h, -2*h)) for _ in range(6))
            nu = com(Z, r)
            need(conj(Z, r) == mul(nu, r) and com(mul(nu, r), x) == mul(nu, com(r, x), conj(x, inv(nu))), 'Section 5.4, (iii)')
    A, B, C, D0, z1 = a(1), b(1), a(2), b(2), z(1)                                                 # genus 2: a, b, c, d in the note
    tau, rho1, rho2, td = tau_on(2, 1), rotation(2, 1), rotation(2, 2), twist_b(2, 2)
    D, x, e, n6 = conj(C, D0), inv(mul(C, D0)), mul(inv(B), conj(C, D0)), range(-6, 7)
    loop = com(D, inv(B))
    need(ap(tau, e) == e and ap(tau, z1) == mul(z1, loop), '(5.2)')
    need(ap(rho2, C) == D and ap(rho2, B) == B, 'Step 1')
    need(mul(inv(C), inv(e)) == mul(x, B) and mul(x, D) == inv(C) and ap(rev(td), x) == inv(C) and ap(rev(td), z1) == z1, 'Step 3, x')
    for j in n6:
        need(ap(tau, mul(pw(B, j), inv(C))) == mul(conj(mul(inv(B), D), pw(B, j)), x, B), 'Step 3, tau')
        need(mul(pw(B, j+1), x, loop) == mul(pw(B, j+1), inv(C), inv(B), inv(D), B) and
             mul(pw(B, j), inv(C), inv(D), B) == mul(pw(B, j), x, B), 'Step 3, the commutator')
        need(mul(A, pw(B, j+1), inv(A), pw(B, -j-1)) == mul(A, pw(B, j), inv(A), pw(B, -j), conj(pw(B, j), z1)), 'Step 4, (5.3)')
    for m, n in product(range(7), repeat=2):                                                       # Step 4: (E) -> (5.4)
        need(mul(ap(rho1, mul(pw(A, m), pw(B, n+1), A)), A) == mul(conj(A, pw(B, m)), pw(A, -n), B) and
             mul(ap(rho1, mul(pw(A, m+1), pw(B, n+1))), A) == mul(conj(A, pw(B, m+1)), pw(A, -n)), 'Step 4, the first relation in (5.4)')
        need(mul(ap(rho1, mul(pw(B, m+1), pw(A, -n), B)), A) == mul(pw(A, -m), pw(B, -n), inv(A)) and
             mul(ap(rho1, mul(pw(B, m+2), pw(A, -n))), A) == mul(pw(A, -m-1), pw(B, -n)), 'Step 4, the second relation in (5.4)')
        need(mul(ap(rho1, mul(pw(A, -m), pw(B, -n), inv(A))), A) == mul(conj(A, pw(B, -m)), pw(A, n+1), inv(B)) and
             mul(ap(rho1, mul(pw(A, -m-1), pw(B, -n))), A) == mul(conj(A, pw(B, -m-1)), pw(A, n+1)), 'Step 4, the third relation in (5.4)')


# ----------------------------------------------------------------------------------------------------------- 2. Section 4
# Vectors of Z^2h in the coordinates x_1, y_1, ..., x_h, y_h.  The plane <X,Y> is represented by the coordinates of X^Y.
def om(u, v): return sum(u[i]*v[i+1]-u[i+1]*v[i] for i in range(0, len(u), 2))
def vadd(*vs): return tuple(map(sum, zip(*vs)))
def vmul(c, v): return tuple(c*t for t in v)
def biv(X, Y): return tuple(X[i]*Y[j]-X[j]*Y[i] for i, j in combinations(range(len(X)), 2))
def unit(h): return [tuple(int(i == j) for i in range(2*h)) for j in range(2*h)]


def families(x, y):
    return (lambda i, u: (x[i], vadd(y[i], u)), lambda i, u: (vadd(x[i], u), y[i]),
            lambda i, s, u: (vadd(x[i], u), vadd(y[i], vmul(s, u))))


def planes(h):                                       # the set S_0 of Section 4.4 with sigma = -1, j(i) = i+1 for i < h, j(h) = h-1
    e = unit(h)
    x, y = dict(enumerate(e[0::2], 1)), dict(enumerate(e[1::2], 1))
    A, B, C = families(x, y)
    S = [(x[i], y[i]) for i in range(1, h)]
    for i, j in combinations(range(1, h+1), 2):
        for u in (x[j], vmul(-1, y[j])):
            S += [A(i, u), B(i, u)]
    for i in range(1, h+1):
        j = i+1 if i < h else h-1
        S += [A(i, vadd(x[j], y[j])), B(i, vadd(x[j], y[j]))]
    return S+[C(1, -1, vmul(-1, vadd(x[2], y[2])))]


def splits(whole, *parts):                         # is the sum of the planes in whole the orthogonal sum of the planes in parts?
    ok = all(om(X, Y) == 1 for X, Y in whole+list(parts))
    ok &= all(om(u, v) == 0 for P, Q in combinations(parts, 2) for u in P for v in Q)
    return ok and vadd(*[biv(*P) for P in whole]) == vadd(*[biv(*P) for P in parts])


def test_planes(rng):
    count = 0
    for h in (3, 4, 5):
        e = unit(h)
        for _ in range(100):
            x, y = e[0::2], e[1::2]
            for _ in range(rng.randrange(12)):                                   # a random frame
                (i, j), s, k = rng.sample(range(h), 2), rng.choice((1, -1)), rng.randrange(3)
                if k == 0:
                    y[i] = vadd(y[i], vmul(s, x[i]))
                elif k == 1:
                    x[i] = vadd(x[i], vmul(s, y[i]))
                else:
                    y[i], y[j] = vadd(y[i], vmul(s, x[j])), vadd(y[j], vmul(s, x[i]))
            A, B, C = families(x, y)
            V = list(zip(x, y))
            (i, j, k), s, t = rng.sample(range(h), 3), rng.choice((1, -1)), rng.choice((1, -1))

            def vec(ls): return vadd(*[vmul(rng.randrange(-4, 5), v) for l in ls for v in V[l]])
            # 4.2
            need(splits([V[i], V[j]], A(i, vmul(s, x[j])), A(j, vmul(s, x[i]))) and
                 splits([V[i], V[j]], A(i, vmul(s, y[j])), B(j, vmul(-s, x[i]))) and
                 splits([V[i], V[j]], B(i, vmul(s, x[j])), A(j, vmul(-s, y[i]))) and
                 splits([V[i], V[j]], B(i, vmul(s, y[j])), B(j, vmul(s, y[i]))), '(4.1)')
            # 4.3
            rest = [l for l in range(h) if l != i]
            us = {l: vec([l]) for l in rest}
            Wu = {l: tuple(vadd(v, vmul(-om(v, us[l]), x[i])) for v in V[l]) for l in rest}
            need(splits(V, A(i, vadd(*us.values())), *Wu.values()) and
                 all(splits([V[i], V[l]], A(i, us[l]), Wu[l]) for l in rest), 'Section 4.3')
            # 4.5, with u in V_j primitive and om(u,u1) = 1
            m = [(1, 0), (0, 1)]
            for _ in range(4):
                m = [(m[0][0]+s*m[1][0], m[0][1]+s*m[1][1]), m[0] if s < 0 else vmul(-1, m[0])] if rng.random() < .5 else m
                m = [m[0], (m[1][0]+m[0][0], m[1][1]+m[0][1])]
            d = m[0][0]*m[1][1]-m[0][1]*m[1][0]
            u, u1 = vadd(vmul(m[0][0], x[j]), vmul(m[0][1], y[j])), vmul(d, vadd(vmul(m[1][0], x[j]), vmul(m[1][1], y[j])))
            need(splits([V[i], V[j]], C(i, s, u), (u, vadd(u1, vmul(s, x[i]), vmul(-1, y[i])))), '(4.2)')
            c, w = vadd(x[j], y[j]), vec([l for l in range(h) if l != j])
            need(biv(c, vadd(y[j], w)) == biv(*C(j, -1, vmul(-1, w))), '(4.3)')
            # Lemma 13
            w = vec(rest)
            need(biv(vadd(x[i], w), vadd(y[i], vmul(s, x[i]))) == biv(*C(i, -s, w)) and
                 biv(vadd(x[i], vmul(s, y[i])), vadd(y[i], w)) == biv(*C(i, -s, vmul(-s, w))), 'Lemma 13, (i) and (ii)')
            yi, yj = vadd(y[i], vmul(s, x[j])), vadd(y[j], vmul(s, x[i]))
            V1, V2, r = (x[i], yi), (x[j], yj), vec([k])
            p, q1 = rng.randrange(-4, 5), rng.randrange(-4, 5)
            need(biv(x[i], vadd(yi, vmul(p, x[j]), vmul(q1, yj), r)) == biv(*A(i, vadd(vmul(s+p, x[j]), vmul(q1, y[j]), r))) and
                 splits([V1, V2], (vadd(x[i], vmul(t, x[j])), yi), (x[j], vadd(yj, vmul(-t, yi)))) and
                 splits([V1, V[k]], (vadd(x[i], vmul(t, x[k])), yi), A(k, vmul(-t, yi))) and
                 splits([V1, V[k]], (vadd(x[i], vmul(t, y[k])), yi), B(k, vmul(t, yi))) and
                 splits([V1, V[k]], (vadd(x[i], x[k], y[k]), yi), C(k, -1, yi)) and
                 biv(vadd(x[i], vmul(-s, yj)), yi) == biv(*B(j, vmul(s, y[i]))), 'Lemma 13, (iii)')
            count += 1
    return count


def test_key_lemma():                 # vectors (p,q,r,s) = p x_j + q y_j + r x_k + s y_k with entries in {-2,...,2}, all choices of signs in (2)
    box = set(product(range(-2, 3), repeat=4))
    cuts = (lambda p, q, r, s: ((p, q, 0, 0), (0, 0, r, s)),                     # V_j | V_k, Q_1 | Q_1', ..., Q_4 | Q_4'
            lambda p, q, r, s: ((p-s, q, q, 0), (s, 0, r-q, s)), lambda p, q, r, s: ((p+r, q, 0, q), (-r, 0, r, s-q)),
            lambda p, q, r, s: ((p, q+s, p, 0), (0, -s, r-p, s)), lambda p, q, r, s: ((p, q-r, 0, p), (0, r, r, s-p)))
    rules = [t for u in box for c in cuts for t in [(*c(*u), u)] if u not in t[:2] and t[0] in box and t[1] in box]
    need(all(vadd(t[0], t[1]) == t[2] for t in rules), 'Lemma 10, decompositions')
    n, corner = 0, set(product((-1, 0, 1), repeat=4))
    for s in product((1, -1), repeat=4):
        for m, k in product(((1, 1), (1, -1), (-1, 1), (-1, -1), None), (0, 2)):
            D = {(0, 0, 0, 0), (s[0], 0, 0, 0), (0, s[1], 0, 0), (0, 0, s[2], 0), (0, 0, 0, s[3])}
            if m:
                D.add((0,)*k+m+(0,)*(2-k))
            grown = True
            while grown:                                                         # two of u, u', u+u' in D => the third in D
                grown = False
                for t in rules:
                    if (t[0] in D)+(t[1] in D)+(t[2] in D) == 2:
                        D.update(t)
                        grown = True
            need(corner <= D if m else not corner <= D, 'Lemma 10')        # without the mixed vector it must fail
            n += bool(m)
    return n


# ----------------------------------------------------------------------------------------- 3. the list of planes for h = 3
def test_list(name):
    try:
        lines = open(name, encoding='ascii').read().splitlines()
        rows = [tuple(map(int, l.split())) for l in lines if not l.startswith('#')]
    except (OSError, ValueError) as err:
        need(False, 'cannot read the list of planes: %s' % err)
    S, e, known = planes(3), unit(3), []
    need(len(rows) == 414 and all(len(r) == 14 for r in rows), 'the list must have 414 rows of 14 numbers')
    for n, r in enumerate(rows, 1):
        p, q, X, Y = r[0], r[1], r[2:8], r[8:]
        need(om(X, Y) == 1, 'row %d is not a plane' % n)
        if n <= 21:
            need(p == q == 0 and biv(X, Y) == biv(*S[n-1]), 'row %d is not the plane number %d of S_0' % (n, n))
        else:
            need(1 <= p < q < n and splits(list(zip(e[0::2], e[1::2])), known[p-1], known[q-1], (X, Y)), 'row %d does not follow' % n)
        known.append((X, Y))
    keys, images = {biv(*V) for V in known}, 0
    need(len(keys) == 414, 'the planes in the list are not all different')
    for s in (1, -1):
        moves = [{2*i+1: 2*i} for i in range(3)]+[{2*i: 2*i+1} for i in range(3)]                             # (i) and (ii)
        moves += [{2*i+1: 2*j, 2*j+1: 2*i} for i, j in combinations(range(3), 2)]                             # (iii)
        for m in moves:
            img = [vadd(e[k], vmul(s, e[m[k]])) if k in m else e[k] for k in range(6)]
            for V in S:
                X, Y = [vadd(*[vmul(c, w) for c, w in zip(u, img)]) for u in V]
                need(biv(X, Y) in keys, 'the image of a plane of S_0 under a move is missing')
                images += 1
    return len(rows), images


# ----------------------------------------------------------------------------------------------------------- 4. Section 6
def explicit(h):              # the elements (E1)-(E4) of Section 6.1 in this order, each with an automorphism that maps z_1 to it
    out, K = [], kappa(h)

    def add(i, j, left, right):                                  # z_i [v,w'], v in handle i, w' in handle j or a conjugate of handle j
        p = i if i < j else i-1                                                                         # first use the handles p, p+1
        move = [swap(h, k) for k in range(j-1, i, -1)] if i < j else [rev(swap(h, i-1))]       # handle j comes behind handle i
        psi1 = {'b': [], 'a': [rotation(h, p)], 'ab': [twist_b(h, p), rotation(h, p)]}[left]
        r = rev(rotation(h, p+1))
        psi2 = {'a': [r], 'b': [r, r], 'ab': [twist_b(h, p+1), r]}[right]
        F = after(*move, *psi1, *psi2, rev(tau_on(h, p)), *[K]*(p-1))
        v = {'b': b(i), 'a': inv(a(i)), 'ab': inv(mul(a(i), b(i)))}[left]
        w = {'a': inv(a(j)), 'b': b(j), 'ab': inv(mul(a(j), b(j)))}[right]
        out.append((mul(z(i), com(v, conj(zz(i+1, j-1) if i < j else inv(z(i)), w))), F))

    for i in range(1, h):
        out.append((z(i), after(gamma(h, {}, {}), *[K]*(i-1))))
    for i, j in combinations(range(1, h+1), 2):
        for right in 'ab':
            add(i, j, 'a', right)
            add(i, j, 'b', right)
    for i in range(1, h+1):
        add(i, i+1 if i < h else h-1, 'a', 'ab')
        add(i, i+1 if i < h else h-1, 'b', 'ab')
    add(1, 2, 'ab', 'ab')
    return out


def test_explicit():
    count = 0
    for h in range(3, 7):
        els, S = explicit(h), planes(h)
        need(len(els) == len(S) == h*(2*h+1) == len({biv(*V) for V in S}), 'number of explicit elements')
        for (w, F), V in zip(els, S):
            need(ap(F, z(1)) == w and biv(abel(h, ap(F, a(1))), abel(h, ap(F, b(1)))) == biv(*V), 'explicit elements of Section 6.1')
            count += 1
    return count


def test_boundary():                                                       # Corollary 17: genus g, further boundary loops zeta_1, ..., zeta_m
    count = 0
    for g, m in product(range(1, 6), range(1, 6)):
        zeta = [(2*g+j,) for j in range(1, m+1)]
        rank, last = 2*g+m, mul(zz(1, g), *zeta)
        for j in range(m):
            w = mul(*zeta[:j])
            E = conj(w, zeta[j])
            v = mul(inv(E), b(g))
            f = aut(rank, last, {a(g): mul(a(g), E), b(g): conj(inv(E), b(g)), zeta[j]: conj(inv(w), conj(v, E))},
                    {a(g): mul(a(g), conj(inv(v), inv(E))), b(g): mul(conj(inv(v), E), v), zeta[j]: conj(inv(w), conj(inv(v), E))})
            second = aut(rank, last, {a(g): mul(a(g), b(g))}, {a(g): mul(a(g), inv(b(g)))})
            # the first twist fixes v and a_g E a_g^-1, so it maps E to v^-1 E v and b_g = E v to v^-1 E v^2
            first = aut(rank, last, {a(g): mul(a(g), v), b(g): mul(conj(inv(v), E), v), zeta[j]: conj(inv(w), conj(inv(v), E))},
                        {a(g): mul(a(g), inv(v)), b(g): mul(conj(v, E), v), zeta[j]: conj(inv(w), conj(v, E))})
            need(mul(z(g), E) == mul(conj(a(g), E), com(a(g), v)) and ap(first, v) == v and
                 ap(first, conj(a(g), E)) == conj(a(g), E) and f == after(rev(first), second), 'Corollary 17, the twists')
            need(mul(inv(a(g)), ap(f, a(g))) == E and conj(inv(w), E) == zeta[j] and
                 all(sum((s > 0)-(s < 0) for s in ap(f, (t,)) if abs(s) == u) == (t == u) for t in range(1, 2*g+1) for u in range(1, 2*g+1)) and
                 all(sum((s > 0)-(s < 0) for s in ap(f, y) if abs(s) == u) == 0 for y in zeta for u in range(1, 2*g+1)), 'Corollary 17, f')
            count += 1
    return count


# ---------------------------------------------------------------------------------------------- 5. independence in homology
def test_independence(h):
    # The variables 0..2h-1 are x_1, y_1, ..., x_h, y_h, and 2h, 2h+1 are the classes of alpha, beta.  A polynomial is a set of sets.
    n = 2*h+2

    def bar(u):                                                                  # Johnson's map u -> u-bar
        p = {frozenset([i]) for i in range(2*h) if u[i] % 2}
        return p ^ ({frozenset()} if sum(u[i]*u[i+1] for i in range(0, 2*h, 2)) % 2 else set())

    def times(p, q):
        r = set()
        for s, t in product(p, q):
            r ^= {s | t}
        return r
    arf = {frozenset([i, i+1]) for i in range(0, n, 2)}
    relations = [arf]+[times(arf, {frozenset([i])}) for i in range(n)]
    shared = [{frozenset(t)} for k in range(4) for t in combinations(range(2*h), k)]
    side = [times({frozenset([c]), frozenset()}, times(bar(X), bar(Y))) for c in (2*h, 2*h+1) for X, Y in planes(h)]
    pivots, rank = {}, []
    for p in relations+shared+side:
        p = set(p)
        while p:
            m = max(p, key=lambda t: (len(t), sorted(t)))
            if m not in pivots:
                pivots[m] = p
                break
            p ^= pivots[m]
        rank.append(bool(p))
    g, total = h+1, len(shared)+len(side)
    need(all(rank) and total == comb(2*g+1, 3) == sum(k*k for k in range(1, 2*g, 2)) and
         len(shared) == comb(2*h+1, 3)+2*h+1 and len(side) == 2*h*(2*h+1), 'independence for g = %d' % g)
    return '%d = %d+%d' % (total, len(shared), len(side))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    name = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'closure_h3.txt')
    rng = random.Random(1)
    test_section5(rng)
    print('1  automorphisms and word identities of Section 5 for h = 2,...,6: ok')
    print('2  identities of Section 4 for %d random frames; Key Lemma for %d choices of signs: ok' % (test_planes(rng), test_key_lemma()))
    print('3  h = 3: %d planes derived from the 21 planes of S_0, all %d images under the moves found: ok' % test_list(name))
    print('4  %d explicit elements of Section 6.1 for h = 3,...,6; %d automorphisms f of Section 6.3: ok' % (test_explicit(), test_boundary()))
    print('5  independent classes in H_1(I_g;F_2): %s for g = 4, 5, 6, 7: ok' % ', '.join(test_independence(h) for h in range(3, 7)))
    print('PASS')


if __name__ == '__main__':
    main()
