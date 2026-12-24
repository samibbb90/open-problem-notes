#!/usr/bin/env python3
"""Kauffman brackets of tangles with six ends at A = exp(pi*i/8), in exact arithmetic (note "The 4-move conjecture for 3-bridge knots").

usage:  python3 check_bracket.py [graphs.txt]        (standard library only; about two seconds)
The last line is PASS (exit status 0) or FAIL (exit status 1).

1. The vectors v and d of Proposition 4: <t0*s4> = v, <t0*s4*c> = v + d, and c maps d to d.  So <t0*s4*c^n> = v + n*d for all integers n.
2. A test of (F3) that is not needed for the proof.  4-moves and isotopies multiply the bracket by powers of A.  So the bracket of
   t0*s4*u^-1*c^(+-1)*u must be a power of A times the bracket of one of the 13 tangles t0*s4, t0*s4*j1*s1^k, t0*s4*j2*s1^k, t0*s4*j3*s1^k.
   This is tested for the 480 words, with the 240 words u of graph 6 in graphs.txt.
3. A remark in Section 9, not needed for the proof: s_i maps d to A*d, each of the 480 words u^-1*c^(+-1)*u maps every vector w to
   w + f(w)*d with a linear form f, and the 240 different linear forms f that occur form a root system of type E8.

Elements of Z[A] with A^8 = -1 are tuples of eight integers, the coefficients of 1, A, ..., A^7.  A vector is a dictionary that gives the
coefficient of each crossingless pairing of the ends; a pairing p is a tuple, p[e] is the partner of the end e (ends 0, ..., 5).
"""
import re, sys
from fractions import Fraction


def fail(text):
    print(text)
    print("FAIL")
    sys.exit(1)


def need(condition, text):
    if not condition:
        fail("problem: " + text)


ZERO, ONE = (0,)*8, (1,) + (0,)*7


def times(z, k):                                             # z * A^k
    z = list(z)
    for _ in range(k % 16):
        z = [-z[7]] + z[:7]
    return tuple(z)


def plus(*zs):
    return tuple(map(sum, zip(*zs)))


def minus(z):
    return tuple(-a for a in z)


def product_in_ring(y, z):
    return plus(*(tuple(a*b for b in times(z, k)) for k, a in enumerate(y)))


def crossing(v, a):                                          # s_i = A + A^-1 e_i and s_i^-1 = A^-1 + A e_i;  a closed curve counts -A^2 - A^-2
    i, sign, r = abs(a)-1, 1 if a > 0 else -1, {}
    for p, z in v.items():
        r[p] = plus(r.get(p, ZERO), times(z, sign))
        z = times(z, -sign)
        if p[i] == i+1:
            q, z = p, plus(minus(times(z, 2)), minus(times(z, -2)))
        else:
            q = list(p)
            q[p[i]], q[p[i+1]], q[i], q[i+1] = p[i+1], p[i], i+1, i
            q = tuple(q)
        r[q] = plus(r.get(q, ZERO), z)
    return {p: z for p, z in r.items() if z != ZERO}


def braid(v, w):
    for a in w:
        v = crossing(v, a)
    return v


def inverse(w):
    return [-a for a in reversed(w)]


def combine(v, n, d):                                        # v + n*d
    r = {p: plus(v.get(p, ZERO), tuple(n*a for a in d.get(p, ZERO))) for p in set(v) | set(d)}
    return {p: z for p, z in r.items() if z != ZERO}


def same(v, w):                                              # w = A^k * v for some k
    return set(v) == set(w) and any(all(times(v[p], k) == w[p] for p in v) for k in range(16))


def words_u(name):                                           # the words u along the tree of graph 6
    try:
        lines = [z.split() for z in open(name, encoding="ascii") if not z.startswith("#")]
    except (OSError, UnicodeDecodeError) as problem:
        fail("cannot read %s: %s" % (name, problem))
    need(["graph", "6", "5", "240"] in lines, "graph 6 is missing")
    pos, words = lines.index(["graph", "6", "5", "240"])+1, [[]]
    for x, z in enumerate(lines[pos+1:pos+240], 1):
        need(len(z) == 7 and re.fullmatch(r"\d+", z[0]) and int(z[0]) < x and re.fullmatch("-?[1-5]", z[1]), "bad line in graph 6")
        words.append(words[int(z[0])] + [int(z[1])])
    need(len(words) == 240, "graph 6 is too short")
    return words


def determinant_and_rank(rows):
    m, det, rank = [[Fraction(a) for a in r] for r in rows], Fraction(1), 0
    for col in range(len(m[0])):
        i = next((i for i in range(rank, len(m)) if m[i][col] != 0), None)
        if i is None:
            det = Fraction(0)
            continue
        if i != rank:
            m[rank], m[i], det = m[i], m[rank], -det
        det *= m[rank][col]
        for i in range(rank+1, len(m)):
            k = m[i][col]/m[rank][col]
            if k:
                m[i] = [a-k*b for a, b in zip(m[i], m[rank])]
        rank += 1
        if rank == len(m):
            break
    return det, rank


def e8(roots):
    """Is this set of 240 integer vectors a root system of type E8, for a suitable scalar product?
    For two roots x and y with x != y and x != -y the product must be 1, -1 or 0 if x - y is a root, if x + y is a root, or if neither is a root.
    By this rule we find the products of the simple roots of a generic order.  They must be given by the diagram E8.  Then every positive
    root is written as a sum of simple roots, and its norm must be 2.  The lattice E8 has exactly 240 vectors of norm 2, so the set is
    the root system E8."""
    minus_, plus_ = lambda x, y: tuple(a-b for a, b in zip(x, y)), lambda x, y: tuple(a+b for a, b in zip(x, y))
    height = lambda x: sum(a*7919**k for k, a in enumerate(x))
    positive = sorted((x for x in roots if height(x) > 0), key=height)
    if len(roots) != 240 or len(positive) != 120 or any(minus(x) not in roots for x in roots):
        return False
    sums = {plus_(x, y) for x in positive for y in positive}
    simple = [x for x in positive if x not in sums]
    gram = [[2 if x == y else 1 if minus_(x, y) in roots else -1 if plus_(x, y) in roots else 0 for y in simple] for x in simple]
    neighbours = sorted(sum(a == -1 for a in row) for row in gram)
    if (len(simple) != 8 or any(a == 1 for row in gram for a in row) or neighbours != [1, 1, 1, 2, 2, 2, 2, 3]
            or determinant_and_rank(gram)[0] != 1 or determinant_and_rank(list(roots))[1] != 8):
        return False                                         # 8 vertices, 7 edges, determinant 1: only the diagram E8 has these properties
    coefficients = {x: tuple(int(x == y) for y in simple) for x in simple}
    for x in positive:
        if x not in coefficients:
            i = next((i for i in range(8) if minus_(x, simple[i]) in coefficients), None)
            if i is None:
                return False
            coefficients[x] = plus_(coefficients[minus_(x, simple[i])], coefficients[simple[i]])
    return all(sum(a[i]*gram[i][k]*a[k] for i in range(8) for k in range(8)) == 2 for a in coefficients.values())


C = [2, 1, 1, -2, 3, 2, 2, -3, 2, -1, -1, -2, 3, -2, -2, -3]
J1 = [2, -1, 3, -2, 3, -2, 1, 3, -2]
J2 = [2, -3, 2, -1, 2, 3, 3, -2, 1, -2, 3, -2]
J3 = [2, -1, 3, -2, 3, -2, 1, 1, -2, 3, -2, 1, 1, -2, 3, -2, 1, 3, -2]


def main():
    need(len(sys.argv) <= 2, "usage: python3 check_bracket.py [graphs.txt]")
    # pairings 12|34|56, 12|36|45, 14|23|56, 16|23|45, 16|25|34 of the ends 1, ..., 6
    P = [(1, 0, 3, 2, 5, 4), (1, 0, 5, 4, 3, 2), (3, 2, 1, 0, 5, 4), (5, 2, 1, 4, 3, 0), (5, 4, 3, 2, 1, 0)]
    A = lambda k: times(ONE, k)
    for p in P:
        for i in range(1, 6):
            need(braid({p: ONE}, [i]*4) == {p: A(4)} and braid({p: ONE}, [i, -i]) == {p: ONE}, "s_i^4 = A^4")
    v = braid({P[0]: ONE}, [4])
    need(v == {P[0]: A(1), P[1]: A(-1)}, "the vector v")
    b = plus(A(7), A(7), minus(A(3)), minus(A(3)))           # b = 2*(A^7 - A^3)
    m = tuple(-4*a for a in A(1))
    d = dict(zip(P, (m, b, b, m, b)))
    need(braid(v, C) == combine(v, 1, d) and braid(d, C) == d, "the vector d")
    w = z = v
    for n in range(1, 11):                                   # the formula itself, for |n| <= 10
        w, z = braid(w, C), braid(z, inverse(C))
        need(w == combine(v, n, d) and z == combine(v, -n, d), "the formula for the bracket of t0*s4*c^n")
        need(w[P[0]] == tuple((1-4*n)*a for a in A(1)) and z[P[0]] == tuple((1+4*n)*a for a in A(1)), "the first entry")
    print("1. s_i^4 = A^4; <t0*s4*c^n> = v + n*d with first entry (1-4n)*A: ok")

    target = [v] + [braid(v, j + [1]*k) for j in (J1, J2, J3) for k in range(4)]
    need(not any(same(target[i], target[k]) for i in range(13) for k in range(i)), "two of the 13 brackets agree up to powers of A")
    count = [0]*13
    for u in words_u(sys.argv[1] if len(sys.argv) > 1 else "graphs.txt"):
        for c in (C, inverse(C)):
            w = braid(v, inverse(u) + c + u)
            hit = [i for i in range(13) if same(w, target[i])]
            need(len(hit) == 1, "a bracket is not in the list")
            count[hit[0]] += 1
    need(count == [120] + [64]*4 + [24]*4 + [2]*4, "number of words for each of the 13 tangles")
    print("2. the 13 brackets are different up to powers of A; the 480 words are distributed as 120 + 4*64 + 4*24 + 4*2: ok")

    need(all(braid(d, [i]) == {p: times(z, 1) for p, z in d.items()} for i in range(1, 6)), "s_i maps d to A*d")
    forms = set()
    for u in words_u(sys.argv[1] if len(sys.argv) > 1 else "graphs.txt"):
        for c in (C, inverse(C)):
            f = []
            for p in P:                                      # p is mapped to p + f(p)*d; the first entry of d is -4A, so f(p) = -(first entry)*A^-1/4
                change = combine(braid({p: ONE}, inverse(u) + c + u), -1, {p: ONE})
                g = minus(times(change.get(P[0], ZERO), -1))                                     # 4*f(p)
                need(all(tuple(4*a for a in change.get(q, ZERO)) == product_in_ring(g, d[q]) for q in P), "the change is not a multiple of d")
                f += g
            forms.add(tuple(f))
    need(e8(forms), "the linear forms do not form a root system of type E8")
    print("3. the 480 words act as %d translations, a root system of type E8: ok" % len(forms))
    print("PASS")


if __name__ == "__main__":
    try:
        main()
    except Exception as problem:                             # damaged input that no other test has found
        fail("problem: %s" % (problem or type(problem).__name__))
