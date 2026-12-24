The 4-move conjecture for 3-bridge knots: programs and data
===========================================================

These files belong to the note four_move_conjecture_3_bridge_knots.pdf.  The proof uses five finite facts (F1) to (F5) about a
quotient Q of the braid group with six strands.  They are stated in Section 3 of the note.  Section 8 explains the method, the
files and what the programs check.  Every program ends with PASS (exit status 0) or FAIL (exit status 1).  Python 3.8 or later is
enough; no additional packages are needed.

Files
-----
graphs.txt          nine labelled graphs with 3410 vertices and 9256 edges (the format is explained in the file)
check_graphs.py     proves (F1) to (F5) with these graphs and the marking rule of Section 8
certificate.txt     157 cosets that are expanded by the next program for the identities (F1)
verify.py           a second check of (F1) to (F5) by coset enumeration; it does not use graphs.txt
check_bracket.py    the computation in the proof of Proposition 4, a test of (F3) with Kauffman brackets, and the remark on E8

How to run them
---------------
    python3 check_graphs.py          less than 1 second
    python3 verify.py                10 seconds
    python3 check_bracket.py         2 seconds

The times were measured on an Apple M1 Max processor.

What they print
---------------
check_graphs.py reports for each graph that all edges can be marked, then the facts (F1) to (F5), and at the end
    total: 9 graphs, 3410 vertices, 9256 edges
    PASS
verify.py finds the same numbers: 240 cosets in (F2); 480 = 120 + 4*64 + 4*24 + 4*2 words in (F3); 240 cosets in (F4), 192 of them
with the ends 5 and 6 on different arcs; 6 classes in (F5).

The programs and the data were written by an AI system (Anthropic's Claude), like the note itself.
