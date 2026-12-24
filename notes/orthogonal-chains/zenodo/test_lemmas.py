#!/usr/bin/env python3
"""Three small tests for the note shearer_kleitman_large_n.pdf.  They are NOT a part of the proof.

Test 1 (Section 6, first part of the proof of Lemma 4: the reduction to the cuts), exhaustive.
    n = 4, k = 1.  The graph E^+ has the 4 lower vertices {a}, the 6 upper vertices {a,b}, 12 real edges and
    n-2k-1 = 1 dummy edge at every upper vertex, so every vertex is on exactly 3 edges.  H = E^+, D = M = 3 and
    s_1 = s_2 = s_3 = 1.  Every one of the 18 edges has the type free(1) or free(2) (the second index i of the
    types does not matter here).  For each of the 2^18 assignments of types the program compares
      (i)  the number of ways to give every edge of type free(tau) one of the indices tau, tau+1 such that every
           vertex is on exactly one edge of each index 1, 2, 3; these index functions are listed directly from this
           definition (a permutation of 1, 2, 3 at each lower vertex; the dummy edge gets the third index);
      (ii) the product of the numbers of solutions w of (6.5) for the cuts tau = 1 and tau = 2.
Test 2 (Section 6, formulas (6.1), (6.3), (6.4)), exact fractions.
    For several lists of sizes s_1,...,s_M, numbers r and probabilities psi: the probabilities of the types are not
    negative and add up to 1; (6.3) holds; the mean of X^A given that e is in none, or in a certain one, of the sets
    Gamma_{tau,r+1},...,Gamma_{tau,2r} is 0; the mean of X^B given the same information on Gamma_{tau,1},...,Gamma_{tau,r}
    is 0; for critical edges both means are 0.
Test 3 (Section 8, the construction in the proof of Lemma 6), 30 artificial stars (pseudo-random, always the same).
    There are 5 critical edges with groups of 12, 15, 16 or 20 colours, divided into children of at most 3 colours, and
    random touching pairs of colours, such that every edge is in at most two touching pairs.  Omega has 240 elements.
    So for every omega at most 2*3 <= |h|/2 colours, and for every colour at most 2*3*240/12 = 240/2 elements omega are
    forbidden, as in the proof.  The maps sigma_l are constructed one after the other by perfect matchings, and then
    the properties (a) and (b) of Lemma 6 are checked directly.

usage: python3 test_lemmas.py          (Python 3.8 or later, no packages, a few seconds)
The last line is PASS (exit status 0) or FAIL (exit status 1).
"""
import sys
from fractions import Fraction as F
from itertools import combinations, permutations, product


def fail(text):
    print(text)
    print('FAIL')
    sys.exit(1)


# ---------------------------------------------------------------------------------------------------------- Test 1
def test1():
    lower = [frozenset([a]) for a in range(4)]
    upper = [frozenset(p) for p in combinations(range(4), 2)]
    real = [(x, y) for x in lower for y in upper if x < y]
    edges = real + [(None, y) for y in upper]                           # (None, y) is the dummy edge at y
    number = {e: b for b, e in enumerate(edges)}
    at = [sum(1 << number[e] for e in edges if v in e) for v in lower + upper]     # the edges at v as a bit set
    if len(real) != 12 or len(edges) != 18 or any(bin(a).count('1') != 3 for a in at):
        fail('test 1: E^+ is not a graph with 18 edges and three edges at every vertex')
    size = 1 << 18
    # an assignment of types is the bit set F1 of the edges of type free(1); all other edges have the type free(2)

    # (i) all index functions with exactly one edge of each index at every vertex, listed from the definition
    direct = [0] * size
    functions = 0
    for choice in product(permutations((1, 2, 3)), repeat=4):
        index = {}
        for x, perm in zip(lower, choice):
            for e, g in zip([e for e in real if e[0] == x], perm):
                index[e] = g
        good = True
        for y in upper:
            two = [index[e] for e in real if e[1] == y]
            if two[0] == two[1]:
                good = False
                break
            index[(None, y)] = 6 - two[0] - two[1]
        if not good:
            continue
        functions += 1
        must = sum(1 << number[e] for e in edges if index[e] == 1)      # index 1 is only possible for free(1)
        may = [1 << number[e] for e in edges if index[e] == 2]          # index 2 is possible for both types
        for r in range(len(may) + 1):
            for c in combinations(may, r):
                direct[must + sum(c)] += 1

    # (ii) (6.5) for tau = 1: the edges with w = 1 form a set T in F1 with exactly S_1 = 1 edge at every vertex;
    #      (6.5) for tau = 2: P_2 = F1, so F1 and the edges with w = 1 form a set with exactly S_2 = 2 edges at every vertex
    regular = {1: [], 2: []}
    for s in range(size):
        d = bin(s & at[0]).count('1')
        if d in regular and all(bin(s & a).count('1') == d for a in at):
            regular[d].append(s)
    cut1, cut2 = [0] * size, [0] * size
    full = size - 1
    for t in regular[1]:
        rest = full ^ t
        s = rest
        while True:                                                     # all F1 that contain t
            cut1[t | s] += 1
            if s == 0:
                break
            s = (s - 1) & rest
    for t in regular[2]:
        s = t
        while True:                                                     # all F1 that are contained in t
            cut2[s] += 1
            if s == 0:
                break
            s = (s - 1) & t
    bad = sum(direct[s] != cut1[s] * cut2[s] for s in range(size))
    if bad:
        fail('test 1: the two numbers are different for %d assignments' % bad)
    solvable = sum(d > 0 for d in direct)
    both = sum(all(s & a and ~s & a for a in at) for s in range(size))  # every vertex is on edges of both types
    result = (size, functions, len(regular[1]), solvable, both)
    if result != (262144, 120, 30, 5436, 14850):
        fail('test 1: wrong totals %r' % (result,))
    print('test 1: %d assignments of types, %d index functions, %d sets with one edge at every vertex;\n'
          '        the numbers (i) and (ii) are equal for all assignments, and positive for %d of them;\n'
          '        %d assignments have edges of both types at every vertex' % result)


# ---------------------------------------------------------------------------------------------------------- Test 2
def test2():
    count = cases = unequal = 0
    for sizes in ((1, 1), (2, 3), (1, 1, 1), (3, 4, 4), (5, 6, 5, 6), (2, 2, 2, 2, 2)):
        D, M = sum(sizes), len(sizes)
        s = dict(enumerate(sizes, 1))
        for r in (1, 2, 4):
            for part in (F(1), F(1, 2), F(2, 7)):
                psi = part * min(sizes) / (2 * r * D)                   # 2 r psi <= s_g/D
                a = {g: len({g - 1, g} & set(range(1, M))) for g in s}
                law = {('fix', g): F(s[g], D) - r * psi * a[g] for g in s}
                law.update({('free', t, i): psi for t in range(1, M) for i in range(1, 2 * r + 1)})
                crit = {('fix', g): F(s[g], D) for g in s}
                if min(law.values()) < 0 or sum(law.values()) != 1 or sum(crit.values()) != 1:
                    fail('test 2: (6.1) is not a probability distribution')
                for tau in range(1, M):
                    Q = F(sum(s[g] for g in s if g <= tau), D)
                    eta = r * psi

                    def in_P(t): return (t[0] == 'fix' and t[1] <= tau) or (t[0] == 'free' and t[1] < tau)
                    def in_F(t): return t[0] == 'free' and t[1] == tau
                    def in_A(t): return in_F(t) and t[2] <= r
                    def in_B(t): return in_F(t) and t[2] > r
                    def X(t): return int(in_P(t)) + F(int(in_F(t)), 2) - Q
                    def XA(t): return X(t) if in_A(t) else F(0) if in_B(t) else X(t) / 2
                    def XB(t): return X(t) - XA(t)

                    if (sum(law[t] for t in law if in_A(t)), sum(law[t] for t in law if in_B(t)),
                            sum(law[t] for t in law if in_P(t)), sum(crit[t] for t in crit if in_P(t))) != (eta, eta, Q - eta, Q):
                        fail('test 2: (6.3) is false')
                    for Y, half in ((XA, range(r + 1, 2 * r + 1)), (XB, range(1, r + 1))):
                        for J in [0] + list(half):                      # J = 0: e is in none of the sets of the given half
                            cond = [t for t in law if (t[2] if in_F(t) and t[2] in half else 0) == J]
                            if sum(law[t] for t in cond) <= 0 or sum(law[t] * Y(t) for t in cond) != 0:
                                fail('test 2: a conditional mean in (6.4) is not 0')
                            count += 1
                        if sum(crit[t] * Y(t) for t in crit) != 0:
                            fail('test 2: a mean for critical edges is not 0')
                        count += 1
                    # but given that e is in one of the sets of the first half, the mean of X^A is 1/2 - Q, usually not 0
                    cases += 1
                    unequal += sum(law[t] * XA(t) for t in law if in_A(t)) != 0
    if (count, unequal, cases) != (1014, 99, 117):
        fail('test 2: wrong totals %d %d %d' % (count, unequal, cases))
    print('test 2: %d conditional means in (6.4) are exactly 0; in %d of %d cases the mean of X^A would\n'
          '        not be 0 if the sets of the first half were given' % (count, unequal, cases))


# ---------------------------------------------------------------------------------------------------------- Test 3
def matching(neighbours, q):
    """perfect matching of a bipartite graph with q vertices on each side, by augmenting paths; None if there is none"""
    left, right = [None] * q, [None] * q
    for root in range(q):
        parent, stack, end = {}, [root], None
        while stack and end is None:
            u = stack.pop()
            for v in neighbours[u]:
                if v not in parent:
                    parent[v] = u
                    if right[v] is None:
                        end = v
                        break
                    stack.append(right[v])
        if end is None:
            return None
        while end is not None:
            u = parent[end]
            left[u], right[end], end = end, u, left[u]
    return left


def test3():
    state = [1979]

    def rnd(k):                                                         # a simple generator, the same for all versions of Python
        state[0] = (state[0] * 1103515245 + 12345) % 2**31
        return (state[0] >> 12) % k

    q = 240
    stars, forbidden_pairs, touching = 0, 0, 0
    for star in range(30):
        groups = []
        for l in range(5):
            size = (12, 15, 16, 20)[rnd(4)]
            cuts = -(-size // 3)
            groups.append((size, [c * cuts // size for c in range(size)]))        # child[c] of the colour c
        if any(ch.count(c) > 3 for _, ch in groups for c in set(ch)):
            fail('test 3: a child is too large')
        degree = [0] * 5
        touch = []                                                      # (l, i, l', j): (y_l, i) touches (y_l', j)
        for _ in range(40):
            l, m = rnd(5), rnd(5)
            if l != m and degree[l] < 2 and degree[m] < 2:
                degree[l] += 1
                degree[m] += 1
                touch.append((l, rnd(groups[l][0]), m, rnd(groups[m][0])))
        touch += [(m, j, l, i) for l, i, m, j in touch]                 # the relation is symmetric
        sigma = []
        for l, (size, child) in enumerate(groups):
            copies = q // size
            neighbours = []
            for o in range(q):
                forbidden = {child[i] for a, i, m, j in touch if a == l and m < l and groups[m][1][j] == groups[m][1][sigma[m][o]]}
                forbidden_pairs += sum(child[c] in forbidden for c in range(size))
                neighbours.append([c * copies + z for c in range(size) if child[c] not in forbidden for z in range(copies)])
            match = matching(neighbours, q)
            if match is None:
                fail('test 3: there is no perfect matching')
            sigma.append([v // copies for v in match])
        # the properties (a) and (b) of Lemma 6, directly from the definitions
        for l, (size, child) in enumerate(groups):
            if len(sigma[l]) != q or any(sigma[l].count(c) * size != q for c in range(size)):
                fail('test 3: (a) is false')
        for o in range(q):
            for l, i, m, j in touch:
                if groups[l][1][sigma[l][o]] == groups[l][1][i] and groups[m][1][sigma[m][o]] == groups[m][1][j]:
                    fail('test 3: (b) is false')
        stars += 1
        touching += len(touch) // 2
    if (stars, touching, forbidden_pairs) != (30, 142, 18531):
        fail('test 3: wrong totals %d %d %d' % (stars, touching, forbidden_pairs))
    print('test 3: %d stars with %d touching pairs: the maps of Lemma 6 exist and satisfy (a) and (b);\n'
          '        %d pairs (omega,c) were forbidden' % (stars, touching, forbidden_pairs))


if __name__ == '__main__':
    test1()
    test2()
    test3()
    print('PASS')
