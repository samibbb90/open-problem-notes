// Second check of the enumerations in the note "Isospectral drums with four-sided tiles" (Finite checks 2 and 3).
// It shares no code with check_patterns.py and uses other methods: hyperplanes are treated as sets of points, all lists
// are tried by brute force, a tree is recognised by the full cycle A_1 A_2 A_3, and lists are counted with orbit lengths.
//
//   c++ -O2 -std=c++17 check_patterns_2.cpp -o check_patterns_2 && ./check_patterns_2 certificate.txt
//
// Takes a few seconds.  The last line is PASS (exit status 0) or FAIL (exit status 1).
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
typedef vector<int> Perm;
typedef vector<Perm> Pattern;

[[noreturn]] void fail(const string &s) { cout << "error: " << s << "\nFAIL" << endl; exit(1); }
void need(bool c, const string &s) { if (!c) fail(s); }

int swaps(const Perm &p) { int k = 0; for (size_t i = 0; i < p.size(); i++) k += p[i] > (int)i; return k; }

// ------------------------------------------------ canonical form: depth-first numbering from every tile
void visit(const Pattern &P, int x, vector<int> &no, int &next, vector<int> &code) {
    no[x] = next++;
    for (size_t s = 0; s < P.size(); s++) {
        int y = P[s][x];
        if (y == x) code.push_back(-1);
        else if (no[y] >= 0) code.push_back(no[y]);
        else { code.push_back(-2); visit(P, y, no, next, code); }
    }
}
vector<int> canonical(const Pattern &P) {
    vector<int> best;
    for (size_t r = 0; r < P[0].size(); r++) {
        vector<int> no(P[0].size(), -1), code; int next = 0;
        visit(P, r, no, next, code);
        if (best.empty() || code < best) best = code;
    }
    return best;
}
typedef pair<vector<int>, vector<int>> Name;
Name className(const Pattern &A, const Pattern &B, const vector<vector<int>> &sym) {
    Name best; bool first = true;
    for (auto &s : sym) {
        Pattern a, b;
        for (int i : s) { a.push_back(A[i]); b.push_back(B[i]); }
        Name n(canonical(a), canonical(b));
        if (n.second < n.first) swap(n.first, n.second);
        if (first || n < best) best = n, first = false;
    }
    return best;
}

// ------------------------------------------------ the geometry PG(d-1,q), q = 2 or 3
struct Geometry {
    int d, q, n;
    vector<vector<int>> point;
    vector<unsigned> plane;                      // sets of points
    vector<Perm> onPoints, onPlanes;             // all collineations of order two
    vector<int> tau;
    long order;
};
Geometry geometry(int d, int q) {
    Geometry g; g.d = d; g.q = q;
    int all = 1; for (int i = 0; i < d; i++) all *= q;
    auto digit = [&](int v, int i) { while (i--) v /= q; return v % q; };
    map<vector<int>, int> number;
    for (int v = 1; v < all; v++) {
        vector<int> w; for (int i = 0; i < d; i++) w.push_back(digit(v, i));
        int k = 0; while (!w[k]) k++;
        if (w[k] == 1) { number[w] = g.point.size(); g.point.push_back(w); }
    }
    g.n = g.point.size();
    for (auto &h : g.point) {
        unsigned set = 0;
        for (int x = 0; x < g.n; x++) { int s = 0; for (int i = 0; i < d; i++) s += h[i]*g.point[x][i]; if (s % q == 0) set |= 1u << x; }
        g.plane.push_back(set);
    }
    // run through all lists of d images of the unit vectors (columns)
    set<Perm> seen; g.order = 0;
    vector<int> c(d, 1);
    for (;;) {
        Perm p; bool ok = true;
        unsigned hit = 0;
        for (auto &v : g.point) {
            vector<int> w(d, 0);
            for (int j = 0; j < d; j++) for (int i = 0; i < d; i++) w[i] = (w[i] + v[j]*digit(c[j], i)) % q;
            int k = 0; while (k < d && !w[k]) k++;
            if (k == d) { ok = false; break; }                      // singular matrix
            if (w[k] != 1) for (int &z : w) z = z*2 % q;            // q = 3: multiply by 2 = 1/2
            int im = number[w];
            p.push_back(im); hit |= 1u << im;
        }
        if (ok) {
            need(hit == (1u << g.n) - 1, "a collineation is not bijective");
            g.order++;
            bool two = true, one = true;
            for (int x = 0; x < g.n; x++) { two = two && p[p[x]] == x; one = one && p[x] == x; }
            if (two && !one && seen.insert(p).second) {
                Perm b;
                for (unsigned s : g.plane) {
                    unsigned t = 0; for (int x = 0; x < g.n; x++) if (s >> x & 1) t |= 1u << p[x];
                    int k = find(g.plane.begin(), g.plane.end(), t) - g.plane.begin();
                    need(k < g.n, "a plane is not mapped to a plane");
                    b.push_back(k);
                }
                g.onPoints.push_back(p); g.onPlanes.push_back(b); g.tau.push_back(swaps(p));
                need(swaps(b) == swaps(p), "points and planes differ");
            }
        }
        int i = 0; while (i < d && ++c[i] == all) c[i++] = 1;
        if (i == d) break;
    }
    g.order /= q - 1;                                               // matrices up to factors
    return g;
}

// corner between two sides: number of closed circuits, their common length (0: none, -1: different), largest open fan
struct Corner { int closed, length, fan; };
Corner corner(const Perm &p, const Perm &r) {
    int n = p.size(); vector<char> done(n, 0); Corner c{0, 0, 0};
    // open fans are paths: walk along them from the tiles where one of the two sides is unglued
    for (int x = 0; x < n; x++) for (int s = 0; s < 2; s++) {
        const Perm &a = s ? r : p, &b = s ? p : r;
        if (done[x] || a[x] != x) continue;
        int y = x, k = 1; bool useB = true; done[x] = 1;
        for (;;) { int z = useB ? b[y] : a[y]; if (z == y) break; y = z; done[y] = 1; k++; useB = !useB; }
        c.fan = max(c.fan, k);
    }
    for (int x = 0; x < n; x++) if (!done[x]) {
        int y = x, k = 0;
        do { done[y] = 1; y = p[y]; done[y] = 1; y = r[y]; k += 2; } while (y != x);
        c.closed++;
        c.length = c.length == 0 || c.length == k ? k : -1;
    }
    return c;
}
bool connected(const vector<const Perm *> &P) {
    int n = P[0]->size(); unsigned s = 1, old = 0;
    while (s != old) { old = s; for (int x = 0; x < n; x++) if (old >> x & 1) for (auto p : P) s |= 1u << (*p)[x]; }
    return s == (1u << n) - 1;
}

struct Found { map<Name, long> size; map<Name, bool> same; long lists; };
vector<vector<int>> square() {
    vector<vector<int>> s;
    for (int k = 0; k < 4; k++) { s.push_back({k, (k+1)%4, (k+2)%4, (k+3)%4}); s.push_back({k, (k+3)%4, (k+2)%4, (k+1)%4}); }
    return s;
}
vector<vector<int>> allOrders() {
    vector<vector<int>> s; vector<int> p{0, 1, 2};
    do s.push_back(p); while (next_permutation(p.begin(), p.end()));
    return s;
}
// adds up (length of the conjugacy class of the first collineation) for all lists found; must be a multiple of the group order
Found fourSided(const Geometry &g) {
    int m = g.onPoints.size(); vector<int> cl(m*m, -1);
    for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) {
        Corner a = corner(g.onPoints[i], g.onPoints[j]), b = corner(g.onPlanes[i], g.onPlanes[j]);
        need(a.closed == b.closed, "points and planes differ at a corner");
        bool ok = a.closed == 0 || (a.length == b.length && a.length >= 4 && max(a.fan, b.fan) <= a.length);
        if (ok) cl[i*m+j] = a.closed;
    }
    map<int, int> rep, len; for (int i = m-1; i >= 0; i--) { rep[g.tau[i]] = i; len[g.tau[i]]++; }
    Found f; f.lists = 0; long total = 0; auto sym = square();
    map<vector<int>, Name> cache;
    for (auto &r : rep) { int a = r.second;
        for (int b = 0; b < m; b++) if (cl[a*m+b] >= 0) for (int c = 0; c < m; c++) if (cl[b*m+c] >= 0) {
            int need3 = g.tau[a] + g.tau[b] + g.tau[c] - (g.n - 1) - cl[a*m+b] - cl[b*m+c];
            for (int e = 0; e < m; e++) {
                int x = cl[c*m+e], y = cl[e*m+a];
                if (x < 0 || y < 0 || x + y != need3 + g.tau[e]) continue;
                if (!connected({&g.onPoints[a], &g.onPoints[b], &g.onPoints[c], &g.onPoints[e]})) continue;
                Pattern A{g.onPoints[a], g.onPoints[b], g.onPoints[c], g.onPoints[e]}, B{g.onPlanes[a], g.onPlanes[b], g.onPlanes[c], g.onPlanes[e]};
                vector<int> ca = canonical(A), key = ca; auto cb = canonical(B); key.insert(key.end(), cb.begin(), cb.end());
                auto it = cache.find(key);
                if (it == cache.end()) it = cache.emplace(key, className(A, B, sym)).first;
                f.size[it->second] += len[r.first]; total += len[r.first];
                if (ca == cb) f.same[it->second] = true;
            }
        }
    }
    need(total % g.order == 0, "orbit lengths");
    f.lists = total / g.order; for (auto &s : f.size) { need(s.second % g.order == 0, "orbit lengths"); s.second /= g.order; }
    return f;
}
Found trees(const Geometry &g) {
    int m = g.onPoints.size(); map<int, int> rep, len; for (int i = m-1; i >= 0; i--) { rep[g.tau[i]] = i; len[g.tau[i]]++; }
    Found f; long total = 0; auto sym = allOrders(); map<vector<int>, Name> cache;
    for (auto &r : rep) { int a = r.second;
        for (int b = 0; b < m; b++) for (int c = 0; c < m; c++) {
            if (g.tau[a] + g.tau[b] + g.tau[c] != g.n - 1) continue;
            int x = 0, k = 0;                                       // length of the cycle of A_1 A_2 A_3 through 0
            do { x = g.onPoints[a][g.onPoints[b][g.onPoints[c][x]]]; k++; } while (x);
            if (k != g.n) continue;
            Pattern A{g.onPoints[a], g.onPoints[b], g.onPoints[c]}, B{g.onPlanes[a], g.onPlanes[b], g.onPlanes[c]};
            vector<int> ca = canonical(A), key = ca; auto cb = canonical(B); key.insert(key.end(), cb.begin(), cb.end());
            need(ca != cb, "a tree-like pair with A = B");
            auto it = cache.find(key);
            if (it == cache.end()) it = cache.emplace(key, className(A, B, sym)).first;
            f.size[it->second] += len[r.first]; total += len[r.first];
        }
    }
    need(total % g.order == 0, "orbit lengths");
    f.lists = total / g.order;
    return f;
}

int main(int argc, char **argv) {
    // ---- input
    string file = argc > 1 ? argv[1] : "certificate.txt", line;
    ifstream in(file); need(bool(in), "cannot open " + file);
    map<string, int> rows; map<string, Pattern> four[2]; map<string, map<int, Perm>> tree[2]; map<string, int> size;
    while (getline(in, line)) {
        istringstream s(line); string key; if (!(s >> key) || key[0] == '#') continue;
        rows[key]++;
        if (key == "FOURSIDED") {
            string name, w; s >> name; int f[4][4];
            for (int i = 0; i < 4; i++) { need(bool(s >> w) && w.size() == 4, line); for (int j = 0; j < 4; j++) { need(w[j] == '0' || w[j] == '1', line); f[i][j] = w[j] - '0'; } }
            need(!(s >> w) && !four[0].count(name), line);
            Pattern A(4, Perm(15)), B(4, Perm(15));
            for (int x = 1; x < 16; x++) for (int i = 0; i < 4; i++) {
                int dx = 0, y = x, z = x;
                for (int j = 0; j < 4; j++) dx ^= f[i][j] & (x >> j);
                if (dx & 1) y ^= 1 << i;
                if (x >> i & 1) for (int j = 0; j < 4; j++) z ^= f[i][j] << j;
                need(y > 0 && z > 0 && f[i][i] == 0, line);
                A[i][x-1] = y-1; B[i][x-1] = z-1;
            }
            four[0][name] = A; four[1][name] = B;
        } else if (key == "TREE") {
            string name, member; int n = 0, side = 0; char ch; int a, b;
            need(bool(s >> name >> n >> side >> member) && (n == 7 || n == 13 || n == 15) && side >= 1 && side <= 3 && (member == "A" || member == "B"), line);
            Perm p(n); iota(p.begin(), p.end(), 0);
            while (s >> ch) {
                need(ch == '(' && bool(s >> a >> b >> ch) && ch == ')' && a >= 0 && b >= 0 && a < n && b < n && a != b && p[a] == a && p[b] == b, line);
                p[a] = b; p[b] = a;
            }
            need(!tree[member == "B"][name].count(side) && (!size.count(name) || size[name] == n), line);
            size[name] = n; tree[member == "B"][name][side] = p;
        } else need(key == "QUAD" || key == "PAIR" || key == "TILE" || key == "CORNER", line);
    }
    need(rows["QUAD"] == 1 && rows["PAIR"] == 2 && rows["TILE"] == 60 && rows["CORNER"] == 80 && rows["FOURSIDED"] == 6 && rows["TREE"] == 96, "wrong numbers of rows");
    need(four[0].size() == 6 && tree[0].size() == 16 && tree[1].size() == 16, "names of the patterns");

    // ---- four sides
    Geometry g32 = geometry(4, 2), g22 = geometry(3, 2), g23 = geometry(3, 3);
    need(g32.order == 20160 && g22.order == 168 && g23.order == 5616, "group orders");
    need(g32.onPoints.size() == 315 && g22.onPoints.size() == 21 && g23.onPoints.size() == 117, "numbers of collineations of order two");
    Found f = fourSided(g32);
    cout << "PG(3,2), four sides: " << f.lists << " lists in " << f.size.size() << " classes, A = B in " << f.same.size() << " classes" << endl;
    need(f.lists == 76 && f.size.size() == 8 && f.same.size() == 2, "totals");
    set<Name> names; string text;
    for (auto &p : four[0]) {
        Name n = className(p.second, four[1][p.first], square());
        need(f.size.count(n) && !f.same.count(n), "pattern " + p.first + " was not found"); names.insert(n);
        text += " " + p.first + ":" + to_string(f.size[n]);
        for (const Pattern *P : {&p.second, &four[1][p.first]}) {   // doubly transitive: one orbit on ordered pairs of tiles
            set<pair<int, int>> seen{{0, 1}}; vector<pair<int, int>> todo{{0, 1}};
            while (!todo.empty()) {
                auto [x, y] = todo.back(); todo.pop_back();
                for (auto &g : *P) if (seen.insert({g[x], g[y]}).second) todo.push_back({g[x], g[y]});
            }
            need(seen.size() == 210, "pattern " + p.first + " is not doubly transitive");
        }
    }
    need(names.size() == 6, "two of the patterns I, ..., VI are equivalent");
    cout << "the six classes with A != B (doubly transitive) and the numbers of lists in them:" << text << endl;
    need(text == " I:8 II:16 III:4 IV:8 V:16 VI:8", "sizes of the classes");
    need(fourSided(g22).lists == 0 && fourSided(g23).lists == 0, "four-sided patterns in a plane");
    cout << "PG(2,2) and PG(2,3), four sides: none" << endl;

    // ---- trees
    int k = 0; long expect[3][2] = {{14, 3}, {52, 9}, {30, 4}};
    for (const Geometry *g : {&g22, &g23, &g32}) {
        Found t = trees(*g); set<Name> here; string list;
        for (auto &p : tree[0]) if (size[p.first] == g->n) {
            Pattern A, B; for (int s = 1; s <= 3; s++) { need(p.second.count(s) && tree[1][p.first].count(s), "sides"); A.push_back(p.second[s]); B.push_back(tree[1][p.first][s]); }
            Name n = className(A, B, allOrders());
            need(t.size.count(n), "pair " + p.first + " was not found"); here.insert(n); list += " " + p.first;
        }
        cout << g->n << " tiles, trees, three sides: " << t.lists << " lists in " << t.size.size() << " classes:" << list << endl;
        need(t.lists == expect[k][0] && (long)t.size.size() == expect[k][1] && here.size() == t.size.size(), "totals"); k++;
    }

    // ---- the biplane with 11 points: try all permutations of order two of the points
    set<set<int>> blocks; for (int i = 0; i < 11; i++) { set<int> b; for (int j : {1, 3, 4, 5, 9}) b.insert((i + j) % 11); blocks.insert(b); }
    long tried = 0, good = 0; vector<int> p(11, -1);
    auto rec = [&](auto &&self, int x) -> void {
        while (x < 11 && p[x] >= 0) x++;
        if (x == 11) {
            tried++; int fixed = 0; for (int i = 0; i < 11; i++) fixed += p[i] == i;
            if (fixed == 11) return;
            for (auto &b : blocks) { set<int> c; for (int i : b) c.insert(p[i]); if (!blocks.count(c)) return; }
            good++; need(fixed == 3, "an automorphism of order two of the biplane does not have three fixed points"); return;
        }
        for (int y = x; y < 11; y++) if (p[y] < 0) { p[x] = y; p[y] = x; self(self, x + 1); p[x] = p[y] = -1; }
    };
    rec(rec, 0);
    cout << "biplane with 11 points: " << good << " of the " << tried - 1 << " permutations of order two are automorphisms, all with 3 fixed points" << endl;
    need(tried == 35696 && good == 55, "totals");
    cout << "PASS" << endl;
    return 0;
}
