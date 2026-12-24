#!/usr/bin/env python3
"""Second check of the lower bounds in the note, written separately from lower_bounds.py and with its own data.

usage: python3 second_check.py        Python 3 standard library only, exact integers and fractions, about two seconds.

Sections 0-2 check the patterns, the certificate for all n and the small certificates. For 18 and 30 teams this program does
not follow the argument of the note: section 3 is an exhaustive search for all sets of 8 (13) normal teams that satisfy the
inequalities of Lemma 3(b), and section 4 excludes the 11 sets that it finds for 30 teams by counting games with maximum matchings.

Notation. Q = ceil((n-1)/3). A normal pattern that starts at home (1 = home) is given by the positions x <= y of its shortened runs:
   not mirrored, n = 6m   : 1 <= x < y <= 2Q, x+y odd           number of differing slots = |x-x'|+|y-y'|
   mirrored,     n = 6m+2 : 1 <= x <= y <= Q (first half)       number of differing slots = 2(|x-x'|+|y-y'|)
Cone inequality, for every set of normal teams that start at home, every real centre z and every R >= 0:
   (*)  sum over the teams of max(0, R-dist(team,z)) <= phi(R) := max over integers c of c(R+1-c) <= (R+1)^2/4;   phi(2j) = j(j+1)
"""
import math, itertools
from fractions import Fraction as F

def phi(R):
    c = math.floor((R+1)/2); return max(z*(R+1-z) for z in (c-1, c, c+1) if z >= 0)
def Q_(n): return -(-(n-1)//3)
def points(n, mir):
    r = Q_(n) if mir else 2*Q_(n)
    return [(x, y) for x in range(1, r+1) for y in range(x if mir else x+1, r+1) if mir or (x+y) % 2]
def word(n, mir, x, y):                       # the home/away pattern (x,y), all 2(n-1) slots
    r = Q_(n) if mir else 2*Q_(n); w = []
    for i in range(1, r+1): w += [i % 2]*(3-(i == x)-(i == y))
    return w+[1-a for a in w] if mir else w
def base(n): return n*(n-1)+n*Q_(n)

# ---------------------------------------------------------------- 0. the patterns, from the definition
def normal_words(n, mir):                     # generated slot by slot
    N, Q, out = n-1, Q_(n), []
    def rec(w, h, hr, ar, run):
        a = len(w)-h
        if hr > Q or ar > Q or h > N or a > N: return
        if N-h > 3*(Q-hr)+(3-run if w[-1] else 0) or N-a > 3*(Q-ar)+(0 if w[-1] else 3-run): return
        if len(w) == 2*N:
            if hr == ar == Q: out.append(tuple(w))
            return
        for b in (1, 0):
            if mir and len(w) >= N and w[len(w)-N] == b: continue
            if b == w[-1]:
                if run < 3: rec(w+[b], h+b, hr, ar, run+1)
            else: rec(w+[b], h+b, hr+b, ar+1-b, 1)
    rec([1], 1, 1, 0, 1); return out
for n, mir in [(n, 0) for n in range(6, 37, 6)]+[(n, 1) for n in range(8, 39, 6)]:
    P = points(n, mir); W = [tuple(word(n, mir, *p)) for p in P]; f = 2 if mir else 1
    assert sorted(W) == sorted(normal_words(n, mir))
    assert all(sum(a != b for a, b in zip(W[i], W[j])) == f*(abs(P[i][0]-P[j][0])+abs(P[i][1]-P[j][1])) for i in range(len(P)) for j in range(i))
print('0. patterns and distance formula checked for n = 6..36 and mirrored n = 8..38')

# ---------------------------------------------------------------- 1. one certificate for all large n
N0 = 30                                       # centre (s,t)/30, radius r/30, weight w; the patterns lie in 0 <= xi <= eta <= 1
GEN = [(0,0,2,2), (30,30,2,2), (0,1,3,2), (29,30,3,2), (2,2,6,1), (28,28,6,1), (0,30,6,1), (0,5,13,1), (25,30,13,1), (9,21,39,1)]
m0 = min(F(sum(w*max(0, 2*r-abs(x-2*s)-abs(y-2*t)) for s, t, r, w in GEN), 2) for x in range(2*N0+1) for y in range(x, 2*N0+1))
assert m0 == 27                               # piecewise linear: all half-integer points suffice
def kmax(M): return math.floor(F(N0)/(m0*M)*sum(w*phi(F(r*M, N0)) for s, t, r, w in GEN))
def e_plain(n): return max(0, n//2-kmax(F(2*n, 3)-2))
def e_mirr(n): return max(0, n//2-kmax(F(2*(n-2), 3)))
bad1 = [n for n in range(6, 1201, 6) if e_plain(n) < n//12]; bad2 = [n for n in range(8, 1203, 6) if e_mirr(n) < (n-2)//12]
assert bad1 == [12] and bad2 == [14, 26]
A = F(sum(w*r*r for s, t, r, w in GEN), 4*N0)/m0; B = F(sum(w*r for s, t, r, w in GEN), 2)/m0; C = F(N0*sum(w for s, t, r, w in GEN), 4)/m0
# at most A*M+B+C/M normal teams start at home. For n = 12q, 12q+6 (M = 8q-2, 8q+2) and mirrored n = 12q+2, 12q+8 (M = 8q, 8q+4)
# the claims follow when these are > 0; they increase with q because 5-8A > 0
tail = [lambda q: (5-8*A)*q+2*A+1-B-C/(8*q-2), lambda q: (5-8*A)*q+4-2*A-B-C/(8*q+2), lambda q: (5-8*A)*q+2-B-C/(8*q), lambda q: (5-8*A)*q+5-4*A-B-C/(8*q+4)]
for f, (a, b, c, d) in zip(tail, ((12, 0, 8, -2), (12, 6, 8, 2), (12, 2, 8, 0), (12, 8, 8, 4))):
    for q in (5, 6, 77): n, M = a*q+b, c*q+d; assert f(q) == F(n, 2)-(A*M+B+C/M)-(q-1)
assert 5-8*A > 0 and all(f(4) > 0 for f in tail)
print('1. certificate for all n: minimum', m0, '; e >= floor(n/12) except for n =', bad1, '; mirrored e >= floor((n-2)/12) except for n =', bad2)

# ---------------------------------------------------------------- 2. the exceptional sizes (integer centres s <= t, radius 2j, weight)
SMALL = {(12, 0): [(1,2,1,1), (1,2,2,1), (2,7,5,1), (3,6,5,1), (7,8,1,1), (7,8,2,1)],
         (14, 1): [(1,1,1,2), (1,2,2,1), (1,5,1,1), (2,4,6,1), (3,3,1,1), (4,5,2,1), (5,5,1,2)],
         (26, 1): [(1,1,1,4), (1,2,3,2), (1,9,1,2), (3,6,11,1), (3,7,11,1), (8,9,4,2), (9,9,1,4)]}
e = {}
for (n, mir), cert in SMALL.items():
    d = 2 if mir else 1; tot = sum(w*j*(j+1) for s, t, j, w in cert)
    mn = min(sum(w*max(0, 2*j-d*(abs(x-s)+abs(y-t))) for s, t, j, w in cert) for x, y in points(n, mir)); e[n, mir] = n//2-tot//mn
print('2. small certificates: e >=', {('mirrored ' if m else '')+str(n): v for (n, m), v in e.items()})
assert e == {(12, 0): 1, (14, 1): 1, (26, 1): 2}

# ---------------------------------------------------------------- 3. exhaustive search: 18 teams, 8 normal; 30 teams, 13 normal
def allsets(n, K, cert):
    """All K-sets of normal patterns that satisfy (*) for all integer centres s <= t and R = 2, 4, .., 2K.
    With f(p) = sum of w*max(0, 2j-dist(p,(s,t))) over the cones of cert and mn = min f:
       sum over the set of (f(p)-mn) + sum over the cones of w*(unused part of j(j+1)) = slack.
    So every cone of cert has to be filled up to slack//w; the search branches on a cone that still needs teams.
    The remaining room of all cones is kept in one integer, 12 bits per cone; the top bit of each field detects an overfull cone."""
    P = points(n, 0); r = 2*Q_(n); con = lambda s, t, j, p: max(0, 2*j-abs(p[0]-s)-abs(p[1]-t))
    CO = [(s, t, j) for s in range(1, r+1) for t in range(s, r+1) for j in range(1, K+1)]; bits = 12
    guard = sum(1 << (bits*i+bits-1) for i in range(len(CO))); full = sum(j*(j+1) << (bits*i) for i, (s, t, j) in enumerate(CO))
    add = {p: sum(con(s, t, j, p) << (bits*i) for i, (s, t, j) in enumerate(CO)) for p in P}
    f = {p: sum(w*con(s, t, j, p) for s, t, j, w in cert) for p in P}; mn = min(f.values()); slack = sum(w*j*(j+1) for s, t, j, w in cert)-K*mn
    val = [{p: con(s, t, j, p) for p in P} for s, t, j, w in cert]; sols = []; nodes = 0
    def rec(S, cand, room, sl):
        nonlocal nodes; nodes += 1; need = K-len(S)
        if not need: sols.append(tuple(sorted(S))); return
        c2 = [p for p in cand if f[p]-mn <= sl and ((room | guard)-add[p]) & guard == guard]
        if len(c2) < need: return
        br = c2
        for (s, t, j, w), v in zip(cert, val):              # this cone must still receive at least `must`
            must = j*(j+1)-sum(v[p] for p in S)-sl//w; g = sorted((v[p] for p in c2 if v[p]), reverse=True)
            if sum(g[:need]) < must: return
            if must > 0 and len(g) < len(br): br = sorted((p for p in c2 if v[p]), key=lambda p: -v[p])
        rest = list(c2)
        for p in br: rest.remove(p); rec(S+[p], rest, room-add[p], sl-f[p]+mn)
    rec([], P, full, slack); assert len(set(sols)) == len(sols); return sorted(sols), nodes
def subsets_ok(n, S):                          # c(c-1) <= sum over the slots of min(home, away), for ALL subsets, from the patterns
    W = [word(n, 0, *p) for p in S]
    for c in range(2, len(S)+1):
        for T in itertools.combinations(W, c):
            if sum(min(h, c-h) for h in map(sum, zip(*T))) < c*(c-1): return False
    return True
S18, nd18 = allsets(18, 8, [(1,2,1,2), (1,3,2,2), (1,4,2,1), (1,12,1,2), (4,9,8,2), (9,12,2,1), (10,12,2,2), (11,12,1,2)])
S30, nd30 = allsets(30, 13, [(1,2,1,4), (1,5,4,2), (1,20,2,2), (2,3,2,2), (6,15,13,1), (7,14,13,1), (16,20,4,2), (18,19,2,2), (19,20,1,4)])
print('3. 18 teams: sets of 8 normal teams:', len(S18), '(%d nodes);  30 teams: sets of 13 normal teams:' % nd18, len(S30), '(%d nodes); all of them pass the condition for all subsets: %s' % (nd30, all(subsets_ok(30, S) for S in S30)))
assert not S18 and len(S30) == 11

# ---------------------------------------------------------------- 4. the 11 sets cannot play each other
# groups G1|G2|..: consider only the games "i at home against j" with group(i) >= group(j); in each slot at most a maximum matching of them fits
GROUPS = '''1,2 1,8 1,18 1,20 2,3 4,5 7,8 9,10 | 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 1,18 1,20 2,3 4,5 7,8 10,11 | 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 1,18 1,20 2,3 4,5 7,8 | 11,12 | 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 2,3 4,5 7,8 | 1,18 1,20 | 12,13 13,14 13,20 16,17 18,19 19,20
1,2 1,8 1,20 2,3 2,19 4,5 7,8 9,10 | 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 2,3 4,5 | 7,8 | 1,20 2,19 10,11 13,14 13,20 16,17 18,19 19,20
1,2 1,8 2,3 4,5 7,8 | 1,20 2,19 | 11,12 13,14 13,20 16,17 18,19 19,20
1,2 1,8 1,20 2,3 3,20 4,5 7,8 8,9 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 1,20 2,3 3,20 4,5 7,8 9,10 13,14 | 13,20 16,17 18,19 19,20
1,2 1,8 2,3 4,5 | 7,8 | 1,20 3,20 10,11 13,14 13,20 16,17 18,19 19,20
1,2 1,8 2,3 4,5 | 7,8 | 1,20 3,20 11,12 13,14 13,20 16,17 18,19 19,20'''
def matching(adj):                             # maximum bipartite matching by augmenting paths
    mate = {}
    def aug(u, seen):
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                if v not in mate or aug(mate[v], seen): mate[v] = u; return True
        return False
    return sum(aug(u, set()) for u in adj)
done = set(); res = []
for line in GROUPS.split('\n'):
    g = {tuple(map(int, p.split(','))): i for i, G in enumerate(line.split('|')) for p in G.split()}; T = sorted(g); W = {p: word(30, 0, *p) for p in T}
    games = {(p, q) for p in T for q in T if p != q and g[p] >= g[q]}
    room = sum(matching({p: [q for q in T if (p, q) in games and not W[q][s]] for p in T if W[p][s]}) for s in range(58))
    assert room < len(games); done.add(tuple(T)); res.append((len(games), room))
assert done == set(S30); print('4. the 11 sets are impossible (games needed, room):', res)

# ---------------------------------------------------------------- 5. the results
low = {(18, 0): base(18)+2, (30, 0): base(30)+3}
for n in (12, 24, 36): low[n, 0] = base(n)+max(e_plain(n), e.get((n, 0), 0))
for n in (14, 20, 26, 32, 38): low[n, 1] = base(n)+max(e_mirr(n), e.get((n, 1), 0))
print('5. lower bounds:', ', '.join('%s%d teams %d' % ('mirrored ' if m else '', n, v) for (n, m), v in sorted(low.items(), key=lambda z: (z[0][1], z[0][0]))))
assert low == {(12,0):181, (18,0):416, (24,0):746, (30,0):1173, (36,0):1695, (14,1):253, (20,1):521, (26,1):886, (32,1):1346, (38,1):1903}
print('SECOND CHECK PASSED')
