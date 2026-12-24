#!/usr/bin/env python3
"""Second program for Finite check 1 of the note (Section 7), with other methods than check_flat.py.

File flat_vectors.txt: for m = 116, ..., 231 one row with m and m integers z_0, ..., z_(m-1) (lines with # are comments); u = z/10^6.  Claims:
 (a) the numbers a_d = sum_i u_i*u_((i+d) mod m), 0 <= d < m, satisfy |a_0 - 1| + |a_1| + ... + |a_(m-1)| <= 10^-4;
 (b) |sum_(i in Q) u_i| <= 0.4997*sqrt(|Q|) for every nonempty set Q of indices.
Method for (a): the polynomials z(T) and z(1/T)*T^(m-1) are multiplied as two large integers (T = 2^64), and the coefficients are reduced mod T^m - 1.
Method for (b): for every number t and every set Q with k elements, sum_(i in Q) z_i <= k*t + sum_i max(z_i-t, 0).  For every k one integer t is used
for which the right side is at most 499700*sqrt(k); the same for -z.
Python 3.8 or later, no other packages.  Ends with PASS (exit status 0) or FAIL (exit status 1)."""
import sys
from pathlib import Path

def rows(path):
    out = []
    try:
        for line in Path(path).read_bytes().decode('ascii').splitlines():
            if not line.startswith('#'):
                out.append([int(t) for t in line.split()])
    except (OSError, ValueError) as e:                                 # missing file, or something that is not an integer
        print('the file cannot be read: %s' % e); print('FAIL'); sys.exit(1)
    return out

def condition_a(z):
    m = len(z); B = 64; shift = 10**6                                 # add 10^6 to make all entries positive, correct afterwards
    if max(abs(c) for c in z) >= shift:
        return None
    p = sum((c+shift) << (B*i) for i, c in enumerate(z)); q = sum((c+shift) << (B*(m-1-i)) for i, c in enumerate(z))
    prod = p*q; mask = (1 << B)-1; c = [(prod >> (B*k)) & mask for k in range(2*m-1)]        # c[m-1+d] = sum_i (z_(i+d)+s)(z_i+s)
    S = sum(z); a = []
    for d in range(m):
        s = c[m-1+d]+(c[d-1] if d else 0)                              # cyclic sum for the distance d
        a.append(s-2*shift*S-m*shift*shift)
    a[0] -= 10**12
    return sum(abs(x) for x in a)

def condition_b(z):
    for k in range(1, len(z)+1):
        t = sorted(z)[-k]                                              # any integer t gives a valid upper bound
        bound = k*t+sum(x-t for x in z if x > t)
        if bound > 0 and bound*bound > 499700**2*k:
            return False
    return True

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent/'flat_vectors.txt'
    ok = True; R = rows(path); sizes = []
    for r in R:
        m, z = (r+[0])[0], r[1:]; sizes.append(m)
        if len(z) != m or m == 0:
            print('row with m = %d: wrong length' % m); ok = False; continue
        e = condition_a(z)
        if e is None or e > 10**8:
            print('m = %d: (a) is false' % m); ok = False
        if not (condition_b(z) and condition_b([-x for x in z])):
            print('m = %d: (b) is false' % m); ok = False
    if sizes != list(range(116, 232)):
        print('the values of m are not 116, 117, ..., 231'); ok = False
    print('%d vectors, %d entries' % (len(R), sum(len(r)-1 for r in R)))
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
