#!/usr/bin/env python3
"""The finite statement (F_W) in Section 10 of the note "The Matthews-Sumner conjecture for graphs of treewidth at most seven", for W = 4 and W = 5.

usage: python3 check_small.py [folder with pieces_w4.txt and pieces_w5.txt]          (default: the folder of this program)

The program follows the definitions of that section literally and needs only the standard library.  A word has one character per
port: two equal letters are the ends of a path, 1 is an unused port at a vertex on a path, 0 is an unused port for which nothing is promised.
A claim (A,c) is stored as a bit mask for the set A of ports and the number c; only the claims with 2 <= |A| <= k-2 are stored, and the two
trivial claims of every piece are added when claims are joined.  A set of words is stored as a bit mask too.
For W = 6 the check is too large for Python; see check_columns.cpp and check_groups.cpp.
The program ends with PASS (exit status 0) or FAIL (exit status 1)."""
import os
import re
import sys
from itertools import combinations, permutations, product

LABELS = ('pieces with 4 ports', 'pieces with 5 ports', 'words of all pieces', 'claims of all pieces', 'joins', '  excluded', 'closings with K2', '  excluded')
STATED = {4: (4, 0, 94, 8, 729, 112, 96, 32), 5: (4, 25, 2394, 90, 209277, 12180, 96, 32)}


def fail(message):
    print(message)
    print('FAIL')
    sys.exit(1)


def canonical(word):
    """Rename the letters in the order of their appearance."""
    names = {}
    for x in word:
        if x not in '01' and x not in names:
            names[x] = 'ab'[len(names)]
    return ''.join(names.get(x, x) for x in word)


def all_words(k):
    """All words for k ports, in canonical spelling.  The word without letters is possible only for a single vertex."""
    good = [w for w in map(''.join, product('01ab', repeat=k)) if canonical(w) == w and w.count('a') == 2 and w.count('b') in (0, 2)]
    return good+['000'] if k == 3 else good


WORDS = {k: all_words(k) for k in (3, 4, 5)}
NUMBER = {k: {w: i for i, w in enumerate(WORDS[k])} for k in WORDS}


# ------------------------------------------------------------------------------------------------ pieces and their behaviour
def path_systems(near, port):
    """Yield every path system as (list of pairs of ports, set of the vertices on the paths)."""
    k, n = len(port), len(near)

    def next_path(first, pairs, visited):
        """Paths are created in the order of their smaller port; the ports before first are finished."""
        if first == k:
            if all(v in visited or w in visited for v in range(n) for w in near[v]):
                yield pairs, visited
            return
        yield from next_path(first+1, pairs, visited)                      # port first is not the smaller port of a path
        if all(first not in p for p in pairs) and port[first] not in visited:
            yield from grow(first, port[first], pairs, visited | {port[first]})

    def grow(first, v, pairs, visited):
        """The path that starts at port first has reached the vertex v."""
        for i in range(first+1, k):
            if port[i] == v and all(i not in p for p in pairs):
                yield from next_path(first+1, pairs+[(first, i)], visited)
        for w in near[v]:
            if w not in visited:
                yield from grow(first, w, pairs, visited | {w})

    yield from next_path(0, [], frozenset())


def behaviour(near, port):
    """The words (as a bit mask) and the claims (as a dictionary A -> smallest c, for 2 <= |A| <= k-2 and c <= 2) of a piece."""
    k, n = len(port), len(near)
    words = 0
    for pairs, visited in path_systems(near, port):
        choices = [('0', '1') if port[i] in visited else ('0',) for i in range(k)]
        for letter, p in zip('ab', pairs):
            for i in p:
                choices[i] = (letter,)
        for w in product(*choices):
            words |= 1 << NUMBER[k][canonical(''.join(w))]
    neighbours = [sum(1 << w for w in near[v]) for v in range(n)]
    ports_at = [sum(1 << i for i in range(k) if port[i] == v) for v in range(n)]
    leaving, ports, claims = [0]*(1 << n), [0]*(1 << n), {}
    for X in range(1, 1 << n):                                             # all sets X of vertices
        v = X.bit_length()-1
        Y = X ^ 1 << v
        leaving[X] = leaving[Y]+len(near[v])-2*bin(neighbours[v] & Y).count('1')
        ports[X] = ports[Y] | ports_at[v]
        if leaving[X] <= 2 and 2 <= bin(ports[X]).count('1') <= k-2:
            claims[ports[X]] = min(leaving[X], claims.get(ports[X], 2))
    return words, claims


def read_piece(line, number, W):
    """Read a line "k n | u-v u-v ... | p1 ... pk" and check that it is a piece."""
    m = re.fullmatch(r'([45]) (\d+) \|((?: \d+-\d+)*) \|((?: \d+)+)', line)
    if not m or int(m.group(1)) > W:
        fail('line %d: wrong format' % number)
    k, n = int(m.group(1)), int(m.group(2))
    edges = [tuple(map(int, e.split('-'))) for e in m.group(3).split()]
    port = [int(p) for p in m.group(4).split()]
    if len(port) != k or n > 20 or any(v >= n for e in edges+[port] for v in e) or any(u == v for u, v in edges) or len({frozenset(e) for e in edges}) != len(edges):
        fail('line %d: wrong number' % number)
    near = [[u+v-x for u, v in edges if x in (u, v)] for x in range(n)]
    if any(len(near[v])+port.count(v) != 3 for v in range(n)):
        fail('line %d: a vertex does not have degree 3' % number)
    reached = {0}
    for _ in range(n):
        reached |= {w for v in reached for w in near[v]}
    if len(reached) != n:
        fail('line %d: the graph is not connected' % number)
    return near, port


# ------------------------------------------------------------------------------------------------ joins and closings
def renumber(piece, order):
    """The words and claims with the ports in a new order: port order[i] gets the number i."""
    k, words, claims = piece
    if order not in renumber.words:
        renumber.words[order] = [1 << NUMBER[k][canonical(''.join(w[i] for i in order))] for w in WORDS[k]]
    new = 0
    for i, bit in enumerate(renumber.words[order]):
        if words >> i & 1:
            new |= bit
    return new, tuple(sorted((sum(1 << i for i in range(k) if A >> order[i] & 1), c) for A, c in claims.items()))


renumber.words = {}


def compatible(x, y):
    """The characters of two joined ports: both letters, or both 0 or 1 but not both 0."""
    return (x in '01') == (y in '01') and not x == y == '0'


def join_words(s, t, j):
    """Join port i of s with port i of t for all i < j.  The result is a word for the other ports of s and then of t, or None."""
    if not all(compatible(x, y) for x, y in zip(s[:j], t[:j])):
        return None
    word = (s, t)
    result, passed = {}, set()
    for side in (0, 1):
        for i in range(j, len(word[side])):
            if word[side][i] in '01':
                result[side, i] = word[side][i]
            elif (side, i) not in result:                                  # follow the path that starts here
                letter = 'ab'[len(set(result.values()) & {'a', 'b'})]
                here, port = side, i
                while True:
                    w = word[here]
                    port = next(p for p in range(len(w)) if p != port and w[p] == w[port])
                    if port >= j:
                        break
                    passed.add(port)
                    here = 1-here
                result[side, i] = result[here, port] = letter
    if any(s[i] not in '01' and i not in passed for i in range(j)):        # a closed cycle
        return None
    if not {'a', 'b'} & set(result.values()):                              # no letters: this does not occur for the words of two pieces
        return None
    return ''.join(result[side, i] for side in (0, 1) for i in range(j, len(word[side])))


def fit(s, t):
    """Do the words s and t, with port i joined to port i for all i, give exactly one cycle?"""
    if not all(compatible(x, y) for x, y in zip(s, t)):
        return False
    start = port = s.index('a')
    passed = 0
    while True:
        for w in (s, t):
            port = next(p for p in range(len(w)) if p != port and w[p] == w[port])
        passed += 2
        if port == start:
            return passed == sum(x not in '01' for x in s)


def join_claims(claims1, claims2, a, b, j):
    """The claims of the join, as a dictionary D -> smallest c, or None if the join is excluded.  The trivial claims are added here."""
    best = {}
    for A, c1 in claims1+((0, 0), ((1 << a)-1, 0)):
        for B, c2 in claims2+((0, 0), ((1 << b)-1, 0)):
            t = c1+c2+bin((A ^ B) & ((1 << j)-1)).count('1')
            D = A >> j | B >> j << (a-j)
            if A and B and t+bin(D).count('1') <= 3:
                return None
            best[D] = min(t, best.get(D, t))
    return best


def check(W, name):
    count = dict.fromkeys(range(len(LABELS)), 0)
    try:
        with open(name, encoding='ascii', newline='') as f:
            lines = f.read().split('\n')
    except (OSError, UnicodeDecodeError) as problem:
        fail('the list cannot be read: %s' % problem)
    if lines.pop() != '':
        fail('the last line of the list is not complete')
    pieces = [(3,)+behaviour([[]], [0, 0, 0])]                              # number 0 is the single vertex V
    for number, line in enumerate(lines, 1):
        near, port = read_piece(line, number, W)
        words, claims = behaviour(near, port)
        pieces.append((len(port), words, claims))
        count[len(port)-4] += 1
        count[2] += bin(words).count('1')
        count[3] += len(claims)
    if bin(pieces[0][1]).count('1') != 7 or pieces[0][2]:
        fail('the single vertex has wrong words')
    images = {k: sorted({renumber(P, p) for P in pieces if P[0] == k for p in permutations(range(k))}) for k in range(4, W+1)}

    # (a) every join is excluded or contains a piece of the list
    result = {}                                  # result[a,b,j][s][t] = bit of the word obtained from the words s and t, or 0
    expected = 0
    known_claims, known_joins, second = {}, {}, {}
    for x, M in enumerate(pieces):
        for y, N in enumerate(pieces[:x+1]):
            a, b = M[0], N[0]
            for j in range(1, min(a, b)):
                k = a+b-2*j
                if not 4 <= k <= W or a+b+k > 2*W+4:
                    continue
                if (a, b, j) not in result:
                    result[a, b, j] = [[0 if r is None else 1 << NUMBER[k][r] for r in (join_words(s, t, j) for t in WORDS[b])] for s in WORDS[a]]
                # M: all ordered choices of the j joined ports; N: all sets of j ports, in increasing order
                first = [renumber(M, p+tuple(i for i in range(a) if i not in p)) for p in permutations(range(a), j)]
                if (y, a, j) not in second:      # for each word s of the other piece: the set of all results with words of N
                    second[y, a, j] = []
                    for p in combinations(range(b), j):
                        words, claims = renumber(N, p+tuple(i for i in range(b) if i not in p))
                        reach = []
                        for row in result[a, b, j]:
                            z = 0
                            for t, r in enumerate(row):
                                if words >> t & 1:
                                    z |= r
                            reach.append(z)
                        second[y, a, j].append((reach, claims))
                expected += len(first)*len(second[y, a, j])
                for words1, claims1 in first:
                    members = [s for s in range(len(WORDS[a])) if words1 >> s & 1]
                    for reach, claims2 in second[y, a, j]:
                        count[4] += 1
                        key = (claims1, claims2, a, b, j)
                        if key not in known_claims:
                            known_claims[key] = join_claims(*key)
                        best = known_claims[key]
                        if best is None:
                            count[5] += 1
                            continue
                        words = 0
                        for s in members:
                            words |= reach[s]
                        key = (k, words, tuple(sorted((D, c) for D, c in best.items() if c <= 2)))
                        if key not in known_joins:
                            known_joins[key] = any(U & ~words == 0 and all(best.get(D, 9) <= c for D, c in claims) for U, claims in images[k])
                        if not known_joins[key]:
                            fail('a join of the pieces %d and %d (0 = single vertex) with %d joined ports contains no piece of the list' % (x, y, j))
    if count[4] != expected:
        fail('wrong number of joins')

    # (b) closings with the piece K2
    words2, claims2 = behaviour([[1], [0]], [0, 0, 1, 1])
    wanted = sum(1 << t for t, w in enumerate(WORDS[4]) if any(words2 >> s & 1 and fit(v, w) for s, v in enumerate(WORDS[4])))
    for N in pieces:
        if N[0] == 4:
            for p in permutations(range(4)):
                words, claims = renumber(N, p)
                excluded = any(c1+c2+bin(A ^ B).count('1') <= 3 for A, c1 in claims2.items() for B, c2 in claims)
                if not words & wanted and not excluded:
                    fail('a closing with K2 has no words that fit and is not excluded')
                count[6] += 1
                count[7] += excluded

    print('W = %d' % W)
    for i, label in enumerate(LABELS):
        print('%-42s%14d' % (label, count[i]))
    if tuple(count[i] for i in range(len(LABELS))) != STATED[W]:
        fail('these numbers are not the ones stated in the note')


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for W in (4, 5):
        check(W, os.path.join(folder, 'pieces_w%d.txt' % W))
    print('PASS')


if __name__ == '__main__':
    main()
