#!/usr/bin/env python3
"""Checks the finite facts (F1) to (F5) of the note "The 4-move conjecture for 3-bridge knots" with the coset graphs in graphs.txt.

usage:  python3 check_graphs.py [graphs.txt]        (standard library only; less than a second)
The last line is PASS (exit status 0) or FAIL (exit status 1).

The method is explained in Section 8 of the note.  Words are lists of non-zero integers: i stands for the generator s_i and -i for
its inverse; they are read from left to right.  A vertex x of a graph stands for the coset C*w(x), where w(x) is the word that leads
from the vertex 0 to x along the spanning tree.  An edge with label i from x to y claims that C*w(x)*s_i = C*w(y).  These claims are
proved by the marking rule: the edges of the tree are true by definition, and if a closed path that spells a relator (or that starts
at 0 and spells a generator of C) has only one edge that is not yet marked, and passes it only once, then this edge can be marked.
"""
import re, sys


def fail(text):
    print(text)
    print("FAIL")
    sys.exit(1)


def need(condition, text):
    if not condition:
        fail("problem: " + text)


# ------------------------------------------------------------------------------------------------------------- the data of the note
def inverse(w):
    return [-a for a in reversed(w)]


def relators(n):
    """R for the group Q (n = 5), and the same for four ends (n = 3)."""
    r = [[i]*4 for i in range(1, n+1)]                                                    # 4-moves
    for i in range(1, n+1):
        for j in range(i+1, n+1):                                                         # the braid relations
            r.append([i, j, i, -j, -i, -j] if j == i+1 else [i, j, -i, -j])
    up = list(range(1, n+1))
    r.append(up + up[::-1])                                                               # one end runs around all the others
    r.append(up*(n+1))                                                                    # a full rotation of the ball
    return r


R = relators(5)
R_PLUS = R + [[1, 2, 3]*4 + [-5, -5], [1, 2, 3]*8, [1, 2, 3, 4]*5, [2, 3, 4, 5]*5]        # consequences of R, by graphs 1 and 2
H = [[1], [3], [5], [2, 1, 3, 2], [4, 3, 5, 4], [2, 1, -3, -2], [4, 3, -5, -4], [2, 1, 1, 2], [4, 3, 3, 4]]
H4 = [[1], [3], [2, 1, 3, 2], [2, 1, -3, -2], [2, 1, 1, 2]]                               # the same for four ends
A13, A24 = [2, 1, 1, -2], [3, 2, 2, -3]
C = A13 + A24 + inverse(A13) + inverse(A24)
Z1, Z2, Z3, Z4 = [5], [2, 2, 3, -1], [3, -2, 1], [2, 4, 5, -3, -4, -2]
J1 = [2, -1, 3, -2, 3, -2, 1, 3, -2]
J2 = [2, -3, 2, -1, 2, 3, 3, -2, 1, -2, 3, -2]
J3 = [2, -1, 3, -2, 3, -2, 1, 1, -2, 3, -2, 1, 1, -2, 3, -2, 1, 3, -2]
#          generators, vertices, relators, generators of the subgroup C
GRAPHS = {1: (5, 170, R, []), 2: (5, 83, R, []), 3: (5, 229, R_PLUS, []), 4: (5, 57, R_PLUS, []), 5: (5, 1088, R_PLUS, []),
          6: (5, 240, R, [Z1, Z2, Z3, Z4]), 7: (5, 1297, R, H), 8: (5, 240, R + [C], H), 9: (3, 6, relators(3), H4)}


# ------------------------------------------------------------------------------------------------------------- graphs
class Graph:
    def __init__(self, n, rows):
        self.n, self.N = n, len(rows)
        self.out = [[None]*(n+1) for _ in rows]                                           # out[x][i]: end of the edge i that starts at x
        self.into = [[None]*(n+1) for _ in rows]                                          # into[y][i]: start of the edge i that ends at y
        self.word = [[]]                                                                  # w(x)
        for x, (p, a, ends) in enumerate(rows):
            for i, y in enumerate(ends, 1):
                if y is None:
                    continue
                need(0 <= y < self.N, "an edge ends outside the graph")
                need(self.into[y][i] is None, "two edges with the same label end at the same vertex")
                self.out[x][i], self.into[y][i] = y, x
        self.marked = set()
        for x, (p, a, ends) in enumerate(rows):
            if x == 0:
                need(p == 0 and a == 0, "the vertex 0 must be the root of the tree")
                continue
            need(0 <= p < x and 1 <= abs(a) <= n, "bad parent in the tree")
            s = self.step(p, a)
            need(s is not None and s[1] == x, "an edge of the tree is not in the graph")
            self.marked.add(s[0])
            self.word.append(self.word[p] + [a])

    def step(self, x, a):
        """The edge passed by the letter a at the vertex x, and the next vertex; None if there is no such edge."""
        if a > 0:
            y = self.out[x][a]
            return None if y is None else ((x, a), y)
        y = self.into[x][-a]
        return None if y is None else ((y, -a), y)

    def path(self, x, w):
        """The edges passed by the word w from x, and the end vertex; None if the path leaves the graph."""
        edges = []
        for a in w:
            s = self.step(x, a)
            if s is None:
                return None
            edges.append(s[0])
            x = s[1]
        return edges, x

    def end(self, w, x=0):
        p = self.path(x, w)
        need(p is not None, "a word leaves the graph")
        return p[1]

    def edges(self):
        return sum(y is not None for row in self.out for y in row)

    def mark(self, rel, subgroup):
        """Applies the marking rule until nothing changes; every edge of the graph must get marked.  Returns the number of rounds."""
        loops = []
        for x in range(self.N):
            for w in (rel + subgroup if x == 0 else rel):
                p = self.path(x, w)
                if p is not None:
                    need(p[1] == x, "a path that spells a relator is not closed")
                    loops.append(p[0])
        rounds = 0
        while True:
            rest, change = [], False
            for loop in loops:
                open_edges = [e for e in loop if e not in self.marked]                    # with repetitions
                if len(open_edges) == 1:
                    self.marked.add(open_edges[0])
                    change = True
                elif open_edges:
                    rest.append(loop)
            loops = rest
            if not change:
                break
            rounds += 1
        need(len(self.marked) == self.edges(), "%d edges cannot be marked" % (self.edges() - len(self.marked)))
        return rounds

    def complete(self):
        return all(y is not None for row in self.out for y in row[1:])

    def orbit(self, x, letters):
        """All vertices that can be reached from x with the given generators and their inverses."""
        seen, todo = {x}, [x]
        while todo:
            x = todo.pop()
            for i in letters:
                for y in (self.out[x][i], self.into[x][i]):
                    if y is not None and y not in seen:
                        seen.add(y)
                        todo.append(y)
        return seen

    def pairings(self):
        """pairing[x][e]: the end that is joined with the end e by an arc of the tangle t0*w(x); must be the same along every edge."""
        ends = self.n + 1
        pairing = []
        for x in range(self.N):
            p = [0] + [e+1 if e % 2 else e-1 for e in range(1, ends+1)]
            for a in self.word[x]:
                p = exchange(p, abs(a))
            pairing.append(p)
        for x in range(self.N):
            for i in range(1, self.n+1):
                need(pairing[self.out[x][i]] == exchange(pairing[x], i), "the pairing of the ends is not well defined")
        return pairing


def exchange(p, i):
    """The pairing after a half twist of the ends i and i+1."""
    t = lambda e: i+1 if e == i else i if e == i+1 else e
    return [0] + [t(p[t(e)]) for e in range(1, len(p))]


def read(name):
    try:
        lines = [z.split() for z in open(name, encoding="ascii") if z.strip() and not z.startswith("#")]
    except (OSError, UnicodeDecodeError) as problem:
        fail("cannot read %s: %s" % (name, problem))
    graphs, pos = {}, 0
    for k, (n, N, rel, sub) in GRAPHS.items():
        need(pos < len(lines) and lines[pos] == ["graph", str(k), str(n), str(N)], "the line 'graph %d %d %d' is missing" % (k, n, N))
        rows = []
        for z in lines[pos+1:pos+1+N]:
            need(len(z) == n+2 and all(re.fullmatch(r"-|-?\d+", t) for t in z) and "-" not in z[:2], "bad line in graph %d" % k)
            rows.append((int(z[0]), int(z[1]), [None if t == "-" else int(t) for t in z[2:]]))
        need(len(rows) == N, "graph %d is too short" % k)
        graphs[k] = Graph(n, rows)
        pos += N+1
    total = [str(len(graphs)), str(sum(g.N for g in graphs.values())), str(sum(g.edges() for g in graphs.values()))]
    need(lines[pos:] == [["end"] + total], "the last line must be 'end %s'" % " ".join(total))
    return graphs, total


# ------------------------------------------------------------------------------------------------------------- the free group test for H
def fixes_cups(w, ends):
    """Artin action of the braid w on the free group of the loops x_1, x_2, ... around the ends.  In the complement of the cups of t0
    we have x_{2k} = x_{2k-1}^{-1}.  The test: the images of x_1 x_2, x_3 x_4, ... become trivial there."""
    def reduce(v):
        r = []
        for a in v:
            if r and r[-1] == -a:
                r.pop()
            else:
                r.append(a)
        return r
    image = [[]] + [[e] for e in range(1, ends+1)]
    for a in w:
        i = abs(a)
        new = {e: [e] for e in range(1, ends+1)}
        new[i], new[i+1] = ([i, i+1, -i], [i]) if a > 0 else ([i+1], [-(i+1), i, i+1])
        image = [reduce([c for b in v for c in (new[b] if b > 0 else inverse(new[-b]))]) for v in image]
    cups = lambda v: reduce([(1 if b > 0 else -1)*(abs(b) if abs(b) % 2 else 1-abs(b)) for b in v])
    return all(cups(image[e] + image[e+1]) == [] for e in range(1, ends, 2))


# ------------------------------------------------------------------------------------------------------------- the check
def main():
    need(len(sys.argv) <= 2, "usage: python3 check_graphs.py [graphs.txt]")
    need(all(fixes_cups(h, 6) and fixes_cups(inverse(h), 6) for h in H) and all(fixes_cups(h, 4) and fixes_cups(inverse(h), 4) for h in H4)
         and not fixes_cups([2], 6) and not fixes_cups([2, 2], 6) and not fixes_cups([4, 3], 6), "free group test")
    print("generators of H and H': free group test ok")
    g, total = read(sys.argv[1] if len(sys.argv) > 1 else "graphs.txt")
    for k, (n, N, rel, sub) in GRAPHS.items():
        rounds = g[k].mark(rel, sub)
        print("graph %d: %4d vertices, %4d edges, all marked (%4d by the tree, %4d by the rule, %2d rounds)"
              % (k, N, g[k].edges(), N-1, g[k].edges()-N+1, rounds))

    need(g[1].end([1, 2, 3]*4) == g[1].end([5, 5]), "graph 1: (s1 s2 s3)^4 = s5^2")
    need(g[2].end([1, 2, 3, 4]*5) == 0, "graph 2: (s1 s2 s3 s4)^5 = 1")
    need(all(abs(a) <= 3 for a in C), "z1 = s5 commutes with every letter of c")
    for k, z in ((3, Z2), (4, Z3), (5, Z4)):
        need(g[k].end(z + C) == g[k].end(C + z), "graph %d: z%d commutes with c" % (k, k-1))
    print("(F1) z1, z2, z3, z4 commute with c in Q")

    need(g[6].complete(), "graph 6 is not complete")
    print("(F2) the %d cosets Z*u cover Q; the longest word u has %d letters" % (g[6].N, max(map(len, g[6].word))))

    four = g[7].end([4])
    target = [four] + [g[7].end(j + [1]*k, four) for j in (J1, J2, J3) for k in range(4)]
    need(len(set(target)) == 13, "graph 7: the 13 cosets have 13 different vertices")
    count = dict.fromkeys(target, 0)
    for u in g[6].word:
        for c in (C, inverse(C)):
            x = g[7].end(inverse(u) + c + u, four)
            need(x in count, "graph 7: a coset H*s4*u^-1*c*u is not in the list")
            count[x] += 1
    count = [count[x] for x in target]
    need(count == [120] + [64]*4 + [24]*4 + [2]*4, "graph 7: number of words for each of the 13 cosets")
    print("(F3) %d cosets H*s4*u^-1*c^(+-1)*u: %d are H*s4, and each H*s4*j1*s1^k, H*s4*j2*s1^k, H*s4*j3*s1^k (k = 0,1,2,3) occurs %d, %d, %d times"
          % (sum(count), count[0], count[1], count[5], count[9]))

    need(g[8].complete(), "graph 8 is not complete")
    pairing = g[8].pairings()
    apart = {x for x in range(g[8].N) if pairing[x][5] != 6}
    need(len(apart) == 192 and apart == g[8].orbit(g[8].end([4]), (1, 2, 3)), "graph 8: classes with ends 5 and 6 on different arcs")
    print("(F4) %d cosets of HK, %d of them with ends 5 and 6 on different arcs, all of the form HK*s4*j" % (g[8].N, len(apart)))

    need(g[9].complete(), "graph 9 is not complete")
    pairing = g[9].pairings()
    apart = {x for x in range(6) if pairing[x][3] != 4}
    need(apart == {g[9].end([2] + [1]*k) for k in range(4)} and len(apart) == 4, "graph 9: ends 3 and 4 on different arcs")
    need(set(range(6)) - apart == {0, g[9].end([2, 2])} and len({0, g[9].end([2, 2])}) == 2, "graph 9: ends 3 and 4 on the same arc")
    print("(F5) 6 classes of trivial 2-tangles: t0', t0'*s2^2 and t0'*s2*s1^k (k = 0,1,2,3)")
    print("total: %s graphs, %s vertices, %s edges" % tuple(total))
    print("PASS")


if __name__ == "__main__":
    try:
        main()
    except Exception as problem:                             # damaged input that no other test has found
        fail("problem: %s" % (problem or type(problem).__name__))
