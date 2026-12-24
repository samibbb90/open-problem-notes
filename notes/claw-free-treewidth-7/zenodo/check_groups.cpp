// Second complete check of the finite statement (F_W), W = 4, 5 or 6, in Section 10 of the note "The Matthews-Sumner conjecture for
// graphs of treewidth at most seven".  It was written separately from check_columns.cpp and uses other methods.
//
//   words      In a path system every vertex on a path has exactly one unused edge (or port), and a vertex on no path has three, which
//              lead to vertices on paths.  So the unused edges form a matching with some stars; we go through all of them.
//   claims     The smallest number of edges between two groups of vertices is found with edge-disjoint paths.
//   (a) joins  are monotone: if a set I of words and claims is contained in the behaviour of N, then the join of M with I is contained in
//              the join of M with N, for the same ports.  So if the first join contains a piece of the list, or is excluded, the same
//              holds for the second one.  All pieces N in all numberings are therefore collected in groups with the same claims, and each
//              group is divided again and again into two parts.  We test the intersection I of a part and go on only if this test fails;
//              the last parts are single pieces.  The number of excluded joins is computed exactly.
//   (b)        The 96 closings with K2 are treated one by one.
// Only the claims (A,c) with 2 <= |A| <= k-2 are stored; the two trivial claims of every piece are added when claims are joined.
//
// compile:  c++ -O3 -std=c++17 check_groups.cpp -o check_groups
// usage:    ./check_groups pieces_w6_short.txt 6       complete check for W = 6 (130 seconds on one core, 0.4 GB)
//           ./check_groups list W any                  the same for any other list; the numbers of the note are not used
// The last line is PASS (exit status 0) or FAIL (exit status 1).
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <map>
#include <string>
#include <utility>
#include <vector>
using namespace std;
typedef unsigned long long u64;

[[noreturn]] void fail(const string& message) { printf("%s\nFAIL\n", message.c_str()); exit(1); }
int bits(u64 x) { return __builtin_popcountll(x); }
int lowest(u64 x) { return __builtin_ctzll(x); }

// ---------------------------------------------------------------------------------------------------------------- words
// mate[i] is the port at the other end of the path that uses port i, or -1; ones is the set of the unused ports with the character 1.
struct Word { int k, mate[6], ones; };
vector<Word> alphabet[7];
vector<int> numberOf[7];

int code(const Word& w) { int r = 0; for (int i = 0; i < w.k; i++) r = 8 * r + (w.mate[i] >= 0 ? 2 + w.mate[i] : w.ones >> i & 1); return r; }
int find(const Word& w) { int r = numberOf[w.k][code(w)]; if (r < 0) fail("unknown word"); return r; }

void enumerate(Word& w, int i, int done) {            // done = set of the ports that are already used
    if (i == w.k) {
        if (done || (w.k == 3 && !w.ones)) { numberOf[w.k][code(w)] = alphabet[w.k].size(); alphabet[w.k].push_back(w); }
        return;
    }
    if (done >> i & 1) { enumerate(w, i + 1, done); return; }
    enumerate(w, i + 1, done);
    w.ones |= 1 << i; enumerate(w, i + 1, done); w.ones &= ~(1 << i);
    for (int h = i + 1; h < w.k; h++) if (!(done >> h & 1)) {
        w.mate[i] = h; w.mate[h] = i;
        enumerate(w, i + 1, done | 1 << i | 1 << h);
        w.mate[i] = w.mate[h] = -1;
    }
}

struct Behaviour {
    u64 word[7] = {}, claim[2] = {};                  // word: a set of words; bit A of claim[c-1]: the claim (A,c)
    bool operator<(const Behaviour& o) const { return memcmp(this, &o, sizeof o) < 0; }
    bool operator==(const Behaviour& o) const { return memcmp(this, &o, sizeof o) == 0; }
    bool has(int i) const { return word[i >> 6] >> (i & 63) & 1; }
    void add(int i) { word[i >> 6] |= 1ull << (i & 63); }
};

// Port i gets the new number to[i].
struct Renumber {
    int k;
    vector<int> word, set;
    Renumber(int k, const vector<int>& to) : k(k), set(1 << k) {
        for (const Word& w : alphabet[k]) {
            Word r{k, {-1, -1, -1, -1, -1, -1}, 0};
            for (int i = 0; i < k; i++) { if (w.mate[i] >= 0) r.mate[to[i]] = to[w.mate[i]]; if (w.ones >> i & 1) r.ones |= 1 << to[i]; }
            word.push_back(find(r));
        }
        for (int A = 0; A < 1 << k; A++) for (int i = 0; i < k; i++) if (A >> i & 1) set[A] |= 1 << to[i];
    }
    Behaviour operator()(const Behaviour& b) const {
        Behaviour r;
        for (int h = 0; h < 7; h++) for (u64 x = b.word[h]; x; x &= x - 1) r.add(word[64 * h + lowest(x)]);
        for (int c = 0; c < 2; c++) for (u64 x = b.claim[c]; x; x &= x - 1) r.claim[c] |= 1ull << set[lowest(x)];
        return r;
    }
};
// All numberings in which j ports get the numbers 0..j-1 and the others keep their order; the j ports in all orders or in increasing order.
vector<Renumber> numberings(int k, int j, bool allOrders) {
    vector<Renumber> r;
    vector<int> to(k);
    for (int i = 0; i < k; i++) to[i] = i;
    do {
        int inner = -1, outer = -1;
        bool good = true;
        for (int i = 0; i < k; i++) if (to[i] >= j) { good &= to[i] > outer; outer = to[i]; } else if (!allOrders) { good &= to[i] > inner; inner = to[i]; }
        if (good) r.emplace_back(k, to);
    } while (next_permutation(to.begin(), to.end()));
    return r;
}

// --------------------------------------------------------------------------------------------------------------- pieces
struct Piece {
    int k = 0, n = 0, port[6] = {}, portsAt[30] = {};
    vector<int> near[30];
    Behaviour b;
};
const int UNDECIDED = -2, OFF = -1, PORT = 100;       // skip[v] = the unused edge of v: a neighbour, or PORT + number of a port

struct PathSystems {
    Piece& P;
    int skip[30];
    explicit PathSystems(Piece& P) : P(P) { fill(skip, skip + 30, UNDECIDED); go(0); }
    void go(int v) {
        while (v < P.n && skip[v] != UNDECIDED) v++;
        if (v == P.n) { record(); return; }
        for (int i = 0; i < P.k; i++) if (P.port[i] == v) { skip[v] = PORT + i; go(v + 1); }
        skip[v] = UNDECIDED;
        for (int w : P.near[v]) if (skip[w] == UNDECIDED) { skip[v] = w; skip[w] = v; go(v + 1); skip[v] = skip[w] = UNDECIDED; }
        star(v, v);
        for (int w : P.near[v]) star(w, v);
    }
    void star(int w, int v) {                         // w is on no path, and its neighbours do not use their edges to w
        if (skip[w] != UNDECIDED) return;
        for (int u : P.near[w]) if (skip[u] != UNDECIDED) return;
        skip[w] = OFF;
        for (int u : P.near[w]) skip[u] = w;
        go(v);
        skip[w] = UNDECIDED;
        for (int u : P.near[w]) skip[u] = UNDECIDED;
    }
    void record() {
        int up[30], first[30];                        // components of the graph of the used edges; first = a used port in the component
        for (int v = 0; v < P.n; v++) { up[v] = v; first[v] = -1; }
        auto root = [&](int v) { while (up[v] != v) v = up[v]; return v; };
        for (int v = 0; v < P.n; v++) if (skip[v] != OFF) for (int w : P.near[v]) if (w < v && skip[w] != OFF && skip[v] != w) up[root(v)] = root(w);
        Word word{P.k, {-1, -1, -1, -1, -1, -1}, 0};
        for (int i = 0; i < P.k; i++) {
            const int v = P.port[i], r = root(v);
            if (skip[v] == OFF) continue;
            if (skip[v] == PORT + i) word.ones |= 1 << i;
            else if (first[r] < 0) first[r] = i;
            else { word.mate[i] = first[r]; word.mate[first[r]] = i; }
        }
        for (int v = 0; v < P.n; v++) if (skip[v] != OFF && first[root(v)] < 0) return;      // a closed cycle
        const int all = word.ones;
        for (int s = all;; s = (s - 1) & all) { word.ones = s; P.b.add(find(word)); if (!s) break; }
    }
};

int smallestCut(const Piece& P, int A) {              // how many edges leave a set of vertices with exactly the ports in A? (3 = more than two)
    int kind[30] = {}, flow[30][30] = {};
    for (int i = 0; i < P.k; i++) kind[P.port[i]] |= A >> i & 1 ? 1 : 2;
    for (int v = 0; v < P.n; v++) if (kind[v] == 3) return 3;
    for (int value = 0; value < 3; value++) {
        int from[30], end = -1;
        vector<int> list;
        for (int v = 0; v < P.n; v++) { from[v] = -1; if (kind[v] == 1) { from[v] = v; list.push_back(v); } }
        for (size_t h = 0; h < list.size() && end < 0; h++) for (int w : P.near[list[h]]) if (from[w] < 0 && flow[list[h]][w] < 1) {
            from[w] = list[h];
            list.push_back(w);
            if (kind[w] == 2) { end = w; break; }
        }
        if (end < 0) return value;
        for (int w = end; from[w] != w; w = from[w]) { flow[from[w]][w]++; flow[w][from[w]]--; }
    }
    return 3;
}

void behaviour(Piece& P) {
    PathSystems all(P);
    for (int A = 0; A < 1 << P.k; A++) if (bits(A) >= 2 && bits(A) <= P.k - 2) {
        const int c = smallestCut(P, A);
        if (c == 0) fail("a piece is not connected");
        for (int d = c; d <= 2; d++) P.b.claim[d - 1] |= 1ull << A;
    }
}

struct Reader {                                       // reads a line character by character
    const string& s;
    size_t at = 0;
    int row;
    Reader(const string& s, int row) : s(s), row(row) {}
    void bad() { fail("line " + to_string(row) + " of the list has the wrong form"); }
    void skipText(const char* t) { for (; *t; t++) if (at >= s.size() || s[at++] != *t) bad(); }
    bool next(char c) const { return at < s.size() && s[at] == c; }
    int value(int least, int most) {
        const size_t start = at;
        int r = 0;
        while (at < s.size() && s[at] >= '0' && s[at] <= '9' && at < start + 3) r = 10 * r + s[at++] - '0';
        if (at == start || r < least || r > most || (s[start] == '0' && at > start + 1)) bad();
        return r;
    }
};

Piece parse(const string& line, int row, int W) {     // k n | u-v u-v ... | p1 ... pk
    Reader in(line, row);
    Piece P;
    P.k = in.value(4, W);
    in.skipText(" ");
    P.n = in.value(2, 30);
    in.skipText(" |");
    while (in.skipText(" "), !in.next('|')) {
        const int u = in.value(0, P.n - 1);
        in.skipText("-");
        const int v = in.value(0, P.n - 1);
        if (u == v || count(P.near[u].begin(), P.near[u].end(), v)) in.bad();
        P.near[u].push_back(v);
        P.near[v].push_back(u);
    }
    in.skipText("|");
    for (int i = 0; i < P.k; i++) { in.skipText(" "); P.port[i] = in.value(0, P.n - 1); P.portsAt[P.port[i]]++; }
    if (in.at != line.size()) in.bad();
    for (int v = 0; v < P.n; v++) if (P.near[v].size() + P.portsAt[v] != 3) fail("line " + to_string(row) + ": a vertex does not have degree 3");
    vector<int> list{0};
    vector<char> seen(P.n);
    seen[0] = 1;
    for (size_t h = 0; h < list.size(); h++) for (int w : P.near[list[h]]) if (!seen[w]) { seen[w] = 1; list.push_back(w); }
    if ((int)list.size() != P.n) fail("line " + to_string(row) + ": the graph is not connected");
    return P;
}

vector<Behaviour> member[7];                          // member[k]: the behaviours of the pieces with k ports in the list; member[3] = {K1}
int W;

// ------------------------------------------------------------------------------------------------------- joining words
// The ports 0..j-1 of s and t are joined.  Result: the number of the new word (first the other ports of s, then those of t), or -1.
int joinWords(const Word& s, const Word& t, int j) {
    const Word* side[2] = {&s, &t};
    int used = 0, passed = 0;
    for (int i = 0; i < j; i++) {
        if ((s.mate[i] >= 0) != (t.mate[i] >= 0)) return -1;
        if (s.mate[i] >= 0) used |= 1 << i;
        else if (!((s.ones | t.ones) >> i & 1)) return -1;
    }
    Word r{s.k + t.k - 2 * j, {-1, -1, -1, -1, -1, -1}, s.ones >> j | t.ones >> j << (s.k - j)};
    auto place = [&](int z, int port) { return z ? port + s.k - 2 * j : port - j; };
    bool path = false;
    for (int z = 0; z < 2; z++) for (int i = j; i < side[z]->k; i++) if (side[z]->mate[i] >= 0) {     // follow the path that begins here
        int here = z, port = side[z]->mate[i];
        while (port < j) { passed |= 1 << port; here ^= 1; port = side[here]->mate[port]; }
        r.mate[place(z, i)] = place(here, port);
        path = true;
    }
    if (passed != used || !path) return -1;           // passed != used: there is a closed cycle
    return find(r);
}
bool fits(const Word& s, const Word& t) {             // all ports are joined
    int used = 0;
    for (int i = 0; i < s.k; i++) {
        if ((s.mate[i] >= 0) != (t.mate[i] >= 0) || (s.mate[i] < 0 && !((s.ones | t.ones) >> i & 1))) return false;
        used += s.mate[i] >= 0;
    }
    int start = 0, port, length = 0;
    while (start < s.k && s.mate[start] < 0) start++;
    if (start == s.k) return false;
    port = start;
    do { port = t.mate[s.mate[port]]; length += 2; } while (port != start);
    return length == used;
}

struct Claim { int set, cost; };
vector<Claim> claims(const Behaviour& b, int k, bool trivial) {
    vector<Claim> r;
    if (trivial) { r.push_back({0, 0}); r.push_back({(1 << k) - 1, 0}); }
    for (int c = 0; c < 2; c++) for (u64 x = b.claim[c]; x; x &= x - 1) r.push_back({lowest(x), c + 1});
    return r;
}

// ------------------------------------------------------------- does a set of words and claims contain a piece of the list?
struct Covers {
    int k;
    vector<vector<Behaviour>> images;                 // images[y]: piece y in all numberings; made when it is needed
    vector<Renumber> all;
    vector<pair<long, int>> order;                    // (- number of successes, piece)
    vector<pair<Behaviour, long>> recent;
    long searches = 0;
    explicit Covers(int k) : k(k), images(member[k].size()), all(numberings(k, k, true)) {
        for (size_t y = 0; y < images.size(); y++) order.push_back({0, (int)y});
        sort(order.begin(), order.end(), [&](auto& p, auto& q) { return size(member[k][p.second]) < size(member[k][q.second]); });
    }
    static int size(const Behaviour& b) { int n = 0; for (u64 x : b.word) n += bits(x); return n + 8 * bits(b.claim[1]); }
    static bool inside(const Behaviour& small, const u64* word, const u64* claim) {
        if (small.claim[0] & ~claim[0] || small.claim[1] & ~claim[1]) return false;
        for (int h = 0; h < 7; h++) if (small.word[h] & ~word[h]) return false;
        return true;
    }
    const Behaviour* search(const u64* word, const u64* claim) {          // a piece in some numbering, or nullptr
        for (size_t i = 0; i < recent.size(); i++) if (inside(recent[i].first, word, claim)) {
            if (i) swap(recent[i], recent[i / 2]);
            return &recent[i / 2].first;
        }
        searches++;
        for (size_t i = 0; i < order.size(); i++) {
            vector<Behaviour>& list = images[order[i].second];
            if (list.empty()) {
                for (const Renumber& r : all) list.push_back(r(member[k][order[i].second]));
                sort(list.begin(), list.end());
                list.erase(unique(list.begin(), list.end()), list.end());
            }
            for (const Behaviour& b : list) if (inside(b, word, claim)) {
                order[i].first--;
                while (i > 0 && order[i].first < order[i - 1].first) { swap(order[i], order[i - 1]); i--; }
                if (recent.size() < 256) recent.push_back({b, 0}); else recent[192 + searches % 64] = {b, 0};
                return &b;
            }
        }
        return nullptr;
    }
};
map<int, Covers> covers;

// ------------------------------------------------------------------------------------------------------- (a) the joins
struct Numbers { long joins = 0, excluded = 0, closings = 0, closingsExcluded = 0, failures = 0; } total;

struct Change { int byte, value; };
struct Node { int firstChange, lastChange, next, depth; };
struct Group { int root, end; Behaviour common; };    // all N with the same claims; the nodes root..end-1 in the order "parent before children"

struct Forest {                                       // the pieces N of a join in all numberings of their ports, as described above
    vector<Behaviour> entry;
    vector<Node> nodes;
    vector<Change> changes;
    vector<Group> groups;
    int maxDepth = 0;
    void build(int l, int r, const Behaviour& parent, int depth) {
        Behaviour common = entry[l];
        bool equal = true;
        for (int i = l + 1; i < r; i++) for (int h = 0; h < 7; h++) { equal &= entry[i].word[h] == entry[l].word[h]; common.word[h] &= entry[i].word[h]; }
        const int id = nodes.size();
        nodes.push_back({(int)changes.size(), 0, 0, depth});
        maxDepth = max(maxDepth, depth);
        for (int B = 0; B < 56; B++) {
            const int now = common.word[B >> 3] >> 8 * (B & 7) & 255, before = parent.word[B >> 3] >> 8 * (B & 7) & 255;
            if (now != before) changes.push_back({B, now});
        }
        nodes[id].lastChange = changes.size();
        if (!equal) {                                 // divide: with or without the word that belongs to about one half of the entries
            int number[448] = {}, best = -1, value = 0;
            for (int i = l; i < r; i++) for (int h = 0; h < 7; h++) for (u64 x = entry[i].word[h] & ~common.word[h]; x; x &= x - 1) number[64 * h + lowest(x)]++;
            for (int w = 0; w < 448; w++) if (min(number[w], r - l - number[w]) > value) { value = min(number[w], r - l - number[w]); best = w; }
            const int m = partition(entry.begin() + l, entry.begin() + r, [&](const Behaviour& b) { return b.has(best); }) - entry.begin();
            if (m == l || m == r) fail("division of a group");
            build(l, m, common, depth + 1);
            build(m, r, common, depth + 1);
        }
        nodes[id].next = nodes.size();
    }
    explicit Forest(vector<Behaviour> list) : entry(std::move(list)) {
        auto claimsFirst = [](const Behaviour& p, const Behaviour& q) { return make_pair(p.claim[0], p.claim[1]) < make_pair(q.claim[0], q.claim[1]); };
        sort(entry.begin(), entry.end(), claimsFirst);
        for (size_t l = 0, r; l < entry.size(); l = r) {
            for (r = l; r < entry.size() && !claimsFirst(entry[l], entry[r]); r++) {}
            groups.push_back({(int)nodes.size(), 0, entry[l]});
            build(l, r, Behaviour(), 0);
            groups.back().end = nodes.size();
        }
    }
};

// What the claims of M and N give: is the join excluded, and which claims does it have?
struct Outcome { bool excluded; u64 claim[2]; int kind; };
Outcome joinClaims(const vector<Claim>& m, const vector<Claim>& n, int a, int b, int j) {
    Outcome r{false, {0, 0}, 0};
    const int k = a + b - 2 * j;
    for (const Claim& p : m) for (const Claim& q : n) {
        const int cost = p.cost + q.cost + bits((p.set ^ q.set) & ((1 << j) - 1)), set = p.set >> j | q.set >> j << (a - j);
        if (p.set && q.set && cost + bits(set) <= 3) r.excluded = true;
        if (bits(set) >= 2 && bits(set) <= k - 2) for (int c = max(cost, 1); c <= 2; c++) r.claim[c - 1] |= 1ull << set;
    }
    return r;
}

template <int LANES> struct Joiner {                  // LANES = number of 64-bit integers for a set of words of the result
    int a, b, j, k;
    vector<vector<pair<int, int>>> relation;          // relation[s] = all pairs (t, result of s and t)
    vector<Renumber> first, second;
    struct Row { u64 v[LANES]; };
    vector<Row> table, stack;
    map<pair<u64, u64>, int> kinds;                   // the different sets of claims of joins
    vector<vector<Behaviour>> good;                   // good[kind]: pieces that were found in joins with these claims
    Joiner(int a, int b, int j) : a(a), b(b), j(j), k(a + b - 2 * j), relation(alphabet[a].size()), first(numberings(a, j, true)), second(numberings(b, j, false)), table(56 * 256), stack(500) {
        for (size_t s = 0; s < alphabet[a].size(); s++) for (size_t t = 0; t < alphabet[b].size(); t++) {
            const int r = joinWords(alphabet[a][s], alphabet[b][t], j);
            if (r >= 0) relation[s].push_back({(int)t, r});
        }
    }
    static bool inside(const Behaviour& small, const Row& big) { for (int h = 0; h < LANES; h++) if (small.word[h] & ~big.v[h]) return false; return true; }

    void run(int from, int to) {                      // all M with from <= number < to; all N, or the N with number <= number of M if a = b
        Covers& cover = covers.try_emplace(k, k).first->second;
        const int last = a == b ? to : member[b].size();
        vector<Behaviour> list;
        vector<vector<Behaviour>> own(last);
        for (int y = 0; y < last; y++) for (const Renumber& r : second) { own[y].push_back(r(member[b][y])); list.push_back(own[y].back()); }
        const Forest F(list);
        map<pair<u64, u64>, int> groupOf;
        for (size_t g = 0; g < F.groups.size(); g++) groupOf[{F.groups[g].common.claim[0], F.groups[g].common.claim[1]}] = g;
        vector<vector<Claim>> groupClaims;
        for (const Group& g : F.groups) groupClaims.push_back(claims(g.common, b, true));
        vector<long> weight(F.groups.size());         // how many N with number <= number of M belong to the group
        long sum = 0;
        auto include = [&](int y) { for (const Behaviour& e : own[y]) { weight[groupOf.at({e.claim[0], e.claim[1]})]++; sum++; } };
        for (int y = 0; y < (a == b ? from : last); y++) include(y);
        map<pair<u64, u64>, vector<Outcome>> known;
        if (F.maxDepth + 1 > (int)stack.size()) fail("too many levels");
        const int bytes = (alphabet[b].size() + 7) / 8;

        for (int x = from; x < to; x++) {
            if (a == b) include(x);
            map<Behaviour, int> images;               // the different behaviours of M in all numberings, with their multiplicities
            for (const Renumber& r : first) images[r(member[a][x])]++;
            for (const auto& [M, times] : images) {
                auto it = known.find({M.claim[0], M.claim[1]});
                if (it == known.end()) {
                    it = known.insert({{M.claim[0], M.claim[1]}, {}}).first;
                    const auto m = claims(M, a, true);
                    for (const auto& n : groupClaims) {
                        Outcome o = joinClaims(m, n, a, b, j);
                        o.kind = kinds.insert({{o.claim[0], o.claim[1]}, (int)kinds.size()}).first->second;
                        it->second.push_back(o);
                    }
                    good.resize(kinds.size());
                }
                makeTable(M, bytes);
                total.joins += times * sum;
                for (size_t g = 0; g < F.groups.size(); g++) {
                    const Outcome& o = it->second[g];
                    if (o.excluded) { total.excluded += times * weight[g]; continue; }
                    testGroup(F, F.groups[g], o, cover, x);
                }
            }
        }
    }
    void makeTable(const Behaviour& M, int bytes) {   // table[256 B + v]: all results of M with the words of N whose numbers are given by byte B = v
        static Row row[448];
        memset(row, 0, sizeof row);
        for (int h = 0; h < 7; h++) for (u64 x = M.word[h]; x; x &= x - 1) for (auto [t, r] : relation[64 * h + lowest(x)]) row[t].v[r >> 6] |= 1ull << (r & 63);
        for (int B = 0; B < bytes; B++) for (int v = 1; v < 256; v++) for (int h = 0; h < LANES; h++)
            table[256 * B + v].v[h] = table[256 * B + (v & (v - 1))].v[h] | row[8 * B + lowest(v)].v[h];
    }
    void testGroup(const Forest& F, const Group& group, const Outcome& o, Covers& cover, int x) {
        vector<Behaviour>& likely = good[o.kind];
        for (int i = group.root; i < group.end;) {
            const Node& node = F.nodes[i];
            Row R{};
            if (node.depth) R = stack[node.depth - 1];
            for (int c = node.firstChange; c < node.lastChange; c++) {
                const Row& add = table[256 * F.changes[c].byte + F.changes[c].value];
                for (int h = 0; h < LANES; h++) R.v[h] |= add.v[h];
            }
            stack[node.depth] = R;
            const bool single = node.next == i + 1;
            const size_t limit = single ? likely.size() : min<size_t>(likely.size(), 6);
            bool found = false;
            for (size_t h = 0; h < limit && !found; h++) if (inside(likely[h], R)) {
                found = true;
                if (h) swap(likely[h], likely[h / 2]);
            }
            if (!found && single) {
                u64 word[7] = {};
                copy(R.v, R.v + LANES, word);
                const Behaviour* contained = cover.search(word, o.claim);
                if (!contained) {
                    if (++total.failures <= 5) printf("a join of piece %d with %d ports and a piece with %d ports along %d ports contains no piece of the list\n", x + 1, a, b, j);
                } else if (likely.size() < 40) likely.push_back(*contained);
                else likely[20 + cover.searches % 20] = *contained;
            }
            i = found || single ? node.next : i + 1;
        }
    }
};

// ---------------------------------------------------------------------------------------------------- (b) the closings
void checkK2() {
    Piece K2 = parse("4 2 | 0-1 | 0 0 1 1", 0, 4);
    behaviour(K2);
    const auto own = claims(K2.b, 4, false);
    for (const Behaviour& N : member[4]) for (const Renumber& r : numberings(4, 4, true)) {
        const Behaviour b = r(N);
        bool good = false, excluded = false;
        for (size_t s = 0; s < alphabet[4].size(); s++) for (size_t t = 0; t < alphabet[4].size(); t++)
            if (K2.b.has(s) && b.has(t) && fits(alphabet[4][s], alphabet[4][t])) good = true;
        for (const Claim& p : own) for (const Claim& q : claims(b, 4, false)) if (p.cost + q.cost + bits(p.set ^ q.set) <= 3) excluded = true;
        total.closings++;
        total.closingsExcluded += excluded;
        if (!good && !excluded && ++total.failures <= 5) printf("a closing with K2 has no words that fit\n");
    }
}

// ---------------------------------------------------------------------------------------------------------------- main
bool wrong = false;
void show(const char* name, long value, long expected = -1) {
    printf("%-42s%14ld\n", name, value);
    if (expected >= 0 && value != expected) { printf("  but the note states %ld\n", expected); wrong = true; }
}

int main(int argc, char** argv) {
    const bool any = argc == 4 && !strcmp(argv[3], "any");
    if (argc != 3 && !any) fail("usage: check_groups list W [any]");
    W = atoi(argv[2]);
    if (W < 4 || W > 6 || strlen(argv[2]) != 1) fail("W must be 4, 5 or 6");
    for (int k = 3; k <= W; k++) {
        numberOf[k].assign(1 << 3 * k, -1);
        Word w{k, {-1, -1, -1, -1, -1, -1}, 0};
        enumerate(w, 0, 0);
    }
    Piece K1;
    K1.k = 3; K1.n = 1; K1.portsAt[0] = 3;
    behaviour(K1);
    member[3].push_back(K1.b);
    ifstream file(argv[1], ios::binary);
    if (!file) fail("the list cannot be read");
    const string text((istreambuf_iterator<char>(file)), istreambuf_iterator<char>());
    long nwords = 0, nclaims = 0;
    int row = 0, most = 0;
    for (size_t at = 0; at < text.size();) {
        const size_t end = text.find('\n', at);
        if (end == string::npos) fail("the last line of the list is not complete");
        Piece P = parse(text.substr(at, end - at), ++row, W);
        behaviour(P);
        for (u64 x : P.b.word) nwords += bits(x);
        nclaims += bits(P.b.claim[1]);
        most = max(most, P.n);
        member[P.k].push_back(P.b);
        at = end + 1;
    }
    // the numbers stated in Section 13 of the note
    const long note[3][10] = {{4, 0, 0, 10, 94, 8, 729, 112, 96, 32},
                              {4, 25, 0, 17, 2394, 90, 209277, 12180, 96, 32},
                              {4, 27, 3697, 30, 1488278, 10942, 37043260132, 187114870, 96, 32}};
    auto stated = [&](int i) { return any ? -1 : note[W - 4][i]; };
    printf("W = %d\n", W);
    show("pieces with 4 ports", member[4].size(), stated(0));
    show("pieces with 5 ports", member[5].size(), stated(1));
    show("pieces with 6 ports", member[6].size(), stated(2));
    show("largest number of vertices", most, stated(3));
    show("words of all pieces", nwords, stated(4));
    show("claims of all pieces", nclaims, stated(5));
    if (wrong) fail("this is not the list of the note");
    fflush(stdout);

    for (int a = 3; a <= W; a++) for (int b = a; b <= W; b++) for (int j = 1; j < a; j++) {
        const int k = a + b - 2 * j, n = member[a].size();
        if (k < 4 || k > W || a + b + k > 2 * W + 4 || !n || member[b].empty()) continue;
        const int step = a == 6 ? 250 : n;            // the pieces M are divided into blocks
        for (int from = 0; from < n; from += step) {
            if (k == 4) { Joiner<1> J(a, b, j); J.run(from, min(n, from + step)); }
            if (k == 5) { Joiner<2> J(a, b, j); J.run(from, min(n, from + step)); }
            if (k == 6) { Joiner<7> J(a, b, j); J.run(from, min(n, from + step)); }
        }
    }
    checkK2();
    show("joins", total.joins, stated(6));
    show("  excluded", total.excluded, stated(7));
    show("closings with K2", total.closings, stated(8));
    show("  excluded", total.closingsExcluded, stated(9));
    show("failures", total.failures, 0);
    printf(wrong ? "FAIL\n" : "PASS\n");
    return wrong ? 1 : 0;
}
