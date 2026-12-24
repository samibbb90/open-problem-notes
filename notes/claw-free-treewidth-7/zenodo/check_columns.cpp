// Complete check of the finite statement (F_W), W = 4, 5 or 6, in Section 10 of the note "The Matthews-Sumner conjecture for graphs of
// treewidth at most seven".  The program reads only explicit graphs and recomputes everything from the definitions in that section:
//   piece       a connected graph with k ports; every vertex has degree 3 if its ports are counted
//   word        one character per port: equal letters are the two ends of a path, 1 = unused port at a vertex on a path,
//               0 = unused port, nothing is promised
//   claim (A,c) some set of vertices has exactly the ports in A, and at most c edges of the piece leave it.  The claims with A empty or
//               A = all ports and c = 0 are trivial; the others have 2 <= |A| <= k-2 and c = 1 or 2, and only these are compared.
// What is checked (K1 is the piece with one vertex and three ports, K2 the piece with two adjacent vertices and four ports):
//   (a) for all unordered pairs M, N of pieces in the list or equal to K1 (M = N included), with a and b ports, all j with
//       1 <= j < min(a,b), 4 <= k = a+b-2j <= W and a+b+k <= 2W+4, and all bijections between j ports of M and j ports of N:
//       the join is excluded, or it contains a piece of the list
//   (b) for all M in the list with four ports and all 24 bijections with the ports of K2: the closing is excluded, or there are words that fit
// Method for (a): for fixed M and fixed matched ports, 4096 numbered pieces N are treated at the same time.  For every word (claim) of N a
// row of 4096 bits tells which N have it.  A word r of the join is present if N has at least one of the words that give r together with a
// word of M, so its row is a union of rows; the same holds for claims and for "excluded".  Joins with six ports are treated one by one.
//
// compile:  c++ -O3 -std=c++17 check_columns.cpp -o check_columns
// usage:    ./check_columns pieces_w6_short.txt 6      complete check for W = 6 (100 seconds on one core, 0.7 GB)
//           ./check_columns list W any                 the same for any other list; the numbers of the note are not used
// The last line is PASS (exit status 0) or FAIL (exit status 1).
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
using std::string;
using std::vector;
typedef unsigned long long u64;
typedef std::bitset<448> Set;                           // a set of words; there are at most 435
const int LANES = 64, BLOCK = 64 * LANES;               // 4096 numbered pieces in a block
const int NONE = 9;                                     // "no claim with c <= 2"

[[noreturn]] static void fail(const string &message) { printf("%s\nFAIL\n", message.c_str()); exit(1); }
static int ones(u64 x) { return __builtin_popcountll(x); }
static bool letter(char c) { return c >= 'a'; }

// ---------------------------------------------------------------------------------------------------------------- words
static vector<string> words[7];
static std::unordered_map<string, int> numberOf[7];

static string tidy(const string &s) {                   // rename the letters in the order of their appearance
  std::map<char, char> name;
  string r;
  for (char c : s) { if (letter(c) && !name.count(c)) name[c] = char('a' + name.size()); r += letter(c) ? name[c] : c; }
  return r;
}
static void makeWords(int k) {                          // all strings over 0, 1, a, b, c that can be words
  long total = 1;
  for (int i = 0; i < k; i++) total *= 5;
  for (long z = 0; z < total; z++) {
    string s;
    for (long i = 0, y = z; i < k; i++, y /= 5) s += "01abc"[y % 5];
    bool good = tidy(s) == s, path = false;
    for (char c : {'a', 'b', 'c'}) { const long n = std::count(s.begin(), s.end(), c); good &= n == 0 || n == 2; path |= n > 0; }
    if (!good || (!path && s != "000")) continue;       // only the single vertex K1 has a word without letters
    numberOf[k][s] = words[k].size();
    words[k].push_back(s);
  }
}
static int find(const string &s) {
  const auto it = numberOf[s.size()].find(tidy(s));
  if (it == numberOf[s.size()].end()) fail("unknown word " + s);
  return it->second;
}
// Match the characters x and y of two joined ports in the words s and t, whose paths have different names.
// Result: 0 = impossible, 1 = done, 2 = the two ends of one path are joined, so a closed cycle arises.
static int match(string &s, string &t, char x, char y) {
  if (letter(x) != letter(y) || (x == '0' && y == '0')) return 0;
  if (!letter(x)) return 1;
  if (x == y) return 2;
  for (string *z : {&s, &t}) for (char &c : *z) if (c == y) c = x;
  return 1;
}
static int joinWords(string s, string t, int j) {       // the ports 0..j-1 are joined; the result has the other ports of s, then those of t
  for (char &c : t) if (letter(c)) c += 8;
  for (int i = 0; i < j; i++) if (match(s, t, s[i], t[i]) != 1) return -1;
  const string r = s.substr(j) + t.substr(j);
  return std::any_of(r.begin(), r.end(), letter) ? find(r) : -1;
}
static bool fit(string s, string t) {                   // all ports are joined, and exactly one closed cycle arises
  int cycles = 0;
  for (char &c : t) if (letter(c)) c += 8;
  for (size_t i = 0; i < s.size(); i++) { const int m = match(s, t, s[i], t[i]); if (!m) return false; cycles += m == 2; }
  return cycles == 1;
}

// --------------------------------------------------------------------------------------------------------------- pieces
struct Piece {
  int k = 0, n = 0;
  vector<std::pair<int, int>> edge;
  vector<int> port;
  Set has;                                              // the words
  std::array<signed char, 64> cost;                     // cost[A] = the least c for which (A,c) is a claim; 0 only for the trivial claims
};
static vector<Piece> list[7];                           // list[k]: the pieces with k ports; list[3] = {K1}

static vector<vector<int>> edgesAt(const Piece &P) {    // the edges and ports at each vertex; port i has the number m+i
  vector<vector<int>> at(P.n);
  const int m = P.edge.size();
  for (int i = 0; i < m; i++) { at[P.edge[i].first].push_back(i); at[P.edge[i].second].push_back(i); }
  for (int i = 0; i < P.k; i++) at[P.port[i]].push_back(m + i);
  return at;
}

// Every vertex is off all paths, or it is on a path and exactly one of its three edges (ports included) is not used by this path.
struct PathSystems {
  Piece &P;
  const int m;
  vector<vector<int>> at;
  vector<int> order, on, use;                           // on[v], use[e]: -1 = not decided
  explicit PathSystems(Piece &P) : P(P), m(P.edge.size()), at(edgesAt(P)), order{0}, on(P.n, -1), use(P.edge.size() + P.k, -1) {
    vector<char> seen(P.n);
    seen[0] = 1;
    for (size_t h = 0; h < order.size(); h++) for (int e : at[order[h]]) if (e < m && !seen[other(e, order[h])]) {
      seen[other(e, order[h])] = 1;
      order.push_back(other(e, order[h]));
    }
    if ((int)order.size() != P.n) fail("a piece is not connected");
    decide(0);
  }
  int other(int e, int v) const { return P.edge[e].first + P.edge[e].second - v; }
  void decide(int step) {
    if (step == P.n) { record(); return; }
    const int v = order[step];
    for (int unused = 0; unused < 4; unused++) {        // 3 = v is off all paths
      bool good = true;
      for (int i = 0; i < 3; i++) {
        const int e = at[v][i], want = unused < 3 && i != unused;
        if (use[e] >= 0 && use[e] != want) good = false;
        if (unused == 3 && e < m && on[other(e, v)] == 0) good = false;       // an edge without an end on a path
      }
      if (!good) continue;
      const int before[3] = {use[at[v][0]], use[at[v][1]], use[at[v][2]]};
      for (int i = 0; i < 3; i++) use[at[v][i]] = unused < 3 && i != unused;
      on[v] = unused < 3;
      decide(step + 1);
      on[v] = -1;
      for (int i = 0; i < 3; i++) use[at[v][i]] = before[i];
    }
  }
  void record() {
    string s(P.k, '0');
    char next = 'a';
    int visited = 0;
    for (int i = 0; i < P.k; i++) if (use[m + i] == 1 && s[i] == '0') {        // follow the path that begins at port i
      int e = m + i, v = P.port[i];
      s[i] = next;
      while (true) {
        visited++;
        for (int f : at[v]) if (f != e && use[f] == 1) { e = f; break; }
        if (e >= m) break;
        v = other(e, v);
      }
      s[e - m] = next++;
    }
    if (visited != std::count(on.begin(), on.end(), 1)) return;                // there is also a closed cycle
    if (next == 'a' && P.n > 1) return;
    vector<int> free;
    for (int i = 0; i < P.k; i++) if (use[m + i] == 0 && on[P.port[i]] == 1) free.push_back(i);
    for (int x = 0; x < 1 << free.size(); x++) {
      string t = s;
      for (size_t i = 0; i < free.size(); i++) if (x >> i & 1) t[free[i]] = '1';
      P.has.set(find(t));
    }
  }
};

// The sets X of vertices with one or two leaving edges are unions of components of the graph without these edges.
static void findClaims(Piece &P) {
  const int m = P.edge.size(), full = (1 << P.k) - 1;
  P.cost.fill(NONE);
  P.cost[0] = P.cost[full] = 0;
  for (int e = 0; e < m; e++) for (int f = e; f < m; f++) {                    // e = f: only one edge
    vector<int> part(P.n);
    std::iota(part.begin(), part.end(), 0);
    std::function<int(int)> root = [&](int v) { return part[v] == v ? v : part[v] = root(part[v]); };
    for (int i = 0; i < m; i++) if (i != e && i != f) part[root(P.edge[i].first)] = root(P.edge[i].second);
    vector<int> roots;
    for (int v = 0; v < P.n; v++) if (root(v) == v) roots.push_back(v);
    for (int x = 1; x + 1 < 1 << roots.size(); x++) {
      auto inside = [&](int v) { return x >> (std::find(roots.begin(), roots.end(), root(v)) - roots.begin()) & 1; };
      int A = 0, c = 0;
      for (int i = 0; i < P.k; i++) if (inside(P.port[i])) A |= 1 << i;
      for (int i = 0; i < m; i++) c += inside(P.edge[i].first) != inside(P.edge[i].second);
      if (ones(A) >= 2 && ones(A) <= P.k - 2) P.cost[A] = std::min<int>(P.cost[A], c);
    }
  }
}

static Piece readPiece(const string &line, int row, int W) {                   // k n | u-v u-v ... | p1 ... pk
  const string where = "line " + std::to_string(row) + " of the list: ";
  Piece P;
  std::istringstream in(line);
  string item;
  if (!(in >> P.k >> P.n >> item) || item != "|" || P.k < 4 || P.k > W || P.n < 2 || P.n > 30) fail(where + "wrong format");
  std::ostringstream copy;
  copy << P.k << ' ' << P.n << " |";
  std::set<std::pair<int, int>> used;
  while (in >> item && item != "|") {
    int u = -1, v = -1;
    if (sscanf(item.c_str(), "%d-%d", &u, &v) != 2 || u < 0 || v < 0 || u >= P.n || v >= P.n || u == v) fail(where + "wrong edge");
    if (!used.insert({std::min(u, v), std::max(u, v)}).second) fail(where + "an edge occurs twice");
    P.edge.push_back({u, v});
    copy << ' ' << u << '-' << v;
  }
  copy << " |";
  for (int p; in >> p;) { if (p < 0 || p >= P.n) fail(where + "wrong port"); P.port.push_back(p); copy << ' ' << p; }
  if (copy.str() != line || (int)P.port.size() != P.k) fail(where + "wrong format");           // spelled exactly as in the note
  for (const auto &x : edgesAt(P)) if (x.size() != 3) fail(where + "a vertex does not have degree 3");
  return P;
}

// ------------------------------------------------------------------------------------- pieces with renumbered ports
struct View { int piece; Set has; std::array<signed char, 64> cost; };

static View renumber(const Piece &P, int piece, const vector<int> &order) {    // port order[i] gets the number i
  static std::map<vector<int>, vector<int>> images;
  vector<int> &image = images[order];
  if (image.empty()) for (const string &w : words[P.k]) { string s; for (int i : order) s += w[i]; image.push_back(find(s)); }
  View V;
  V.piece = piece;
  for (size_t w = 0; w < image.size(); w++) if (P.has[w]) V.has.set(image[w]);
  V.cost.fill(NONE);
  for (int A = 0; A < 1 << P.k; A++) { int B = 0; for (int i = 0; i < P.k; i++) if (A >> i & 1) B |= 1 << order[i]; V.cost[A] = P.cost[B]; }
  return V;
}
// All numberings in which j ports come first and the others follow in increasing order; the j ports in increasing order or in all orders.
static vector<vector<int>> numberings(int k, int j, bool allOrders) {
  vector<vector<int>> r;
  vector<int> p(k);
  std::iota(p.begin(), p.end(), 0);
  do if (std::is_sorted(p.begin() + j, p.end()) && (allOrders || std::is_sorted(p.begin(), p.begin() + j))) r.push_back(p);
  while (std::next_permutation(p.begin(), p.end()));
  return r;
}
static vector<View> views(int k, int j, bool allOrders) {
  vector<View> r;
  const auto all = numberings(k, j, allOrders);
  for (size_t y = 0; y < list[k].size(); y++) for (const auto &order : all) r.push_back(renumber(list[k][y], y, order));
  return r;
}

// Rows of bits: for every word w (feature w) and every claim (A,c), c = 0, 1, 2 (feature words + 3 A + c), the views that have it.
struct Rows {
  int k, features;
  size_t views, blocks;
  vector<u64> bits;                                     // bits[(block * features + feature) * LANES ...]
  vector<long> often;                                   // the number of views that have the feature
  Rows(int k, size_t views) : k(k), features(words[k].size() + (3 << k)), views(views), blocks((views + BLOCK - 1) / BLOCK), bits(blocks * features * LANES), often(features) {}
  int claim(int A, int c) const { return words[k].size() + 3 * A + c; }
  void add(size_t i, const View &V) {
    u64 *base = &bits[i / BLOCK * features * LANES];
    auto put = [&](int f) { base[(size_t)f * LANES + i % BLOCK / 64] |= 1ull << i % 64; often[f]++; };
    for (size_t w = 0; w < words[k].size(); w++) if (V.has[w]) put(w);
    for (int A = 0; A < 1 << k; A++) for (int c = 0; c <= 2; c++) if (V.cost[A] <= c) put(claim(A, c));
  }
  const u64 *row(size_t block, int f) const { return &bits[(block * features + f) * LANES]; }
};

// ------------------------------------------------------------------------------------- the pieces that a join may contain
static vector<View> targets[7];                         // k = 4, 5: the pieces of the list in all numberings, without repetitions
struct Search6 {                                        // k = 6: the same with repetitions, as rows
  vector<vector<int>> order;
  Rows rows;
  vector<View> recent;                                  // pieces that were found before; they are tried first
  long searches = 0;
  Search6() : order(numberings(6, 6, true)), rows(6, list[6].size() * order.size()) {
    for (size_t i = 0; i < rows.views; i++) rows.add(i, renumber(list[6][i / order.size()], i / order.size(), order[i % order.size()]));
  }
  static bool inside(const View &V, const View &join) {
    if ((V.has & ~join.has).any()) return false;
    for (int A = 1; A < 63; A++) if (V.cost[A] < join.cost[A]) return false;   // a missing claim
    return true;
  }
  bool contained(const View &join) {
    for (size_t i = 0; i < recent.size(); i++) if (inside(recent[i], join)) { std::swap(recent[i], recent[i / 2]); return true; }
    vector<int> missing;                                // the words and claims that the join does not have
    for (size_t w = 0; w < words[6].size(); w++) if (!join.has[w]) missing.push_back(w);
    for (int A = 1; A < 63; A++) for (int c = 1; c <= 2; c++) if (join.cost[A] > c) missing.push_back(rows.claim(A, c));
    std::sort(missing.begin(), missing.end(), [&](int f, int g) { return rows.often[f] > rows.often[g]; });
    for (size_t block = 0; block < rows.blocks; block++) {
      u64 left[LANES], any = 1;
      for (int h = 0; h < LANES; h++) { const long n = (long)rows.views - (long)(block * BLOCK + 64 * h); left[h] = n >= 64 ? ~0ull : n > 0 ? (1ull << n) - 1 : 0; }
      for (size_t i = 0; i < missing.size() && any; i++) {
        const u64 *r = rows.row(block, missing[i]);
        any = 0;
        for (int h = 0; h < LANES; h++) any |= left[h] &= ~r[h];
      }
      if (!any) continue;
      for (int h = 0; h < LANES; h++) if (left[h]) {
        const size_t i = block * BLOCK + 64 * h + __builtin_ctzll(left[h]);
        const View V = renumber(list[6][i / order.size()], i / order.size(), order[i % order.size()]);
        if (!inside(V, join)) fail("internal error in the search");
        if (recent.size() < 64) recent.push_back(V); else recent[32 + searches++ % 32] = V;
        return true;
      }
    }
    return false;
  }
};

// ----------------------------------------------------------------------------------------------------------- (a) joins
struct Count { long joins = 0, excluded = 0, failures = 0; } total;

// The features (B,c) of N such that a claim (A,c1) of M and the claim (B,c) of N give the claim (D,atMost) of the join, or exclude the join.
struct ClaimTable {
  vector<int> excluded;
  vector<vector<int>> gives;                            // gives[2 D + atMost - 1]
  ClaimTable(const View &M, const Rows &N, int a, int b, int j) : gives(2 << (a + b - 2 * j)) {
    const int k = a + b - 2 * j, inner = (1 << j) - 1;
    for (int A = 0; A < 1 << a; A++) if (M.cost[A] <= 2) for (int B = 0; B < 1 << b; B++) {
      const int fixed = M.cost[A] + ones((A ^ B) & inner), D = A >> j | B >> j << (a - j), size = ones(D);
      if (A && B && fixed + size <= 3) excluded.push_back(N.claim(B, std::min(2, 3 - fixed - size)));
      if (size >= 2 && size <= k - 2) for (int c = 1; c <= 2; c++) if (fixed <= c) gives[2 * D + c - 1].push_back(N.claim(B, c - fixed));
    }
  }
};

static void checkJoins(int a, int b, int j, Search6 *search) {
  const int k = a + b - 2 * j, results = words[k].size();
  const Count before = total;
  const vector<View> first = views(a, j, false), second = views(b, j, true);
  Rows N(b, second.size());
  for (size_t i = 0; i < second.size(); i++) N.add(i, second[i]);
  vector<vector<std::pair<int, int>>> partners(words[a].size());               // partners[v]: all (w, result of v and w)
  for (size_t v = 0; v < words[a].size(); v++) for (size_t w = 0; w < words[b].size(); w++) {
    const int r = joinWords(words[a][v], words[b][w], j);
    if (r >= 0) partners[v].push_back({(int)w, r});
  }
  vector<int> byFrequency(words[b].size());
  std::iota(byFrequency.begin(), byFrequency.end(), 0);
  std::sort(byFrequency.begin(), byFrequency.end(), [&](int v, int w) { return N.often[v] > N.often[w]; });
  vector<int> order(targets[k].size());                 // the targets; those with many successes come first
  std::iota(order.begin(), order.end(), 0);
  vector<long> success(order.size());
  vector<vector<int>> wordsOf, claimsOf;                // of the targets
  for (const View &V : targets[k]) {
    wordsOf.push_back({});
    claimsOf.push_back({});
    for (int r = 0; r < results; r++) if (V.has[r]) wordsOf.back().push_back(r);
    for (int D = 1; D < (1 << k) - 1; D++) if (V.cost[D] <= 2) claimsOf.back().push_back(2 * D + V.cost[D] - 1);
  }
  vector<u64> rowOf((size_t)results * LANES), claimRow((size_t)(2 << k) * LANES);
  for (size_t x = 0; x < first.size(); x++) {
    const View &M = first[x];
    const size_t from = a == b ? M.piece * (second.size() / list[b].size()) : 0;       // every unordered pair {M,N} only once
    vector<Set> need(results);                          // need[r]: the words of N that give r with some word of M
    for (size_t v = 0; v < words[a].size(); v++) if (M.has[v]) for (auto [w, r] : partners[v]) need[r].set(w);
    const ClaimTable claims(M, N, a, b, j);
    if (k == 6) {                                       // one join after the other
      for (size_t y = from; y < second.size(); y++) {
        total.joins++;
        const u64 *base = N.row(y / BLOCK, 0);
        auto has = [&](int f) { return base[(size_t)f * LANES + y % BLOCK / 64] >> y % 64 & 1; };
        if (std::any_of(claims.excluded.begin(), claims.excluded.end(), has)) { total.excluded++; continue; }
        View join;
        for (int r = 0; r < results; r++) if ((need[r] & second[y].has).any()) join.has.set(r);
        join.cost.fill(NONE);
        for (int D = 1; D < 63; D++) for (int c = 2; c >= 1; c--) if (std::any_of(claims.gives[2 * D + c - 1].begin(), claims.gives[2 * D + c - 1].end(), has)) join.cost[D] = c;
        if (!search->contained(join) && total.failures++ < 5) printf("a join contains no piece of the list: pieces %d and %d with %d and %d ports along %d ports\n", M.piece + 1, second[y].piece + 1, a, b, j);
      }
      continue;
    }
    vector<vector<int>> needed(results);
    for (int r = 0; r < results; r++) for (int w : byFrequency) if (need[r][w]) needed[r].push_back(w);
    for (size_t block = from / BLOCK; block < N.blocks; block++) {
      u64 open[LANES];                                  // the N for which nothing has been found yet
      for (int h = 0; h < LANES; h++) {
        open[h] = 0;
        const size_t start = block * BLOCK + 64 * h;
        if (start >= from && start + 64 <= second.size()) open[h] = ~0ull;
        else for (size_t y = std::max(start, from); y < std::min(start + 64, second.size()); y++) open[h] |= 1ull << y % 64;
        total.joins += ones(open[h]);
      }
      u64 out[LANES] = {};
      for (int f : claims.excluded) { const u64 *r = N.row(block, f); for (int h = 0; h < LANES; h++) out[h] |= r[h]; }
      for (int h = 0; h < LANES; h++) { total.excluded += ones(open[h] & out[h]); open[h] &= ~out[h]; }
      // union of rows; the bits outside "open" do not matter and are set to 1, so that we can stop when all bits are 1
      auto unite = [&](const vector<int> &rows, u64 *z) {
        for (int h = 0; h < LANES; h++) z[h] = ~open[h];
        for (int f : rows) {
          const u64 *r = N.row(block, f);
          u64 all = ~0ull;
          for (int h = 0; h < LANES; h++) all &= z[h] |= r[h];
          if (all == ~0ull) break;
        }
      };
      vector<char> haveRow(results), haveClaim(2 << k);
      bool finished = std::none_of(open, open + LANES, [](u64 z) { return z != 0; });
      for (size_t i = 0; i < order.size() && !finished; i++) {
        const int t = order[i];
        u64 good[LANES], any = 1;
        memcpy(good, open, sizeof good);
        auto restrict = [&](const u64 *z) { any = 0; for (int h = 0; h < LANES; h++) any |= good[h] &= z[h]; };
        for (int c : claimsOf[t]) {
          if (!haveClaim[c]) { unite(claims.gives[c], &claimRow[(size_t)c * LANES]); haveClaim[c] = 1; }
          restrict(&claimRow[(size_t)c * LANES]);
          if (!any) break;
        }
        for (size_t h = 0; h < wordsOf[t].size() && any; h++) {
          const int r = wordsOf[t][h];
          if (!haveRow[r]) { unite(needed[r], &rowOf[(size_t)r * LANES]); haveRow[r] = 1; }
          restrict(&rowOf[(size_t)r * LANES]);
        }
        if (!any) continue;
        finished = true;
        for (int h = 0; h < LANES; h++) { success[t] += ones(good[h]); open[h] &= ~good[h]; finished &= !open[h]; }
      }
      if (!finished) for (int h = 0; h < LANES; h++) for (u64 z = open[h]; z; z &= z - 1) {
        const size_t y = block * BLOCK + 64 * h + __builtin_ctzll(z);
        if (total.failures++ < 5) printf("a join contains no piece of the list: pieces %d and %d with %d and %d ports along %d ports\n", M.piece + 1, second[y].piece + 1, a, b, j);
      }
    }
    if (x % 64 == 63) std::sort(order.begin(), order.end(), [&](int s, int t) { return success[s] > success[t]; });
  }
  printf("  %d and %d ports, %d joined, %d left %*ld %14ld\n", a, b, j, k, 19, total.joins - before.joins, total.excluded - before.excluded);
  fflush(stdout);
}

// ---------------------------------------------------------------------------------------------------------------- main
static bool wrong = false;
static void show(const char *name, long value, long stated) {                  // stated < 0: no comparison
  printf("%-42s%14ld\n", name, value);
  if (stated >= 0 && value != stated) { printf("  but the note states %ld\n", stated); wrong = true; }
}

int main(int argc, char **argv) {
  const bool any = argc == 4 && !strcmp(argv[3], "any");
  if ((argc != 3 && !any) || strlen(argv[2]) != 1 || argv[2][0] < '4' || argv[2][0] > '6') fail("usage: check_columns list W [any], with W = 4, 5 or 6");
  const int W = argv[2][0] - '0';
  for (int k = 3; k <= W; k++) makeWords(k);
  Piece K1, K2;
  K1.k = 3; K1.n = 1; K1.port = {0, 0, 0};
  K2.k = 4; K2.n = 2; K2.port = {0, 0, 1, 1}; K2.edge = {{0, 1}};
  for (Piece *P : {&K1, &K2}) { PathSystems all(*P); findClaims(*P); }
  list[3].push_back(K1);
  std::ifstream file(argv[1], std::ios::binary);
  if (!file) fail("the list cannot be read");
  std::stringstream all;
  all << file.rdbuf();
  const string text = all.str();
  if (text.empty() || text.back() != '\n') fail("the last line of the list is not complete");
  long numberOfWords = 0, numberOfClaims = 0;
  int row = 0, largest = 0;
  for (size_t at = 0; at < text.size();) {
    const size_t end = text.find('\n', at);
    Piece P = readPiece(text.substr(at, end - at), ++row, W);
    PathSystems paths(P);
    findClaims(P);
    numberOfWords += P.has.count();
    for (int A = 1; A < (1 << P.k) - 1; A++) numberOfClaims += P.cost[A] <= 2;
    largest = std::max(largest, P.n);
    list[P.k].push_back(P);
    at = end + 1;
  }
  const long note[3][10] = {{4, 0, 0, 10, 94, 8, 729, 112, 96, 32},            // the numbers stated in Section 13 of the note
                            {4, 25, 0, 17, 2394, 90, 209277, 12180, 96, 32},
                            {4, 27, 3697, 30, 1488278, 10942, 37043260132, 187114870, 96, 32}};
  auto stated = [&](int i) { return any ? -1 : note[W - 4][i]; };
  printf("W = %d\n", W);
  show("pieces with 4 ports", list[4].size(), stated(0));
  show("pieces with 5 ports", list[5].size(), stated(1));
  show("pieces with 6 ports", list[6].size(), stated(2));
  show("largest number of vertices", largest, stated(3));
  show("words of all pieces", numberOfWords, stated(4));
  show("claims of all pieces", numberOfClaims, stated(5));
  if (wrong) fail("this is not the list of the note");
  fflush(stdout);

  for (int k = 4; k <= std::min(W, 5); k++) {
    std::set<std::pair<string, string>> seen;
    for (const View &V : views(k, k, true)) if (seen.insert({V.has.to_string(), string(V.cost.begin(), V.cost.end())}).second) targets[k].push_back(V);
  }
  Search6 *search = W == 6 ? new Search6 : nullptr;
  printf("joins of pieces with                                 number       excluded\n");
  for (int a = 3; a <= W; a++) for (int b = a; b <= W; b++) for (int j = 1; j < a; j++) {
    const int k = a + b - 2 * j;
    if (k >= 4 && k <= W && a + b + k <= 2 * W + 4 && !list[a].empty() && !list[b].empty()) checkJoins(a, b, j, search);
  }

  long closings = 0, closingsExcluded = 0;              // (b)
  for (const View &M : views(4, 4, true)) {
    bool excluded = false, good = false;
    for (int A = 1; A < 15; A++) for (int B = 1; B < 15; B++) excluded |= M.cost[A] + K2.cost[B] + ones(A ^ B) <= 3;
    for (size_t v = 0; v < words[4].size(); v++) for (size_t w = 0; w < words[4].size(); w++) good |= M.has[v] && K2.has[w] && fit(words[4][v], words[4][w]);
    closings++;
    closingsExcluded += excluded;
    if (!excluded && !good) { total.failures++; printf("a closing of piece %d with K2 has no words that fit\n", M.piece + 1); }
  }
  show("joins", total.joins, stated(6));
  show("  excluded", total.excluded, stated(7));
  show("closings with K2", closings, stated(8));
  show("  excluded", closingsExcluded, stated(9));
  show("failures", total.failures, 0);
  printf(wrong ? "FAIL\n" : "PASS\n");
  return wrong ? 1 : 0;
}
