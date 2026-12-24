#!/usr/bin/env ruby
# Independent exact verifier (Ruby; Integer and Rational arithmetic only in every
# predicate) for a covering of the unit sphere S^2 by N equal caps.
# Written by the record verifier from the definition alone, without reading the
# searcher's verifier.
#
# Definition used: for unit vectors p_1..p_N in R^3, the covering radius is
#     R* = max over x in S^2 of min_i angle(x, p_i)      (great-circle angle).
#
# Usage:
#   ruby verify_cover.rb POINTS N RECORD_DEG [--margin M_DEG] [--triangles FILE] [--own-posted V_DEG]
#     POINTS     one point per line "x,y,z", each coordinate an exact rational p/q or an integer
#     N          the table row (number of points that must be present)
#     RECORD_DEG the table value R(N), decimal degrees (taken as an exact decimal rational)
#     --margin   required gain in degrees (default 1e-6)
#     --triangles  optional: a triangle list (0-based "i j k" per line) to COMPARE with the
#                  facet set found here; it is never used in the proof.
#     --own-posted optional: another decimal value (deg) to compare against, e.g. a polish of the
#                  posted file; R* must also be below it minus the margin.
#
# Proof outline (every step exact):
#  (1) Parse the points as exact rationals; check the count is N, x^2+y^2+z^2 = 1 exactly,
#      and the points are pairwise distinct.
#  (2) Homogeneous integer coordinates P_i = (X,Y,Z,W) with W > 0 (W = lcm of denominators).
#  (3) Enumerate EVERY triple {i,j,k}. With L the cofactor vector (L.Q = det[Q;P_i;P_j;P_k]),
#      the triple is ACCEPTED iff no two other points give strictly opposite signs of L.Q,
#      i.e. all points lie in one closed half-space of the plane through p_i,p_j,p_k.
#      Every facet of the convex hull contains 3 affinely independent points of the set
#      (3 distinct points of a sphere are never collinear), so every facet plane is found,
#      and every point of a facet lies in some accepted triangle (Caratheodory in the plane).
#  (4) For every accepted triple the origin must be STRICTLY on the side of the points
#      (L_3 != 0 with the same sign). The hull is the intersection of its facet half-spaces,
#      so the origin is then an interior point of the hull.
#  (5) Lower bound: for an accepted triple with unit normal n (pointing away from the points'
#      side) and h = n.p_i = |L_3|/|(L_0,L_1,L_2)|, every point p of the set has n.p <= h, so
#      the point x = n of S^2 is at angle exactly arccos(h) from the set.
#      Upper bound: for x in S^2 the ray from 0 through x leaves the hull at q = t x lying in
#      an accepted triangle abc: q = al a + be b + ga c (convex), |q| <= 1, n.q = h, so
#      1 = x.x = (al x.a + be x.b + ga x.c)/|q| <= max(x.a,x.b,x.c)/|q|, hence
#      max(x.a,x.b,x.c) >= |q| >= h. Therefore R* = arccos(h_min), and
#      cos^2 R* = min over accepted triples of L_3^2/(L_0^2+L_1^2+L_2^2), an exact rational.
#  (6) pi is enclosed with Machin's formula (alternating series, both partial-sum bounds), and
#      cos by its Taylor series (alternating, decreasing terms for 0 < t < 1). This yields a
#      certified degree enclosure [lo, hi] of R*, and the certified comparisons with RECORD_DEG.

def die(msg)
  puts "FATAL: #{msg}"
  exit 2
end

def parse_rat(s)
  s = s.strip
  if s =~ /\A([+-]?\d+)\/(\d+)\z/
    q = $2.to_i
    die("zero denominator") if q == 0
    Rational($1.to_i, q)
  elsif s =~ /\A[+-]?\d+\z/
    Rational(s.to_i, 1)
  else
    die("unparseable rational '#{s[0, 50]}'")
  end
end

def parse_dec(s)
  # exact decimal string -> Rational
  s = s.strip
  die("bad decimal '#{s}'") unless s =~ /\A([+-]?)(\d+)(?:\.(\d+))?(?:[eE]([+-]?\d+))?\z/
  sign = ($1 == '-') ? -1 : 1
  intp = $2; frac = $3 || ''; ex = ($4 || '0').to_i
  num = (intp + frac).to_i
  den = 10**frac.size
  r = Rational(sign * num, den)
  r *= Rational(10)**ex
  r
end

# ---------- arguments ----------
args = ARGV.dup
opts = { margin: '1e-6', tri: nil, own: nil }
pos = []
until args.empty?
  a = args.shift
  case a
  when '--margin' then opts[:margin] = args.shift
  when '--triangles' then opts[:tri] = args.shift
  when '--own-posted' then opts[:own] = args.shift
  when '--dump-facets' then opts[:dump] = args.shift
  else pos << a
  end
end
die("usage: ruby verify_cover.rb POINTS N RECORD_DEG [--margin M] [--triangles F] [--own-posted V]") unless pos.size == 3
path, nreq, rec_s = pos
nreq = Integer(nreq)
rec = parse_dec(rec_s)
margin = parse_dec(opts[:margin])
own = opts[:own] ? parse_dec(opts[:own]) : nil
t_start = Process.clock_gettime(Process::CLOCK_PROCESS_CPUTIME_ID)

# ---------- (1) points ----------
pts = []
File.foreach(path) do |line|
  l = line.strip
  next if l.empty?
  parts = l.split(',')
  die("line #{pts.size + 1}: expected 3 coordinates") unless parts.size == 3
  pts << parts.map { |s| parse_rat(s) }
end
n = pts.size
die("found #{n} points, row needs N = #{nreq}") unless n == nreq
pts.each_with_index do |p, i|
  s = p[0] * p[0] + p[1] * p[1] + p[2] * p[2]
  die("point #{i} is not exactly on S^2 (|p|^2 - 1 = #{(s - 1).to_f})") unless s == 1
end
seen = {}
pts.each_with_index do |p, i|
  key = p.map { |r| "#{r.numerator}/#{r.denominator}" }.join(',')
  die("points #{seen[key]} and #{i} coincide") if seen.key?(key)
  seen[key] = i
end

# ---------- (2) homogeneous integer coordinates ----------
hom = pts.map do |p|
  w = p.map(&:denominator).reduce(1) { |acc, d| acc.lcm(d) }
  die("non-positive W") unless w > 0
  [p[0].numerator * (w / p[0].denominator),
   p[1].numerator * (w / p[1].denominator),
   p[2].numerator * (w / p[2].denominator), w]
end
flt = pts.map { |p| p.map(&:to_f) }
maxdig = hom.flatten.map { |v| v.abs.to_s.size }.max

# Test order (affects speed only, never correctness): other points sorted by proximity to i.
order = (0...n).map do |i|
  (0...n).reject { |j| j == i }.sort_by { |j| -(flt[i][0] * flt[j][0] + flt[i][1] * flt[j][1] + flt[i][2] * flt[j][2]) }
end

# ---------- (3)-(4) exhaustive facet search ----------
accepted = []        # [i, j, k, h2]
coplanar_events = 0  # other points found exactly on an accepted plane
dot_tests = 0
origin_fail = nil
(0...n).each do |k|
  c = hom[k]
  (0...k).each do |j|
    b = hom[j]
    m01 = b[0] * c[1] - b[1] * c[0]
    m02 = b[0] * c[2] - b[2] * c[0]
    m03 = b[0] * c[3] - b[3] * c[0]
    m12 = b[1] * c[2] - b[2] * c[1]
    m13 = b[1] * c[3] - b[3] * c[1]
    m23 = b[2] * c[3] - b[3] * c[2]
    (0...j).each do |i|
      a = hom[i]
      l0 =   a[1] * m23 - a[2] * m13 + a[3] * m12
      l1 = -(a[0] * m23 - a[2] * m03 + a[3] * m02)
      l2 =   a[0] * m13 - a[1] * m03 + a[3] * m01
      l3 = -(a[0] * m12 - a[1] * m02 + a[2] * m01)
      ps = false; ng = false; zc = 0
      order[i].each do |p|
        next if p == j || p == k
        q = hom[p]
        s = l0 * q[0] + l1 * q[1] + l2 * q[2] + l3 * q[3]
        dot_tests += 1
        if s > 0
          ps = true
        elsif s < 0
          ng = true
        else
          zc += 1
        end
        break if ps && ng
      end
      next if ps && ng
      die("all points coplanar") if !ps && !ng
      # sanity: the plane passes through its three points (det with a repeated row = 0)
      [a, b, c].each do |v|
        die("cofactor error") unless l0 * v[0] + l1 * v[1] + l2 * v[2] + l3 * v[3] == 0
      end
      side = ps ? 1 : -1
      if l3 == 0 || (l3 > 0 ? 1 : -1) != side
        origin_fail ||= [i, j, k]
        next
      end
      coplanar_events += zc
      accepted << [i, j, k, Rational(l3 * l3, l0 * l0 + l1 * l1 + l2 * l2)]
    end
  end
end
die("origin is NOT strictly inside the hull (triple #{origin_fail.inspect})") if origin_fail

# ---------- combinatorial consistency (informational; not needed by the proof) ----------
ecount = Hash.new(0)
accepted.each { |i, j, k, _| [[i, j], [i, k], [j, k]].each { |e| ecount[e] += 1 } }
vused = accepted.flat_map { |i, j, k, _| [i, j, k] }.uniq.size
f = accepted.size; e = ecount.size
edge_ok = ecount.values.all? { |v| v == 2 }
simplicial = (coplanar_events == 0) && (f == 2 * n - 4) && edge_ok && (n - e + f == 2) && vused == n

# ---------- (5) exact cos^2 R* ----------
h2min = accepted.map { |t| t[3] }.min
argmin = accepted.select { |t| t[3] == h2min }.map { |t| t[0, 3] }

# ---------- (6) rigorous pi and cos ----------
def atan_inv(x, terms)
  # arctan(1/x) = sum_k (-1)^k / ((2k+1) x^(2k+1)); x > 1 integer; returns [lo, hi]
  s = Rational(0); prev = nil
  (0..terms).each do |k|
    prev = s
    t = Rational(1, (2 * k + 1) * x**(2 * k + 1))
    s += k.even? ? t : -t
  end
  [prev, s].minmax
end
a5 = atan_inv(5, 70); a239 = atan_inv(239, 30)
PI_LO = 16 * a5[0] - 4 * a239[1]
PI_HI = 16 * a5[1] - 4 * a239[0]
# sanity against the first 50 decimals of pi (truncation), known independently
pi50 = parse_dec('3.14159265358979323846264338327950288419716939937510')
die("pi enclosure inconsistent") unless PI_LO <= pi50 + Rational(1, 10**50) && PI_HI >= pi50 && PI_LO < PI_HI
die("pi enclosure too wide") unless PI_HI - PI_LO < Rational(1, 10**80)
SCALE = 10**60

def cos_taylor(t, terms)
  # t rational in (0,1): partial sums bracket cos t; returns [lo, hi]
  s = Rational(0); term = Rational(1); prev = nil
  (0..terms).each do |k|
    term = term * t * t / ((2 * k - 1) * (2 * k)) if k > 0
    prev = s
    s += k.even? ? term : -term
  end
  [prev, s].minmax
end

def floor_grid(r) Rational((r * SCALE).floor, SCALE) end
def ceil_grid(r)  Rational((r * SCALE).ceil, SCALE) end

# upper bound for cos(d degrees), 0 < d < 57
def cos_deg_upper(d)
  t = floor_grid(d * PI_LO / 180)      # t <= true angle, so cos(true) <= cos(t)
  ceil_grid(cos_taylor(t, 40)[1])
end
# lower bound for cos(d degrees)
def cos_deg_lower(d)
  t = ceil_grid(d * PI_HI / 180)       # t >= true angle, so cos(true) >= cos(t)
  floor_grid(cos_taylor(t, 40)[0])
end
# certified: R* < d  <=>  h_min > cos(d deg)  <== h2min > cos_upper(d)^2  (cos_upper > 0)
def below?(h2, d) u = cos_deg_upper(d); u > 0 && h2 > u * u end
# certified: R* > d  <=>  h_min < cos(d deg)  <== h2min < cos_lower(d)^2  (cos_lower > 0)
def above?(h2, d) l = cos_deg_lower(d); l > 0 && h2 < l * l end

rstar_f = Math.acos(Math.sqrt(h2min.to_f)) * 180.0 / Math::PI
w = Rational(1, 10**11)
lo = hi = nil
6.times do
  lo_c = Rational(((parse_dec(format('%.15f', rstar_f)) - w) * 10**14).floor, 10**14)
  hi_c = Rational(((parse_dec(format('%.15f', rstar_f)) + w) * 10**14).ceil, 10**14)
  if above?(h2min, lo_c) && below?(h2min, hi_c)
    lo = lo_c; hi = hi_c
    break
  end
  w *= 10
end
die("could not certify an enclosure of R*") unless lo

beats_record = below?(h2min, rec)                  # R* < R(N)
beats_margin = below?(h2min, rec - margin)         # R* < R(N) - margin
beats_own = own ? below?(h2min, own - margin) : nil

# ---------- optional comparison with a supplied triangle list ----------
tri_note = 'not supplied'
if opts[:tri]
  tris = File.readlines(opts[:tri]).map(&:strip).reject(&:empty?).map { |l| l.split.map { |v| Integer(v) }.sort }
  mine = accepted.map { |t| t[0, 3].sort }
  tri_note = (tris.sort == mine.sort) ? "IDENTICAL to supplied list (#{tris.size} triangles)" :
               "DIFFERS from supplied list (#{tris.size} supplied, #{mine.size} found; " \
               "#{(tris - mine).size} supplied not found, #{(mine - tris).size} found not supplied)"
end

if opts[:dump]
  File.open(opts[:dump], 'w') { |fh| accepted.each { |t| fh.puts t[0, 3].join(' ') } }
end
# vertex degrees of the facet graph (informational: defect structure, 5/6/7-valent counts)
deg = Hash.new(0)
ecount.keys.each { |a, b| deg[a] += 1; deg[b] += 1 }
hist = deg.values.group_by { |d| d }.map { |d, l| [d, l.size] }.sort.map { |d, c| "#{d}:#{c}" }.join(' ')

cpu = Process.clock_gettime(Process::CLOCK_PROCESS_CPUTIME_ID) - t_start
num_s = h2min.numerator.to_s; den_s = h2min.denominator.to_s
fmt = ->(r) { format('%.14f', r.to_f) }
puts "# ruby #{RUBY_VERSION} verify_cover.rb #{File.basename(path)} #{nreq} #{rec_s} margin=#{opts[:margin]}" \
     "#{own ? " own-posted=#{opts[:own]}" : ''}  (#{Time.now})"
puts "points=#{n} exact_on_sphere=yes distinct=yes max_homog_digits=#{maxdig}"
puts "exhaustive triples=#{n * (n - 1) * (n - 2) / 6} exact_dot_tests=#{dot_tests} accepted_facets=#{f} " \
     "edges=#{e} vertices_used=#{vused} coplanar_extra_points=#{coplanar_events} " \
     "simplicial_sphere(F=2N-4,each edge in 2 facets,V-E+F=2)=#{simplicial ? 'yes' : 'NO'}"
puts "origin strictly inside hull: yes (all #{f} accepted planes)"
puts "cos^2 R* = #{num_s[0, 25]}.../#{den_s[0, 25]}... (#{num_s.size}/#{den_s.size} digits), attained at facet(s) #{argmin.inspect}"
puts "R* certified in [#{fmt.(lo)}, #{fmt.(hi)}] deg (width #{format('%.1e', (hi - lo).to_f)})"
puts "triangle list check: #{tri_note}"
puts "vertex degree histogram (degree:count): #{hist}"
puts "cpu_seconds=#{format('%.1f', cpu)}"
verdict = beats_margin && (own.nil? || beats_own)
puts "RUBY-VERIFY N=#{nreq} R* in [#{fmt.(lo)}, #{fmt.(hi)}] deg; R(N)=#{rec_s}: R*<R(N) #{beats_record ? 'CERTIFIED' : 'NOT certified'}; " \
     "R*<R(N)-#{opts[:margin]} #{beats_margin ? 'CERTIFIED' : 'NOT certified'}" \
     "#{own ? "; R*<own-posted-#{opts[:margin]} #{beats_own ? 'CERTIFIED' : 'NOT certified'}" : ''}; " \
     "gain_approx=#{format('%.3e', (rec - hi).to_f)} deg -> #{verdict ? 'BEATS' : 'DOES NOT BEAT'}"
exit(verdict ? 0 : 1)
