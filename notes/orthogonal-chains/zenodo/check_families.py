#!/usr/bin/env python3
"""Checks family_14.bin and family_15.bin: 8 pairwise orthogonal minimum chain decompositions of the lattice Q_n of all
subsets of {1,...,n}, for n = 14 and n = 15.  So the conjecture f(n) = floor(n/2)+1 is true for these two values of n.
These files are not used in the proof of Theorem 1.

Format (little endian, 4 bytes each): the numbers n and K; then K blocks of 2^n unsigned integers.  A subset x is the integer
whose binary digit number i-1 is 1 if and only if i is in x.  In block j the entry number x (x = 0,...,2^n-1) is the next larger
element of the chain that contains x in the j-th decomposition, or 2^32-1 if x is the largest element of its chain.

The program rebuilds every chain.  It checks that each of its elements is a proper subset of all later ones, that every block is
a partition of Q_n into exactly binomial(n, floor(n/2)) chains, and that no pair of different sets lies in a common chain of two
decompositions.  Python 3.8 or later, no other packages, about 5 seconds and 200 MB.  Ends with PASS or FAIL (exit status 0 or 1)."""
import os, sys
from array import array
from math import comb

END = 2**32-1


def check(path, n):
    data = array('I'); size = 1 << n; K = n//2+1
    if data.itemsize != 4:
        return 'this Python has no 4-byte integers'
    raw = open(path, 'rb').read()
    if len(raw) != 4*(2+K*size):
        return 'wrong length'
    data.frombytes(raw)
    if sys.byteorder != 'little':
        data.byteswap()
    if (data[0], data[1]) != (n, K):
        return 'wrong n or K'
    pairs = set()
    for j in range(K):
        nxt = data[2+j*size:2+(j+1)*size]
        targets = [t for t in nxt if t != END]
        if any(t >= size for t in targets) or len(set(targets)) != len(targets):
            return 'two sets have the same successor'
        smallest = set(range(size))-set(targets); covered = 0
        if len(smallest) != comb(n, n//2):
            return 'wrong number of chains'
        for x in smallest:
            chain = [x]
            while nxt[chain[-1]] != END:
                chain.append(nxt[chain[-1]])
                if len(chain) > n+1:
                    return 'not a chain'
            covered += len(chain)
            for a in range(len(chain)):
                for b in range(a+1, len(chain)):
                    u, v = chain[a], chain[b]
                    if u & v != u or u == v:
                        return 'not a chain'
                    if u*size+v in pairs:
                        return 'two decompositions are not orthogonal'
                    pairs.add(u*size+v)
        if covered != size:
            return 'not a partition'
    print('n = %d: %d pairwise orthogonal decompositions into %d chains; %d pairs of sets in common chains, all different'
          % (n, K, comb(n, n//2), len(pairs)))
    return ''


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for n in (14, 15):
        error = check(os.path.join(here, 'family_%d.bin' % n), n)
        if error:
            print('family_%d.bin: %s' % (n, error)); print('FAIL'); sys.exit(1)
    print('PASS')
