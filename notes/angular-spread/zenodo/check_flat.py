#!/usr/bin/env python3
"""Finite check 1 of the note (Section 7): the vectors in flat_vectors.txt.

For every m = 116, ..., 231 the file contains one row: m and m integers z_0, ..., z_(m-1); lines with # are comments.  Put u = z/10^6 and
a_d = sum of u_i*u_((i+d) mod m) over i = 0, ..., m-1.  The program checks with exact integers that
 (a) |a_0 - 1| + |a_1| + ... + |a_(m-1)| <= 10^-4,
 (b) |sum of u_i over i in Q| <= 0.4997*sqrt(|Q|) for every nonempty subset Q of {0, ..., m-1}.
For (b) it is enough to look at the sums of the k largest and of the k smallest entries, k = 1, ..., m.
Python 3.8 or later, no other packages.  Ends with PASS (exit status 0) or FAIL (exit status 1)."""
import os, sys, re

SCALE = 10**6
FIRST, LAST = 116, 231

def fail(text):
    print(text); print('FAIL'); sys.exit(1)

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flat_vectors.txt')
    try:
        lines = [x for x in open(name, encoding='ascii').read().split('\n') if x and not x.startswith('#')]
    except (OSError, ValueError) as e:
        fail('the file cannot be read: %s' % e)
    if len(lines) != LAST-FIRST+1:
        fail('wrong number of rows: %d' % len(lines))
    total = 0; worst_a = (0, 0); worst_b = (0, 0)
    for m, line in zip(range(FIRST, LAST+1), lines):
        if not re.fullmatch(r'\d+( -?\d+)+', line):
            fail('row %d: bad format' % m)
        row = [int(x) for x in line.split(' ')]; z = row[1:]
        if row[0] != m or len(z) != m:
            fail('row %d: wrong length or wrong number m' % m)
        total += m
        # (a), multiplied by 10^12
        err = sum(abs(sum(z[i]*z[(i+d) % m] for i in range(m))-(SCALE*SCALE if d == 0 else 0)) for d in range(m))
        if err*10**4 > SCALE*SCALE:
            fail('m = %d: condition (a) is violated' % m)
        worst_a = max(worst_a, (err, m))
        # (b): E <= 0.4997*10^6*sqrt(k)  <=>  E <= 0 or E^2*10^8 <= 4997^2*10^12*k
        for v in (sorted(z, reverse=True), sorted(-x for x in z)[::-1]):
            E = 0
            for k, x in enumerate(v, 1):
                E += x
                if E > 0:
                    if E*E*10**8 > 4997**2*SCALE*SCALE*k:
                        fail('m = %d: condition (b) is violated for a set of %d elements' % (m, k))
                    worst_b = max(worst_b, (E*E/k, m))
    print('%d rows, %d integers' % (len(lines), total))
    print('largest value of the sum in (a): %.2e (m = %d)' % (worst_a[0]/SCALE**2, worst_a[1]))
    print('largest value of |sum over Q|/sqrt|Q| in (b): %.6f (m = %d)' % (worst_b[0]**0.5/SCALE, worst_b[1]))
    if total != 20126:
        fail('wrong number of integers')
    print('PASS'); sys.exit(0)

if __name__ == '__main__':
    main()
