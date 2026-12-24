The minimal number of generators of the Torelli group (version 2): Lean file and test programs
==============================================================================================

These files belong to the note torelli_minimal_generators.pdf.  The proof in the note is by hand and does not depend on them.

Files
-----
Torelli.lean            a formal proof of Theorem 5 of the note, for the proof assistant Lean 4 with the library Mathlib
check_torelli.py        tests of the formulas in Sections 4 to 6 of the note
check_second.py         a second program, written separately from the definitions in the note; it uses other methods
closure_h3.txt          a list of 414 planes in Z^6 that is used by both programs (the format is explained in the file and in
                        Section 7.2 of the note)

What the Lean file proves, and what it does not prove
-----------------------------------------------------
Theorem 5 is the algebraic part of the proof.  It is proved in the file for all h >= 3, together with Theorem 8 (for one choice
of the set S_0) and Theorem 9.  In the file, Sg h is the free group on a_1, b_1, ..., a_h, b_h, bd h is the word
[a_1,b_1]...[a_h,b_h], and Tor h is the group of all automorphisms of Sg h that fix bd h and act trivially on the abelianisation.

    theorem main (h : ℕ) (hh : 3 ≤ h) :
        ∃ ξ : Fin (h * (2*h+1)) → Sg h, (∀ i, ξ i ∈ commutator (Sg h)) ∧
          ∀ R : Subgroup (Sg h), bd h ∈ R → (∀ i, ξ i ∈ R) → (∀ χ ∈ Tor h, ∀ x ∈ R, χ x ∈ R) →
            commutator (Sg h) ≤ R

The theorem Torelli.upper_bound derives the bound C(2g+1,3) for all g >= 3 from three hypotheses: the case g = 3 (Johnson's 35
generators), the 2g+1 generators of the kernel of I_{g,1} -> I_g (Johnson), and the reduction from topology to algebra in Section 2
of the note.  These hypotheses are not proved in the file.  The file contains nothing about surfaces, mapping class groups or lower
bounds.  So the file is not a formal proof of the main theorem of the note.  Section 7.1 of the note gives the details.

How to check the Lean file
--------------------------
It was compiled with Lean 4.33.1 and Mathlib v4.33.1; this takes about one minute if Mathlib is already compiled.  In a project with
this version of Mathlib, for example in a copy of the repository https://github.com/leanprover-community/mathlib4 at the tag v4.33.1
after "lake exe cache get", run

    lake env lean Torelli.lean

There must be no line with "error" or "sorry".  Lean prints some style warnings and at the end, for each of the theorems main,
upper_bound, genus_all, closure_theorem and surj, a line like

    'Torelli.main' depends on axioms: [propext, Classical.choice, Quot.sound]

These are the three standard axioms of Lean.  SHA-256 of the file:
2ef68af224cb020e838d8b916130e3e9996e1deb45b839416904e449795e539e

How to run the programs
-----------------------
They need Python 3.8 or later and no additional packages.  Each program ends with the line PASS (exit status 0), or it prints a line
beginning with FAIL (exit status 1).

    python3 check_torelli.py              about 1 second
    python3 check_second.py               about 2 seconds

Expected output of check_torelli.py:

1  automorphisms and word identities of Section 5 for h = 2,...,6: ok
2  identities of Section 4 for 300 random frames; Key Lemma for 128 choices of signs: ok
3  h = 3: 414 planes derived from the 21 planes of S_0, all 378 images under the moves found: ok
4  190 explicit elements of Section 6.1 for h = 3,...,6; 75 automorphisms f of Section 6.3: ok
5  independent classes in H_1(I_g;F_2): 84 = 42+42, 165 = 93+72, 286 = 176+110, 455 = 299+156 for g = 4, 5, 6, 7: ok
PASS

Expected output of check_second.py:

A  414 planes, all derived by the frame rule; 18 moves, all 378 images of the planes of S_0 found: ok
B  22 automorphisms checked with matrices; 112 explicit elements have the classes of the planes of S_0: ok
C  g = 4, 5, 6, 7: 84, 165, 286, 455 independent classes, 63, 129, 231, 377 for the stabiliser of a curve: ok
D  h = 3: the orbits of delta and the 21 elements under 9 elements of I_{3,1} span dimension 315 for p = 2 and 315 for p = 3: ok
PASS

The Lean file, the programs and the list of planes were written by an AI system (Anthropic's Claude), like the note itself.
