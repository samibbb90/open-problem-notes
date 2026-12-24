#!/usr/bin/env python3
"""Compare what the two verifiers printed with the values stated in README.md (used by reproduce.sh).

Run with:  python3 -I verify/compare_claims.py N CLAIMED TABLE V1_OUTPUT V2_OUTPUT

CLAIMED  certificates/claimed_values.txt  (N | [lo, hi] | value as the table would list it | gain)
TABLE    certificates/table_values_2026-12-23.txt  (N | table value | credit)

This script does no mathematics of its own. It only reads decimal numbers that V1 and V2 printed
and checks, with exact decimal arithmetic, that
  (a) V1's printed enclosure of R* and V2's printed enclosure each agree with the stated enclosure
      to within 1e-13 degrees at both ends (V1 prints 13 decimals and V2 prints 14, so their last
      digits can differ by rounding);
  (b) both ends of V2's enclosure, rounded up to 7 decimals as the table rounds, give the stated
      value "as the table would list it", and that value is below the table value;
  (c) V2's printed gain (table value minus its upper end, 4 significant digits) equals the stated gain;
  (d) both verifiers were run against the table value of row N.
It prints one line, starting with PASS or FAIL, and exits with code 0 (PASS) or 1 (FAIL).
"""
import re
import sys
from decimal import Decimal, ROUND_CEILING


def row(path, n):
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if line.startswith('#') or '|' not in line:
                continue
            cells = [c.strip() for c in line.split('|')]
            if cells[0] == str(n):
                return cells
    raise SystemExit('FAIL N=%d claims: row missing from %s' % (n, path))


def main():
    n = int(sys.argv[1])
    claimed = row(sys.argv[2], n)
    table = row(sys.argv[3], n)
    v1 = open(sys.argv[4], encoding='utf-8').read()
    v2 = open(sys.argv[5], encoding='utf-8').read()
    problems = []

    m = re.fullmatch(r'\[(\d+\.\d+), (\d+\.\d+)\]', claimed[1])
    lo, hi = Decimal(m.group(1)), Decimal(m.group(2))
    listed = Decimal(claimed[2])
    gain = claimed[3]
    tval = Decimal(table[1].replace('°', ''))
    tol = Decimal('1e-13')

    m1 = re.search(r'^R\* = in \[(\d+\.\d+), (\d+\.\d+)\] deg \(certified lo:True hi:True\)$', v1, re.M)
    m2 = re.search(r'^R\* certified in \[(\d+\.\d+), (\d+\.\d+)\] deg', v2, re.M)
    if not m1:
        problems.append('no certified enclosure in the V1 output')
    if not m2:
        problems.append('no certified enclosure in the V2 output')
    if m1 and m2:
        a1, b1 = Decimal(m1.group(1)), Decimal(m1.group(2))
        a2, b2 = Decimal(m2.group(1)), Decimal(m2.group(2))
        for name, a, b in (('V1', a1, b1), ('V2', a2, b2)):
            if abs(a - lo) > tol or abs(b - hi) > tol:
                problems.append('%s enclosure [%s, %s] differs from the stated [%s, %s]' % (name, a, b, lo, hi))
        up = [x.scaleb(7).to_integral_value(rounding=ROUND_CEILING).scaleb(-7) for x in (a2, b2)]
        if up[0] != listed or up[1] != listed:
            problems.append('V2 enclosure rounds up to %s and %s, not to the stated %s' % (up[0], up[1], listed))
        if not listed < tval:
            problems.append('stated value %s is not below the table value %s' % (listed, tval))
    mg = re.search(r'gain_approx=(\S+) deg', v2)
    if not mg or mg.group(1) != gain:
        problems.append('V2 gain %s differs from the stated gain %s' % (mg.group(1) if mg else '?', gain))
    mr1 = re.search(r'^VERIFY N=(\d+) .* record=(\S+) ', v1, re.M)
    mr2 = re.search(r'^RUBY-VERIFY N=(\d+) .*; R\(N\)=(\S+):', v2, re.M)
    if not (mr1 and int(mr1.group(1)) == n and Decimal(mr1.group(2)) == tval):
        problems.append('V1 was not run on N=%d against the table value %s' % (n, tval))
    if not (mr2 and int(mr2.group(1)) == n and Decimal(mr2.group(2)) == tval):
        problems.append('V2 was not run on N=%d against the table value %s' % (n, tval))

    if problems:
        print('FAIL N=%d claims: %s' % (n, '; '.join(problems)))
        return 1
    print('PASS N=%d claims: V1 and V2 enclosures agree with the stated [%s, %s] deg; '
          'listed as %s (table %s); gain %s deg' % (n, lo, hi, listed, tval, gain))
    return 0


if __name__ == '__main__':
    sys.exit(main())
