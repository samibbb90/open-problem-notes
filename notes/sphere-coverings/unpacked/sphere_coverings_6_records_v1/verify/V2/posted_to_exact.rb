#!/usr/bin/env ruby
# Map a posted decimal configuration (cov3-N.txt: "x,y,z" decimals, approximately unit) to an
# exact rational configuration ON S^2 that agrees with the normalised posted points to ~1e-48:
# stereographic coordinates of d/|d| (from the pole opposite to the point) are computed to
# 60 digits with Integer.sqrt, rounded to the 1e-50 grid, and mapped back exactly.
# Used only to evaluate the covering radius of the posted record configurations.
def dec(s)
  s = s.strip
  raise "bad decimal #{s}" unless s =~ /\A([+-]?)(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?\z/
  sign = ($1 == '-') ? -1 : 1
  i = $2.to_s; f = $3.to_s; e = ($4 || '0').to_i
  Rational(sign * (i + f).to_i, 10**f.size) * Rational(10)**e
end
G = 10**50
File.foreach(ARGV[0]) do |line|
  l = line.strip
  next if l.empty?
  a, b, c = l.split(',').map { |t| dec(t) }
  d2 = a * a + b * b + c * c
  s = Rational(Integer.sqrt((d2 * 10**120).floor), 10**60)   # |d| to ~1e-60
  den = c <= 0 ? (s - c) : (s + c)
  u = Rational((a / den * G).round, G); v = Rational((b / den * G).round, G)
  q = u * u + v * v
  x = 2 * u / (1 + q); y = 2 * v / (1 + q)
  z = c <= 0 ? (q - 1) / (q + 1) : (1 - q) / (1 + q)
  raise 'not on sphere' unless x * x + y * y + z * z == 1
  puts [x, y, z].map { |r| "#{r.numerator}/#{r.denominator}" }.join(',')
end
