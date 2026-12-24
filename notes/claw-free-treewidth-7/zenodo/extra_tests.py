#!/usr/bin/env python3
"""Tests for the note "The Matthews-Sumner conjecture for graphs of treewidth at most seven".  They are not needed for the proof.

1. Lemma 2 (expansions) and Lemma 11 (splitting off two edges) are tested by brute force on random small solid multigraphs, on the exceptional
   multigraph that occurs in the proof of Lemma 11, and on the wheel with five spokes.
2. Most of the statements of Section 12 about the graphs G_m are checked for m = 15 and m = 18.

usage: python3 extra_tests.py          (only the standard library; about 6 seconds)
The program ends with PASS (exit status 0) or FAIL (exit status 1)."""
import random
import sys
from itertools import combinations


def require(condition, message):
    if not condition:
        print('failed:', message)
        print('FAIL')
        sys.exit(1)


# ------------------------------------------------------------------------------------------------ 1. solid multigraphs
# A multigraph with the vertices 0..n-1 is a list of edges (u, v) with u != v; parallel edges occur several times.
def is_solid(n, edges):
    """At least two vertices, all degrees at least 3, and d(X) >= 4 if X and its complement have at least two vertices."""
    count = [[0]*n for _ in range(n)]
    for u, v in edges:
        count[u][v] += 1
        count[v][u] += 1
    degree = [sum(row) for row in count]
    if n < 2 or min(degree) < 3:
        return False
    d = [0]*(1 << n-1)                                            # the sets X without the vertex n-1
    for X in range(1, 1 << n-1):
        v = X.bit_length()-1
        rest = X ^ 1 << v
        d[X] = d[rest]+degree[v]-2*sum(count[v][w] for w in range(v) if rest >> w & 1)
        if d[X] < 4 and rest and X != (1 << n-1)-1:
            return False
    return True


def expand(n, edges, v, i, j):
    """A new vertex n is joined to v, and the edges number i and j end in n instead of v."""
    return n+1, [tuple(n if w == v else w for w in e) if k in (i, j) else e for k, e in enumerate(edges)]+[(v, n)]


def split_off(edges, z, i, j):
    x, y = (sum(edges[k])-z for k in (i, j))
    return [e for k, e in enumerate(edges) if k not in (i, j)]+([(x, y)] if x != y else [])


def has_good_trail(n, edges):
    """Is there a connected subgraph with even degrees, with all vertices of degree >= 4 and with an end of every edge?"""
    m = len(edges)
    degree = [sum(v in e for e in edges) for v in range(n)]
    tree, seen = [], {0}
    while len(seen) < n:                                          # spanning tree; every even set of edges is a sum of fundamental cycles
        k = next(k for k, (u, v) in enumerate(edges) if (u in seen) != (v in seen))
        tree.append(k)
        seen |= set(edges[k])
    cycles = []
    for k in range(m):
        if k not in tree:
            left = {k} | set(tree)
            while True:                                           # remove edges at vertices of degree 1
                leaf = next((v for v in range(n) if sum(v in edges[h] for h in left) == 1), None)
                if leaf is None:
                    break
                left -= {h for h in left if leaf in edges[h]}
            cycles.append(sum(1 << h for h in left))
    for choice in range(1, 1 << len(cycles)):
        F = 0
        for i, c in enumerate(cycles):
            if choice >> i & 1:
                F ^= c
        chosen = [edges[h] for h in range(m) if F >> h & 1]
        on = {v for e in chosen for v in e}
        if any(degree[v] >= 4 and v not in on for v in range(n)) or any(u not in on and v not in on for u, v in edges):
            continue
        reached = {chosen[0][0]}
        for _ in on:
            reached |= {w for e in chosen if e[0] in reached or e[1] in reached for w in e}
        if reached == on:
            return True
    return False


def random_solid(rng):
    """A random solid cubic graph with 8 to 14 vertices in which some connected sets of vertices have been contracted."""
    while True:
        n = rng.choice((8, 10, 12, 14))
        ends = [v for v in range(n) for _ in range(3)]
        rng.shuffle(ends)
        edges = [(ends[2*i], ends[2*i+1]) for i in range(3*n//2)]
        if any(u == v for u, v in edges):
            continue
        name = list(range(n))
        for _ in range(rng.randint(n-9 if n > 9 else 1, n-4)):
            u, v = rng.choice(edges)
            if rng.random() < .7:                                 # let one vertex become large
                big = max(range(n), key=name.count)
                near = [e for e in edges if (name[e[0]] == big) != (name[e[1]] == big)]
                u, v = rng.choice(near or edges)
            a, b = name[u], name[v]
            name = [a if x == b else x for x in name]
        number = {x: i for i, x in enumerate(sorted(set(name)))}
        new = [(number[name[u]], number[name[v]]) for u, v in edges if name[u] != name[v]]
        if 3 <= len(number) <= 9 and is_solid(len(number), new):
            return len(number), new


def check_lemmas(n, edges, count):
    for v in range(n):
        at = [k for k, e in enumerate(edges) if v in e]
        if len(at) >= 4:                                          # Lemma 2
            require(any(is_solid(*expand(n, edges, v, i, j)) for i, j in combinations(at, 2)), 'Lemma 2 for %s' % edges)
            count['expansions'] += 1
        if len(at) >= 6:                                          # Lemma 11
            count['vertices of degree at least 6'] += 1
            if not any(is_solid(n, split_off(edges, v, i, j)) for i, j in combinations(at, 2)):
                count['without a solid splitting off'] += 1
                require(has_good_trail(n, edges), 'Lemma 11 for %s' % edges)


def test_lemmas():
    rng, count = random.Random(1), {'expansions': 0, 'vertices of degree at least 6': 0, 'without a solid splitting off': 0}
    for _ in range(5000):
        check_lemmas(*random_solid(rng), count)
    exception = [(0, 1), (0, 1), (0, 2), (0, 2), (0, 3), (0, 3), (1, 4), (2, 4), (3, 4)]          # z = 0, p, q, y = 1, 2, 3, x_0 = 4
    require(is_solid(5, exception), 'the exceptional multigraph is solid')
    before = count['without a solid splitting off']
    check_lemmas(5, exception, count)
    require(count['without a solid splitting off'] == before+1, 'no two edges can be split off in the exceptional multigraph')
    wheel = [(0, i) for i in range(1, 6)]+[(i, i % 5+1) for i in range(1, 6)]
    require(is_solid(6, wheel) and has_good_trail(6, wheel), 'the wheel is solid and has a good trail')
    require(not any(is_solid(6, split_off(wheel, 0, i, j)) for i, j in combinations(range(5), 2)), 'no two spokes of the wheel can be split off')
    print('5001 solid multigraphs:', ', '.join('%s: %d' % x for x in count.items()))


# ------------------------------------------------------------------------------------------------ 2. the graphs G_m
MATCHING = (((1, 2), (3, 4)), ((1, 3), (2, 4)), ((1, 4), (2, 3)))


def components(vertices, near):
    left, r = set(vertices), []
    while left:
        part = {left.pop()}
        todo = list(part)
        while todo:
            new = near[todo.pop()] & left
            left -= new
            part |= new
            todo += new
        r.append(part)
    return r


def has_cut_vertex(vertices, near):
    """Connected graph: is there a vertex whose deletion disconnects it?  (depth-first search)"""
    root = next(iter(vertices))
    index, low = {root: 0}, {root: 0}
    stack, children = [(root, None, iter(near[root] & vertices))], 0
    while stack:
        v, parent, it = stack[-1]
        w = next(it, None)
        if w is None:
            stack.pop()
            if parent is not None:
                low[parent] = min(low[parent], low[v])
                if parent != root and low[v] >= index[parent]:
                    return True
        elif w not in index:
            index[w] = low[w] = len(index)
            children += v == root
            stack.append((w, v, iter(near[w] & vertices)))
        elif w != parent:
            low[v] = min(low[v], index[w])
    return children > 1


def line_graph(edges):
    """edges: dictionary name -> set of two ends"""
    return {x: {y for y in edges if y != x and edges[x] & edges[y]} for x in edges}


def test_family(m):
    # the cubic graph Q_m; its vertices are listed in the order of the path decomposition
    order = [(0, p) for p in MATCHING[0]]
    for level in range(1, m+1):
        order += [(level, (i,)) for pair in MATCHING[level % 3] for i in pair]
    order += [(m+1, p) for p in MATCHING[(m+1) % 3]]
    at = {(level, i): (level, p) for level, p in order for i in p}
    Q = {}
    for level in range(m+1):
        for i in range(1, 5):
            Q[level, i] = {at[level, i], at[level+1, i]}
    for level in range(1, m+1):
        for h, i in MATCHING[level % 3]:
            Q[level, h, i] = {at[level, h], at[level, i]}
    Q['first'], Q['last'] = set(order[:2]), set(order[-2:])
    require(len(order) == 4*m+4 and len(Q) == 6*m+6 and all(sum(v in e for e in Q.values()) == 3 for v in order), 'Q_m is cubic')
    near = line_graph(Q)
    position = {v: k for k, v in enumerate(order)}
    bags = [{x for x, e in Q.items() if min(position[v] for v in e) <= k <= max(position[v] for v in e)} for k in range(len(order))]
    require(max(map(len, bags)) == 6, 'the bags for L(Q_m) have at most six elements')

    # replace x_l by four vertices
    new_bags = [[bag] for bag in bags]
    for level in range(13, m):
        x, left, right = (level, 1), at[level, 1], at[level+1, 1]
        p = [(level, 1, 'p%d' % i) for i in range(4)]
        C = {y for y in near[x] if left in ends_of(y, Q, at)}
        D = near[x]-C
        require(all(right in ends_of(y, Q, at) for y in D) and min(len(C), len(D)) >= 2, 'the neighbours of x_l')
        for y in near.pop(x):
            near[y].discard(x)
        for q in p:
            near[q] = set()
        for a, b in [(p[0], p[1]), (p[0], p[2]), (p[1], p[2]), (p[1], p[3]), (p[2], p[3])]+[(q, c) for q in p[:2] for c in C]+[(q, c) for q in p[2:] for c in D]:
            near[a].add(b)
            near[b].add(a)
        k, h = position[left], position[right]
        common = (bags[k] & bags[k+1])-{x}
        require(len(common) <= 4, 'the new bags')
        for i in range(k, h+1):
            for bag in new_bags[i]:
                bag.discard(x)
        new_bags[k][0] |= set(p[:2])
        new_bags[k] += [common | set(p[:3]), common | set(p[1:])]
        for i in range(k+1, h+1):
            new_bags[i][0] |= set(p[2:])
    path = [bag for group in new_bags for bag in group]
    n = len(near)
    require(n == 6*m+6+3*(m-13), 'number of vertices')
    require(max(map(len, path)) == 8, 'G_m has a path decomposition with at most eight vertices in a bag')
    for x in near:
        where = [k for k, bag in enumerate(path) if x in bag]
        require(where and where == list(range(where[0], where[-1]+1)), 'every vertex belongs to consecutive bags')
        require(all(any(x in bag and y in bag for bag in path) for y in near[x]), 'adjacent vertices have a common bag')

    require(not any(b not in near[a] and c not in near[a] and c not in near[b] for x in near for a, b, c in combinations(near[x], 3)), 'G_m is claw-free')
    everything = set(near)
    for S in combinations(near, 2):
        rest = everything-set(S)
        require(len(components(rest, near)) == 1 and not has_cut_vertex(rest, near), 'G_m is 4-connected')
    require(len(components(everything-{(5, i) for i in range(1, 5)}, near)) == 2, 'four vertices separate G_m')
    q = [next(iter(near[13, 1, 'p0']-{(13, 1, 'p1'), (13, 1, 'p2')}))]+[(13, 1, 'p%d' % i) for i in range(4)]
    q.append(next(iter(near[13, 1, 'p3']-set(q))))
    require(all((q[j] in near[q[i]]) == (j-i <= 2) for i, j in combinations(range(6), 2)), 'an induced square of a path with six vertices')
    for h, i in MATCHING[5 % 3]:                                  # the hourglasses with the centres (5,h)(5,i)
        x = (5, h, i)
        require(sorted(len(near[y] & near[x]) for y in near[x]) == [1]*4, 'an induced hourglass')
        require(all(b in near[a] or near[a] & near[b] == {x} for a, b in combinations(near[x], 2)), 'no common neighbours outside the hourglass')

    # the closure
    closed, steps, changed = {x: set(y) for x, y in near.items()}, 0, True
    while changed:
        changed = False
        for x in closed:
            N = closed[x]
            if any(len(N-closed[y]) > 1 for y in N) and len(components(N, {y: closed[y] & N for y in N})) == 1:
                for y in N:
                    closed[y] |= N-{y}
                changed = True
                steps += 1
    contracted = {at[level, 1] for level in range(13, m+1)}
    H = {x: {'v' if v in contracted else v for v in Q[x]} if x in Q else {'v', x} for x in near}
    require(closed == line_graph(H), 'the closure is L(H_m)')
    links = {}
    for e in H.values():
        for v in e:
            links.setdefault(v, set()).update(e-{v})
    require(not any(links[u] & links[v] for u, v in map(tuple, H.values())), 'H_m has no triangle')
    require(len(links['v']) == 5*m-62 and sum(len(links[u]) >= 3 for u in links['v']) == m-10, 'the degree of v')
    print('G_%d: %d vertices, width of the path decomposition 7, claw-free, 4-connected, closure after %d steps, v has %d neighbours' % (m, n, steps, 5*m-62))


def ends_of(x, Q, at):
    """The ends of an element; for one of the new vertices p0, ..., p3 of G_m only the end at which it is attached."""
    if x in Q:
        return Q[x]
    return {at[x[0]+(x[2] in ('p2', 'p3')), 1]}


if __name__ == '__main__':
    test_lemmas()
    test_family(15)
    test_family(18)
    print('PASS')
