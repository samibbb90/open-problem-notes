The Shearer-Kleitman conjecture on orthogonal chain decompositions holds for all sufficiently large n
=====================================================================================================
Version 2.0

Files
-----
shearer_kleitman_large_n.pdf    the note, with a complete proof
test_lemmas.py                  three small tests of lemmas in the note
family_14.bin, family_15.bin    8 pairwise orthogonal minimum chain decompositions for n = 14 and for n = 15
check_families.py               checks these two files; its text describes their format

The proof of the theorem for large n is in the note and does not depend on computer calculations.  The program
test_lemmas.py is NOT a part of the proof.  It makes three small tests in exact arithmetic; Section 11 of the note and the text at the beginning of
the program say exactly what is tested:

  test 1   the reduction of Lemma 4 to one flow problem for every cut, for all 2^18 assignments of types in the
           smallest interesting case n = 4, k = 1, with three groups of one colour
  test 2   formulas (6.1), (6.3) and (6.4) for 54 choices of the parameters
  test 3   the construction in the proof of Lemma 6 for 30 artificial stars

Use (Python 3.8 or later, no additional packages, a few seconds)
----------------------------------------------------------------
    python3 test_lemmas.py

The output is

test 1: 262144 assignments of types, 120 index functions, 30 sets with one edge at every vertex;
        the numbers (i) and (ii) are equal for all assignments, and positive for 5436 of them;
        14850 assignments have edges of both types at every vertex
test 2: 1014 conditional means in (6.4) are exactly 0; in 99 of 117 cases the mean of X^A would
        not be 0 if the sets of the first half were given
test 3: 30 stars with 142 touching pairs: the maps of Lemma 6 exist and satisfy (a) and (b);
        18531 pairs (omega,c) were forbidden
PASS

and the exit status is 0.  If a test fails, the last line is FAIL and the exit status is 1.

The small cases n = 14 and n = 15 (not used in the proof for large n)
---------------------------------------------------------------------
    python3 check_families.py

The output is

n = 14: 8 pairwise orthogonal decompositions into 3432 chains; 283436 pairs of sets in common chains, all different
n = 15: 8 pairwise orthogonal decompositions into 6435 chains; 601599 pairs of sets in common chains, all different
PASS

Changes in version 2.0
----------------------
Version 1.0 (doi:10.5281/zenodo.25610666) had the title "The Shearer-Kleitman conjecture on orthogonal chain
decompositions holds asymptotically" and proved a weaker theorem.  The proof in version 2.0 is new.  The program
check_constants.py of version 1.0 belongs to the old proof and has been removed.

The programs, the two files and the note were made by an AI system (Anthropic's Claude).
