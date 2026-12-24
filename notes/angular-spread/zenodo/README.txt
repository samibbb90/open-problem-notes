The angular spread of a convex polytope can exceed pi: programs and data
========================================================================

These files belong to the note angular_spread_of_polytopes.pdf.

The note refutes Conjecture 1.C of M. Gromov for the constant of the Angular Spread Theorem 1.A, as the conjecture is printed in the
main text of arXiv:2207.13346v2.  Another version of the conjecture, to which a footnote seems to point, remains open; see Section 1.

Theorem 1 (the counterexamples in all dimensions n >= 6) and Theorem 2 are proved in the note without a computer.  Two programs
double-check the explicit example in dimension 6.  Theorem 3 (simple polytopes in all dimensions n >= 117) uses a finite check with
integers, Finite check 1 in Section 7 of the note.  The programs need no additional packages.  All decisions are made with exact
integers or rational numbers.  Every program ends with PASS (exit status 0) or FAIL (exit status 1).

Files
-----
check_table.py       recomputes Section 5 of the note: the 1882 regions, the table, and the bound pi + 0.0057
check_polytope.py    Finite check 2 (Section 8).  It does not use the proof in the note.  It starts from the definition of the polytope
                     by seven vectors and their images under permutations and sign changes, computes the complete facet graph in exact
                     arithmetic, and finds that the facets with opposite labels have angular distance at least pi + 0.0068.  It also
                     finds the 1,388 vertices
flat_vectors.txt     data for Finite check 1: two comment lines that begin with #, and then for each m = 116, 117, ..., 231 one row with
                     the number m and m integers
check_flat.py        Finite check 1
check_flat2.py       Finite check 1, a second program with other methods

How to run the programs (Python 3.8 or later)
---------------------------------------------
    python3 check_table.py           less than 1 second
    python3 check_polytope.py        about 3 seconds
    python3 check_flat.py            less than 1 second
    python3 check_flat2.py           less than 1 second

Expected output of check_table.py:

    regions: 1882, excluded candidates: 63654, sizes of the seven classes: [10, 160, 320, 960, 320, 80, 32]
    two crossings: excess over pi at least 57489/10^7
    claim of Section 4: checked for 62001 pairs of classes
    PASS

Expected output of check_polytope.py:

    facet with normal vector (80, 8, 0, 0, 0, 0): 9 vertices, 17 adjacent facets
    facet with normal vector (80, 7, 1, 1, 1, 1): 6 vertices, 6 adjacent facets
    facet with normal vector (80, 6, 2, 2, 2, 0): 7 vertices, 9 adjacent facets
    facet with normal vector (80, 5, 3, 3, 1, 1): 6 vertices, 6 adjacent facets
    facet with normal vector (80, 4, 4, 2, 2, 2): 7 vertices, 9 adjacent facets
    facet with normal vector (80, 4, 4, 4, 0, 0): 8 vertices, 15 adjacent facets
    facet with normal vector (80, 3, 3, 3, 3, 3): 12 vertices, 15 adjacent facets
    22584 facets, 85980 pairs of adjacent facets
    1388 vertices of 5 kinds: (1, 0, 0, 0, 0, 0)/1, (10, 10, 10, 0, 0, 0)/11, (16, 16, 16, 16, 16, 16)/19, (20, 20, 20, 20, 20, 0)/23, (80, 80, 40, 40, 40, 40)/89
    angular distance of opposite labels: at least pi + 0.00682377
    PASS

Expected output of check_flat.py:

    116 rows, 20126 integers
    largest value of the sum in (a): 7.97e-05 (m = 221)
    largest value of |sum over Q|/sqrt|Q| in (b): 0.499645 (m = 116)
    PASS

Expected output of check_flat2.py:

    116 vectors, 20126 entries
    PASS

The times were measured on one core of an Apple M1 Max processor.  check_flat.py and check_flat2.py can also be started with the name
of another data file as argument.

The programs and the data were made by an AI system (Anthropic's Claude), like the note itself.
