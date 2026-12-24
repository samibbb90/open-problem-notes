Isospectral drums with four-sided tiles: programs and data
==========================================================

These files belong to the note isospectral_drums.pdf.  The proofs in the note use three finite checks, which are stated
in Sections 3, 4 and 5 and described in Section 6.  All programs use exact arithmetic (integers and fractions) and need no
additional packages.  Every program ends with PASS (exit status 0) or FAIL (exit status 1).

Files
-----
certificate.txt         the data: the tile, the gluing rules, the coordinates of all tiles and of the corners of the four
                        polygons, the six four-sided pairs, and the sixteen tree-like pairs of Buser, Conway, Doyle and
                        Semmler (245 rows; the format is explained in the file)
check_drums.py          Finite check 1 (Theorem 1)
check_drums_2.py        Finite check 1 again, with a different method: the gluing rules are read off from the coordinates.
                        It also checks the pentagon in the proof of Proposition 3 (b).
check_patterns.py       Finite check 2 (Proposition 3) and Finite check 3 (Theorem 2)
check_patterns_2.cpp    Finite checks 2 and 3 again, by brute force and with different methods

Quick start (Python 3.6 or later)
---------------------------------
    python3 check_drums.py                     less than a second
    python3 check_drums_2.py                   less than a second
    python3 check_patterns.py                  5 seconds

The second check of the patterns (gcc or clang)
-----------------------------------------------
    c++ -O2 -std=c++17 check_patterns_2.cpp -o check_patterns_2
    ./check_patterns_2                         1 second

All programs read certificate.txt in the same folder (the C++ program: in the current folder), or a file that is given as an
argument.  All of them count the rows.  The two check_drums programs test the contents of the rows QUAD, PAIR, TILE and
CORNER (the second one also the row FOURSIDED V), and the two check_patterns programs those of the rows FOURSIDED and TREE.
So a damaged copy of the file can be used to see that errors are noticed.  The times were measured on one core of an Apple
M1 Max processor.

The programs and the data were written by an AI system (Anthropic's Claude), like the note itself.
