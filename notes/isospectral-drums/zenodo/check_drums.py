#!/usr/bin/env python3
"""Finite check 1 of the note "Isospectral drums with four-sided tiles" (Theorem 1).

usage: python3 check_drums.py [certificate.txt]        Python 3.6 or later, no packages, less than a second

All arithmetic is done with integers.  The coordinates in the certificate are 169 times the true ones.
The last line is PASS (exit status 0) or FAIL (exit status 1).
"""
import os
import re
import sys

SCALE = 169
BASE = {'A': 14, 'B': 15}          # the label of the tile that is Q itself
R = range(1, 16)                   # tile labels: the number 8*x1+4*x2+2*x3+x4 stands for the word x1x2x3x4


class Failure(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Failure(message)


def read(name):
    """the data rows; their number, order and format are checked"""
    rows = {k: [] for k in ('QUAD', 'PAIR', 'TILE', 'CORNER', 'FOURSIDED', 'TREE')}
    with open(name, encoding='ascii') as f:
        for line in f:
            t = line.split()
            if not t or t[0].startswith('#'):
                continue
            need(t[0] in rows, 'unknown row: ' + line.strip()[:60])
            rows[t[0]].append(t[1:])
    for key, n in (('QUAD', 1), ('PAIR', 2), ('TILE', 60), ('CORNER', 80), ('FOURSIDED', 6), ('TREE', 96)):
        need(len(rows[key]) == n, '%d rows %s instead of %d' % (len(rows[key]), key, n))

    def numbers(t, n):
        need(len(t) == n and all(re.fullmatch(r'0|-?[1-9][0-9]*', x) for x in t), 'bad numbers: ' + ' '.join(t))
        t = [int(x) for x in t]
        return [(t[i], t[i+1]) for i in range(0, n, 2)]

    quad = numbers(rows['QUAD'][0], 8)
    pairs, tiles, corners = {}, {}, {}
    for t, name in zip(rows['PAIR'], ('I', 'II')):
        need(t[0] == name and len(t) == 5 and all(re.fullmatch('[01]{4}', x) for x in t[1:]), 'bad row PAIR ' + ' '.join(t))
        pairs[name] = [int(x, 2) for x in t[1:]]
    where = [(p, m) for p in ('I', 'II') for m in 'AB']
    for t, (p, m, k) in zip(rows['TILE'], [w+(k,) for w in where for k in R]):
        need(t[:3] == [p, m, str(k)], 'row TILE %s %s %d expected' % (p, m, k))
        tiles[p, m, k] = numbers(t[3:], 8)
    for t, (p, m, k) in zip(rows['CORNER'], [w+(k,) for w in where for k in range(1, 21)]):
        need(t[:3] == [p, m, str(k)], 'row CORNER %s %s %d expected' % (p, m, k))
        corners[p, m, k] = numbers(t[3:], 2)[0]
    return quad, pairs, tiles, corners


def dot(x, y):                      # x.y = x1*y1+x2*y2+x3*y3+x4*y4 modulo 2
    return bin(x & y).count('1') % 2


def sub(p, q):
    return (p[0]-q[0], p[1]-q[1])


def inner(u, v):
    return u[0]*v[0]+u[1]*v[1]


def cross(u, v):
    return u[0]*v[1]-u[1]*v[0]


def area2(p):                       # twice the oriented area
    return sum(cross(p[i-1], p[i]) for i in range(len(p)))


def mirror(p, q, u, v):             # is q the mirror image of p in the line uv?
    d = sub(v, u)
    return d != (0, 0) and inner(sub(q, p), d) == 0 and cross((p[0]+q[0]-2*u[0], p[1]+q[1]-2*u[1]), d) == 0


def meet(a, b, c, d):               # do the closed segments ab and cd have a common point?
    def on(p, q, r):
        return cross(sub(q, p), sub(r, p)) == 0 and min(p[0], q[0]) <= r[0] <= max(p[0], q[0]) \
               and min(p[1], q[1]) <= r[1] <= max(p[1], q[1])
    s1, s2 = cross(sub(b, a), sub(c, a)), cross(sub(b, a), sub(d, a))
    s3, s4 = cross(sub(d, c), sub(a, c)), cross(sub(d, c), sub(b, c))
    return s1*s2 < 0 and s3*s4 < 0 or on(a, b, c) or on(a, b, d) or on(c, d, a) or on(c, d, b)


def shape(p):
    """a list that determines the polygon p up to isometry: smallest of all cyclic shifts, for both directions"""
    n = len(p)
    v = [sub(p[(i+1) % n], p[i]) for i in range(n)]
    one = [(inner(v[i], v[i]), inner(v[i], v[(i+1) % n]), cross(v[i], v[(i+1) % n])) for i in range(n)]
    two = [(inner(v[(i+1) % n], v[(i+1) % n]),)+one[i][1:] for i in range(n)][::-1]
    return min(s[k:]+s[:k] for s in (one, two) for k in range(n))


def main(name):
    quad, pairs, tiles, corners = read(name)
    need(all(quad[k] != quad[k-1] for k in range(4)) and area2(quad) != 0, 'the tile is degenerate')
    for k in (1, 3):                # right angles at V2 and V4
        need(inner(sub(quad[k-1], quad[k]), sub(quad[(k+1) % 4], quad[k])) == 0, 'no right angle at V%d' % (k+1))
    print('input: 245 rows, tile', quad)
    M = {(h, x): 1-dot(h, x) for h in R for x in R}      # plane h contains point x
    for h in R:
        for g in R:
            need(sum(M[h, x]*M[g, x] for x in R) == (7 if g == h else 3), 'M M^T is not 4I+3J')
    glued_total = unglued_total = 0
    for pair, f in pairs.items():
        need(all(f[i] and not f[i] & (8 >> i) for i in range(4)), 'digit i of f_i must be 0, and f_i must not be 0000')
        act = {'A': [{x: x ^ (8 >> i) if dot(f[i], x) else x for x in R} for i in range(4)],
               'B': [{h: h ^ f[i] if h & (8 >> i) else h for h in R} for i in range(4)]}
        colour = {}
        outline = {}
        for m in 'AB':
            g = act[m]
            need(all(g[i][x] in R and g[i][g[i][x]] == x for i in range(4) for x in R), 'not an involution')
            need(all(sum(g[i][x] != x for x in R) == 8 for i in range(4)), 'not four transposed pairs')
            T = {x: tiles[pair, m, x] for x in R}
            # (a) the base tile is Q
            need(T[BASE[m]] == [(SCALE*x, SCALE*y) for x, y in quad], 'the base tile is not Q')
            # (b) glued tiles are mirror images; every tile is reached from the base tile
            seen, todo = {BASE[m]}, [BASE[m]]
            for x in todo:
                for i in range(4):
                    y = g[i][x]
                    if y != x:
                        glued_total += 1
                        need(all(mirror(p, q, T[x][i-1], T[x][i]) for p, q in zip(T[x], T[y])),
                             'P(%s,%s): tiles %d and %d are not mirror images' % (pair, m, x, y))
                        if y not in seen:
                            seen.add(y)
                            todo.append(y)
            need(len(seen) == 15, 'the tiles are not connected')
            colour[m] = {x: 1 if area2(T[x]) > 0 else -1 for x in R}
            need(all(abs(area2(T[x])) == SCALE**2*abs(area2(quad)) for x in R), 'area of a tile')
            # (c) the unglued sides form one closed simple polygon with the 20 given corners
            follow = {}
            for x in R:
                for i in range(4):
                    if g[i][x] == x:
                        p, q = T[x][i-1], T[x][i]
                        if colour[m][x] < 0:
                            p, q = q, p
                        need(p not in follow, 'P(%s,%s): the boundary passes twice through a point' % (pair, m))
                        follow[p] = q
                        unglued_total += 1
            P = [corners[pair, m, k] for k in range(1, 21)]
            need(P[0] in follow, 'the first corner is not a boundary point')
            walk, p = [P[0]], follow[P[0]]
            while p != P[0]:
                need(p in follow and len(walk) < 28, 'the boundary is not closed')
                walk.append(p)
                p = follow[p]
            need(len(walk) == 28, 'the boundary has more than one component')
            bends = [walk[i] for i in range(28) if cross(sub(walk[i], walk[i-1]), sub(walk[(i+1) % 28], walk[i])) != 0]
            need(bends == P, 'P(%s,%s): the corners are not those of the certificate' % (pair, m))
            straight = [walk[i] for i in range(28) if walk[i] not in bends]
            need(all(inner(sub(walk[i], walk[i-1]), sub(walk[(i+1) % 28], walk[i])) > 0 for i in range(28)
                     if walk[i] in straight), 'the boundary turns back')
            for i in range(20):
                for j in range(i+2, 20):
                    if (i, j) != (0, 19):
                        need(not meet(P[i], P[i+1], P[j], P[(j+1) % 20]), 'P(%s,%s) is not simple' % (pair, m))
            need(area2(P) == 15*SCALE**2*abs(area2(quad)), 'area of the polygon')
            outline[m] = P
        # transplantation, for the Neumann condition (sign +1 at unglued sides) and the Dirichlet condition (sign -1)
        A, B = act['A'], act['B']
        for i in range(4):
            for h in R:
                for x in R:
                    need(M[h, A[i][x]] == M[B[i][h], x], 'pair %s: M A_%d is not B_%d M' % (pair, i+1, i+1))
                    s = -1 if A[i][x] == x else 1
                    t = -1 if B[i][h] == h else 1
                    need(colour['B'][h]*M[h, A[i][x]]*colour['A'][A[i][x]]*s
                         == t*colour['B'][B[i][h]]*M[B[i][h], x]*colour['A'][x], 'pair %s: Dirichlet signs' % pair)
        # (d) not congruent
        need(shape(outline['A']) != shape(outline['B']), 'pair %s: the two polygons are congruent' % pair)
        print('pair %-2s: transplantation, two unfoldings into simple 20-gons of area 15 x 25, not congruent: ok' % pair)
    need(glued_total == 2*64 and unglued_total == 4*28, 'totals')
    print('totals: 4 polygons, 60 tiles, 64 glued pairs of sides, 112 unglued sides, 80 corners')


if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'certificate.txt')
    try:
        main(file)
    except (Failure, OSError, UnicodeError) as e:
        print('error:', e)
        print('FAIL')
        sys.exit(1)
    print('PASS')
