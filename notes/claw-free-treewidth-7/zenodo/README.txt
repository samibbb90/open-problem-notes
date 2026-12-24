The Matthews-Sumner conjecture for graphs of treewidth at most seven: lists and programs
========================================================================================

These files belong to the note matthews_sumner_treewidth_7.pdf.  The proof uses one finite statement (F_W), which is given in
Section 10 of the note:  (F_5) for graphs of treewidth at most 6, and (F_6) for treewidth 7.  The notions piece, word, claim,
behaviour, join, closing, excluded, contains and fit are defined in Section 10, and the format of the lists is explained in
Section 13.  The programs use only integers and need no additional packages.  Every program ends with PASS (exit status 0) or
FAIL (exit status 1).

Files
-----
pieces_w4.txt         the list for W = 4:      4 pieces
pieces_w5.txt         the list for W = 5:     29 pieces
pieces_w6_short.txt   the list for W = 6:  3,728 pieces (4 with four, 27 with five and 3,697 with six ports)
check_small.py        complete check for W = 4 and W = 5 in Python (version 3.8 or later), literally from the definitions
check_columns.cpp     complete check for W = 4, 5 or 6 in C++ (4,096 numbered pieces at the same time)
check_groups.cpp      complete check for W = 4, 5 or 6 in C++ (groups of pieces with a common part of their behaviours)
check_log.txt         the output of complete runs of all programs, with the SHA-256 digests of the files
extra_tests.py        tests of Lemmas 2 and 11 and of the examples in Section 12; not needed for the proof

The programs check_columns.cpp and check_groups.cpp were written separately and use different algorithms.  The two lists for W = 4 and
W = 5 are the same as in the earlier note on line graphs (doi:10.5281/zenodo.25595468); the list for W = 6 is a different one.

How to run them
---------------
    python3 check_small.py                                                      3 seconds

    c++ -O3 -std=c++17 check_columns.cpp -o check_columns
    ./check_columns pieces_w6_short.txt 6                                       about 100 seconds, 0.7 GB

    c++ -O3 -std=c++17 check_groups.cpp -o check_groups
    ./check_groups pieces_w6_short.txt 6                                        about 130 seconds, 0.4 GB

    python3 extra_tests.py                                                      6 seconds

The times were measured on one core of an Apple M1 Max processor with Apple clang 21; gcc or clang on another 64-bit Linux
or macOS system should work as well.  For W = 4 and W = 5 use the corresponding list and number; this takes less than a
second.

For W = 6 both C++ programs must print, among other lines,

    pieces with 4 ports                                    4
    pieces with 5 ports                                   27
    pieces with 6 ports                                 3697
    largest number of vertices                            30
    words of all pieces                              1488278
    claims of all pieces                               10942
    joins                                        37043260132
      excluded                                     187114870
    closings with K2                                      96
      excluded                                            32
    failures                                               0
    PASS

These numbers are part of the check: a program ends with FAIL if one of them is different.  "Joins" are the cases of part (a)
of the finite statement, and "closings with K2" are the cases of part (b).  "Failures" are the cases that are neither excluded
nor good; check_groups counts joins with the same behaviours only once.  With the additional word "any" at the end of the
command, for example

    ./check_columns my_list.txt 5 any

the two C++ programs check the finite statement for any other list and do not compare the numbers with those of the note.  For
example, the statement becomes false if one of the pieces is deleted from pieces_w4.txt or pieces_w5.txt.

The lists and the programs were written by an AI system (Anthropic's Claude), like the note itself.  See Section 14 of the
note for what a second AI system and separate sessions of Claude have checked.  No human expert has checked them.
