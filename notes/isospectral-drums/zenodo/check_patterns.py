#!/usr/bin/env python3
"""Finite checks 2 and 3 of the note "Isospectral drums with four-sided tiles" (Proposition 3 and Theorem 2).

usage: python3 check_patterns.py [certificate.txt]     Python 3.6 or later, no packages, about 5 seconds

A pattern is a list of permutations of the tiles 0, ..., N-1, one for each glued side (x -> x if the side is not glued).
The last line is PASS (exit status 0) or FAIL (exit status 1).
"""
import os
import re
import sys
from itertools import combinations, permutations, product


class Failure(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Failure(message)


# ---------------------------------------------------------------- input

def read(name):
    four, tree, other = {}, {}, {'QUAD': 0, 'PAIR': 0, 'TILE': 0, 'CORNER': 0}
    with open(name, encoding='ascii') as f:
        for line in f:
            t = line.split(None, 5)
            if not t or t[0].startswith('#'):
                continue
            if t[0] == 'FOURSIDED':
                need(len(t) == 6 and t[1] not in four, 'row ' + line.strip())
                f4 = t[2:5]+[t[5].strip()]
                need(all(re.fullmatch('[01]{4}', x) for x in f4), 'row ' + line.strip())
                four[t[1]] = [[int(c) for c in x] for x in f4]
            elif t[0] == 'TREE':
                need(len(t) == 6 and re.fullmatch(r'(\([0-9]+ [0-9]+\))+\s*', t[5]), 'row ' + line.strip())
                n, side, p = int(t[2]), int(t[3]), list(range(int(t[2])))
                need(side in (1, 2, 3) and t[4] in ('A', 'B') and (t[1], side, t[4]) not in tree, 'row ' + line.strip())
                for a, b in re.findall(r'\(([0-9]+) ([0-9]+)\)', t[5]):
                    a, b = int(a), int(b)
                    need(a < b < n and p[a] == a and p[b] == b, 'row ' + line.strip())
                    p[a], p[b] = b, a
                tree[t[1], side, t[4]] = tuple(p)
            else:
                need(t[0] in other, 'unknown row ' + line.strip()[:60])
                other[t[0]] += 1
    need(other == {'QUAD': 1, 'PAIR': 2, 'TILE': 60, 'CORNER': 80}, 'wrong numbers of rows: %s' % other)
    need(list(four) == ['I', 'II', 'III', 'IV', 'V', 'VI'], 'the rows FOURSIDED must be I, ..., VI')
    names = ['7_%d' % k for k in range(1, 4)]+['13_%d' % k for k in range(1, 10)]+['15_%d' % k for k in range(1, 5)]
    need(set(tree) == {(k, s, m) for k in names for s in (1, 2, 3) for m in 'AB'}, 'the rows TREE are not complete')
    pairs = {k: tuple(tuple(tree[k, s, m] for s in (1, 2, 3)) for m in 'AB') for k in names}
    need(all(len(p) == int(k.split('_')[0]) for k in names for q in pairs[k] for p in q), 'numbers of tiles')
    return four, pairs


# ---------------------------------------------------------------- patterns

def canon(P):
    """equal for two patterns if and only if a renumbering of the tiles turns one into the other (P transitive)"""
    n = len(P[0])
    kind = [tuple(p[x] != x for p in P) for x in range(n)]
    rare = min(set(kind), key=lambda k: (kind.count(k), k))
    best = None
    for root in range(n):
        if kind[root] == rare:
            number, order, code = {root: 0}, [root], []
            for x in order:
                for p in P:
                    if p[x] not in number:
                        number[p[x]] = len(order)
                        order.append(p[x])
                    code.append(number[p[x]])
            if best is None or code < best:
                best = code
    return tuple(best)


def transitive(P):
    seen, todo = {0}, [0]
    for x in todo:
        for p in P:
            if p[x] not in seen:
                seen.add(p[x])
                todo.append(p[x])
    return len(seen) == len(P[0])


def pairs_of_tiles(p):
    return sum(p[x] != x for x in range(len(p)))//2


def corner(p, q):
    """the closed circuits (numbers of tiles) and the largest open fan at the corner between two sides"""
    n, seen, closed, fan = len(p), set(), [], 0
    for start in range(n):
        if start not in seen:
            orbit, todo = {start}, [start]
            for x in todo:
                for y in (p[x], q[x]):
                    if y not in orbit:
                        orbit.add(y)
                        todo.append(y)
            seen |= orbit
            if any(p[x] == x or q[x] == x for x in orbit):
                fan = max(fan, len(orbit))
            else:
                closed.append(len(orbit))
    return closed, fan


def classes(found, symmetries):
    """found: {(canon(A), canon(B)): (A, B)} for ordered lists of sides.  Classes up to renumbering the tiles, the given
    renumberings of the sides, and exchange of A and B; for each class the number of ordered lists in it"""
    out = {}
    for A, B in found.values():
        out.setdefault(name_of_class(A, B, symmetries), []).append((A, B))
    return out


def name_of_class(A, B, symmetries):
    c = [(canon([A[i] for i in s]), canon([B[i] for i in s])) for s in symmetries]
    return min(min(x, y)+max(x, y) for x, y in c)


# ---------------------------------------------------------------- collineations of order two of PG(d-1,q), q prime

def involutions(d, q):
    """{permutation of the points: permutation of the hyperplanes} for all collineations of order two"""
    points = [v for v in product(range(q), repeat=d) if any(v) and next(c for c in v if c) == 1]
    number = {v: i for i, v in enumerate(points)}

    def apply(rows):                # v -> (row_1.v, ..., row_d.v), as a permutation of the points
        image = []
        for v in points:
            w = [sum(a*b for a, b in zip(r, v)) % q for r in rows]
            c = next(x for x in w if x)
            image.append(number[tuple(x*pow(c, q-2, q) % q for x in w)])
        return tuple(image)

    vectors, out = list(product(range(q), repeat=d)), {}
    for rows in product(vectors, repeat=d):
        # is the square of the matrix a nonzero scalar matrix?  (then the matrix is its own inverse up to a factor)
        scalar = sum(rows[0][k]*rows[k][0] for k in range(d)) % q
        if scalar and all(sum(rows[i][k]*rows[k][j] for k in range(d)) % q == (scalar if i == j else 0)
                          for i in range(d) for j in range(d)):
            p = apply(rows)
            if any(p[i] != i for i in range(len(p))):
                out[p] = apply(list(zip(*rows)))      # hyperplane h.v = 0 -> hyperplane (h T).v = 0
    return out


def representatives(dual):
    """one collineation for each number of transposed pairs; it is checked that two collineations of order two with the
    same number are conjugate"""
    rep = {}
    for p in sorted(dual):
        rep.setdefault(pairs_of_tiles(p), p)
    for number, first in rep.items():
        seen, todo = {first}, [first]
        for p in todo:
            for g in dual:
                r = tuple(g[p[x]] for x in g)     # g p g
                if r not in seen:
                    seen.add(r)
                    todo.append(r)
        need(seen == {p for p in dual if pairs_of_tiles(p) == number}, 'conjugacy classes')
    return list(rep.values())


# ---------------------------------------------------------------- finite check 2: four glued sides

SQUARE = [tuple((k+i) % 4 for i in range(4)) for k in range(4)]+[tuple((k-i) % 4 for i in range(4)) for k in range(4)]


def by_matrices(four):
    """the lists of four elations x -> x+(f_i.x)e_i, for all 4096 matrices f with zero diagonal"""
    words = [w for w in product((0, 1), repeat=4) if any(w)]
    number = {w: i for i, w in enumerate(words)}

    def member(f):
        return [tuple(number[tuple((x[j]+(j == i and sum(a*b for a, b in zip(f[i], x)))) % 2 for j in range(4))]
                      for x in words) for i in range(4)]

    def other(f):
        return [tuple(number[tuple((h[j]+h[i]*f[i][j]) % 2 for j in range(4))] for h in words) for i in range(4)]

    def name(f):
        t = tuple(zip(*f))
        return min(tuple(tuple(m[s[i]][s[j]] for j in range(4)) for i in range(4)) for m in (f, t) for s in SQUARE)

    free = [(i, j) for i in range(4) for j in range(4) if i != j]
    total = good = 0
    size, matrix, seen = {}, {}, set()
    longest = {0: 2, 1: 4, 2: 3}         # number of ones among f_ij, f_ji -> largest open fan at the corner of i and j = i+1
    for bits in product((0, 1), repeat=12):
        f = [[0]*4 for _ in range(4)]
        for (i, j), b in zip(free, bits):
            f[i][j] = b
        A, B = member(f), other(f)
        if not transitive(A):
            continue
        total += 1
        need(transitive(B), 'points and planes differ')
        zero = [i for i in range(4) if f[i][(i+1) % 4] == 0 == f[(i+1) % 4][i]]
        for P in (A, B):
            c = [corner(P[i], P[(i+1) % 4]) for i in range(4)]
            need([len(x[0]) for x in c] == [int(i in zero) for i in range(4)] and all(x[0] in ([], [4]) for x in c),
                 'closed circuits')
            need(all(c[i][1] == longest[f[i][(i+1) % 4]+f[(i+1) % 4][i]] for i in range(4)), 'largest open fans')
        if len(zero) == 2:
            good += 1
            need(tuple(map(tuple, f)) != tuple(zip(*f)), 'symmetric matrix')
            size[name(f)] = size.get(name(f), 0)+1
            seen.add((canon(A), canon(B)))
    for k in four:
        matrix[k] = name(four[k])
        need(all(four[k][i][i] == 0 for i in range(4)) and matrix[k] in size, 'pattern %s is not in the list' % k)
    need(len(set(matrix.values())) == 6, 'two of the patterns I, ..., VI are equivalent')
    need(len(seen) == good, 'two matrices give the same pair of patterns')
    sizes = [size[matrix[k]] for k in four]
    print('four elations: %d of 4096 matrices are transitive, %d have exactly two closed corners; %d classes, sizes %s'
          % (total, good, len(size), sizes))
    need((total, good, len(size), sizes) == (866, 60, 6, [8, 16, 4, 8, 16, 8]), 'totals')
    return {k: (member(f), other(f)) for k, f in four.items()}


def four_sided(d, q):
    """all lists of four collineations of order two that satisfy (D1) and (D2)"""
    dual = involutions(d, q)
    n = len(next(iter(dual)))
    tau = {p: pairs_of_tiles(p) for p in dual}
    data = {}
    for p in dual:
        for r in dual:
            (c1, m1), (c2, m2) = corner(p, r), corner(dual[p], dual[r])
            need(len(c1) == len(c2), 'points and hyperplanes differ')
            if c1:
                L = set(c1+c2)
                if len(L) > 1 or min(L) < 4 or max(m1, m2) > min(L):
                    continue
            data[p, r] = len(c1)
    found = {}
    for g1 in representatives(dual):
        for g3 in dual:
            lists = {}
            for g in dual:
                if (g1, g) in data and (g, g3) in data:
                    lists.setdefault(data[g1, g]+data[g, g3]-tau[g], []).append(g)
            for w, some in lists.items():     # disc: number of closed circuits = number of glued pairs - (n-1)
                for g2 in some:
                    for g4 in lists.get(tau[g1]+tau[g3]-(n-1)-w, []):
                        A = (g1, g2, g3, g4)
                        if transitive(A):
                            B = tuple(dual[g] for g in A)
                            found.setdefault((canon(A), canon(B)), (A, B))
    return dual, found


# ---------------------------------------------------------------- finite check 3: trees

def trees(d, q):
    """all lists of three collineations of order two whose gluing graph is a tree"""
    dual = involutions(d, q)
    n = len(next(iter(dual)))
    tau = {p: pairs_of_tiles(p) for p in dual}
    found = {}
    for a in representatives(dual):
        for b in dual:
            for c in dual:
                if tau[a]+tau[b]+tau[c] == n-1 and transitive((a, b, c)):
                    A, B = (a, b, c), (dual[a], dual[b], dual[c])
                    need(transitive(B), 'points and hyperplanes differ')
                    found.setdefault((canon(A), canon(B)), (A, B))
    return dual, found


def doubly_transitive(P):
    n, seen, todo = len(P[0]), {(0, 1)}, [(0, 1)]
    for x, y in todo:
        for p in P:
            z = (p[x], p[y])
            if z not in seen:
                seen.add(z)
                todo.append(z)
    return len(seen) == n*(n-1)


def biplane():
    """the automorphisms of the symmetric design with 11 points, blocks of size 5, two blocks through any two points"""
    blocks = [frozenset((i+j) % 11 for j in (1, 3, 4, 5, 9)) for i in range(11)]
    need(all(sum({x, y} <= b for b in blocks) == 2 for x, y in combinations(range(11), 2)), 'not a biplane')
    triple = {frozenset(t): sum(set(t) <= b for b in blocks) for t in combinations(range(11), 3)}
    found = []

    def extend(image):
        k = len(image)
        if k == 11:
            if {frozenset(image[x] for x in b) for b in blocks} == set(blocks):
                found.append(tuple(image))
            return
        for z in range(11):
            if z not in image and all(triple[frozenset((image[x], image[y], z))] == triple[frozenset((x, y, k))]
                                      for x, y in combinations(range(k), 2)):
                extend(image+[z])
    extend([])
    two = [p for p in found if p != tuple(range(11)) and all(p[p[x]] == x for x in range(11))]
    fixed = {sum(p[x] == x for x in range(11)) for p in two}
    print('biplane with 11 points: %d automorphisms, %d of order two, numbers of fixed points: %s' % (len(found), len(two), fixed))
    need((len(found), len(two), fixed) == (660, 55, {3}), 'biplane')


def main(name):
    four, pairs = read(name)
    print('input: 245 rows, 6 four-sided pairs and 16 tree-like pairs')
    member = by_matrices(four)
    dual, found = four_sided(4, 2)
    cl = classes(found, SQUARE)
    same = {k for k, v in cl.items() if any(canon(A) == canon(B) for A, B in v)}
    names = {k: name_of_class(A, B, SQUARE) for k, (A, B) in member.items()}
    elations = sum(all(pairs_of_tiles(p) == 4 for p in A) for A, B in found.values())
    print('PG(3,2), %d collineations of order two, four sides: %d lists (%d of them with four elations) in %d classes; '
          'A = B in %d classes' % (len(dual), len(found), elations, len(cl), len(same)))
    need((len(dual), len(found), elations, len(cl), len(same)) == (315, 76, 60, 8, 2), 'totals')
    need(all(not closed or fan < min(closed) for pair in found.values() for P in pair for i in range(4)
             for closed, fan in [corner(P[i], P[(i+1) % 4])]), 'an open fan is as long as a closed circuit at the same corner')
    need(set(names.values()) == set(cl)-same, 'the other classes are not I, ..., VI')
    need(all(doubly_transitive(P) for AB in member.values() for P in AB), 'not doubly transitive')
    free = {k: name_of_class(A, B, list(permutations(range(4)))) for k, (A, B) in member.items()}     # any order of the sides
    need(free['I'] == free['IV'] and len(set(free.values())) == 5, 'renumbering the sides')
    print('the other six classes are those of I, II, III, IV, V, VI; all these groups are doubly transitive')
    for d, q, n in ((3, 2, 21), (3, 3, 117)):
        dual, found = four_sided(d, q)
        print('PG(%d,%d), %d collineations of order two, four sides: %d lists' % (d-1, q, len(dual), len(found)))
        need((len(dual), len(found)) == (n, 0), 'totals')
    order = list(permutations(range(3)))
    for d, q, n, lists, number in ((3, 2, 7, 14, 3), (3, 3, 13, 52, 9), (4, 2, 15, 30, 4)):
        dual, found = trees(d, q)
        cl = classes(found, order)
        need(all(canon(A) != canon(B) for A, B in found.values()), 'A = B')
        need(all(doubly_transitive(P) for AB in found.values() for P in AB), 'not doubly transitive')
        here = [k for k in pairs if k.startswith('%d_' % n)]
        names = {k: name_of_class(*pairs[k], order) for k in here}
        print('PG(%d,%d), trees with %d tiles and three sides: %d lists in %d classes: %s'
              % (d-1, q, n, len(found), len(cl), ' '.join(here)))
        need((len(found), len(cl), len(here)) == (lists, number, number), 'totals')
        need(set(names.values()) == set(cl) and len(set(names.values())) == number, 'these are not the pairs of the certificate')
    for k in ('7_1', '7_2', '7_3'):
        for P in pairs[k]:
            need(all(any(p[x] == x == r[x] for x in range(7)) for p, r in combinations(P, 2)), 'pair ' + k)
    print('7_1, 7_2, 7_3: for any two sides there is a tile on which both are unglued')
    biplane()


if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'certificate.txt')
    try:
        main(file)
    except (Failure, OSError, UnicodeError, ValueError) as e:
        print('error:', e)
        print('FAIL')
        sys.exit(1)
    print('PASS')
