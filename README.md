# Open Problems in Mathematics

*An experiment in AI-driven mathematical research, open to expert review*

**35 research notes · 4 entries in an external record table · 9 illustrated explanations · 5 short films**

Can AI systems make original contributions to open problems in mathematics? This project examines the question with proposed proofs, explicit constructions and programs that anyone can run. The notes cover geometry, topology, graph theory, combinatorics and related fields. AI systems, principally Anthropic's Claude, produced the results, the proofs and the programs; [Sami Bouchebaba](#about-this-project) directed the work.

> **Status.** Six of our sphere coverings were accepted into Sloane's tables of best known arrangements, which the mathematician Henry Cohn maintains; four of them, for 62, 63, 81 and 96 caps, were still listed on 30 December 2026. That is an outside record for one of the 35 notes. None of the notes has been peer-reviewed, and to our knowledge no human expert has checked any of the proofs. Every result is a claim, offered for scrutiny. Corrections, counterexamples and references to earlier work are welcome.

## Entries in the table of best known sphere coverings

<a href="notes/sphere-coverings/"><img src="notes/sphere-coverings/media/animation.gif" width="640" alt="Animation: equal blue caps grow around 62 points on a sphere until the last uncovered spots vanish, all at the same moment."></a>

How small can equal round caps be if a given number of them must cover a sphere? [Sloane's tables](https://cohn.mit.edu/sloane/), maintained by Henry Cohn, list the best arrangements found so far. On 24 December 2026 they included six from this project. Four of them, for 62, 63, 81 and 96 caps, were still listed on 30 December 2026. For 65 and 67 caps, the tables now list better arrangements by [Arun Kishore Ramakrishnan](https://github.com/arunkishore/sphere-coverings).

The improvements are small, below 0.04 % of the radius, and the arrangements are not claimed to be optimal. The listing is an external record and not a peer review. [Explanation](notes/sphere-coverings/) · [Publication](https://doi.org/10.5281/zenodo.25584157)

## Selected research claims

These results need different kinds of scrutiny, because the evidence for them differs.

| Claim | Evidence available |
|---|---|
| **[The index conjecture of Loewner and Titus](https://doi.org/10.5281/zenodo.25788400)**: if f is a real-valued real-analytic function of two variables and ∂ⁿf/∂z̄ⁿ has an isolated zero, then the index of this zero is at most n, as Loewner conjectured around 1950. The case n = 2 is Hamburger’s theorem. According to the note, one step of the proof that Titus published in 1973 is not correct in general. | Written proof without a computer; a small program tests three of its statements on examples, in exact arithmetic |
| **[Harmonic interpolation](https://doi.org/10.5281/zenodo.25787580)**: in the upper half-space of every dimension from 3 on, a sequence of points can be separated and satisfy the Carleson condition without being interpolating for the bounded harmonic functions. Carleson and Garnett left this question open in 1975. | Written proof without a computer; two small programs only recompute numerical examples |
| **[Arnold’s conjecture on polynomial landscapes](https://doi.org/10.5281/zenodo.25790013)** (2010): among the topological types of Morse functions on the sphere with T = 2k(k − 1) saddles, the share that is realised by polynomials of degree 2k tends to 0 as k grows. | Written proofs without a computer; they use a known bound of Milnor |
| **[Two questions of Huh on matroids](https://doi.org/10.5281/zenodo.25789512)** (2014): a matroid of rank 3 with 13 points has a characteristic polynomial that is not that of any matroid representable over a field; and the Steiner system S(3,6,22) is not representable over any field but is determined, among simple matroids, by its characteristic polynomial. | Written proofs without a computer; a small program tests the first example for all fields with at most 11 elements |
| **[Gromov's angular spread conjecture](https://doi.org/10.5281/zenodo.25776495)** (2022) fails in every dimension from 3 on, as printed in the main text. In dimension 3 a polytope with 12 triangular faces is a counterexample. For simple polytopes, dimensions 3 to 116 remain open, and so does the version suggested by a footnote. An [illustrated page](notes/angular-spread/) explains the earlier examples from dimension 6 on. | Written proof, short in dimension 3; explicit examples in dimensions 3 to 6, checked by programs |
| **[A short proof of Hamburger's theorem](https://doi.org/10.5281/zenodo.25777555)**: on an analytic surface, an isolated umbilic has index at most 1. The theorem dates from 1940–41; as far as we know, only this short proof is new. | Written proof of less than three pages, without a computer |
| **[The Torelli group](notes/torelli-group/)** of a closed orientable surface of genus g ≥ 3 needs exactly (4g³ − g)/3 generators, which answers a question of Johnson (1983). | Written proof; the algebraic part of one step is checked in Lean, the rest is not |
| **[The Shearer–Kleitman conjecture](notes/orthogonal-chains/)** (1979) on orthogonal chain decompositions holds for all sufficiently large n. | Written proof, without a computed bound on n; a program checks only the separate cases n = 14 and 15 |
| **[Welsh’s conjecture on the number of bases](https://doi.org/10.5281/zenodo.25647666)** (1969), as corrected by Mayhew and Royle: for every size and rank, each number from 1 up to the maximum is the number of bases of some matroid, with a single exception. For large sizes compared with the rank, A. Vázquez Velasco proved this earlier. | Written proof with finite checks by programs; a second, complete proof in Lean, which the computer checks in about 20 minutes |
| **[The 4-move conjecture](notes/four-move-3-bridge-knots/)** (1979) holds for all 3-bridge knots. | Written proof; its finite facts are checked by a program |
| **[Travelling tournaments](notes/sports-schedules/)**: schedules with the fewest possible trips for 18, 24, 30 and 36 teams and, among mirrored schedules, for 26, 32 and 38, if all distances are equal and no team plays more than three home or away games in a row. | Explicit schedules; lower bounds by a written proof with certificates that programs check |

## Short films

Five films introduce five of the notes in plain English, in about a minute and a half each. They illustrate the claims and do not prove them. The voice is AI-generated. The [spoken words](videos/README.md) are available, too.

<table>
<tr>
<td width="50%" valign="top"><video src="https://github.com/user-attachments/assets/83ea258d-49fe-4ed5-878b-a28ba9378f6f" controls></video><br><b>The season with the fewest trips</b> (1:38)<br>18 teams all visit each other. How few trips can the whole league manage? <a href="notes/sports-schedules/">Read&nbsp;more</a></td>
<td width="50%" valign="top"><video src="https://github.com/user-attachments/assets/101b137c-227a-4fcd-8958-502d4db5664b" controls></video><br><b>Fire stations on a planet</b> (1:30)<br>Where should 62 fire stations stand, so that no house is too far away? <a href="notes/sphere-coverings/">Read&nbsp;more</a></td>
</tr>
<tr>
<td width="50%" valign="top"><video src="https://github.com/user-attachments/assets/924e5159-110e-4b83-a2ff-8a78f301b7a3" controls></video><br><b>Can every knot be undone?</b> (1:21)<br>Cut, twist, glue: one trick that may undo every knot. <a href="notes/four-move-3-bridge-knots/">Read&nbsp;more</a></td>
<td width="50%" valign="top"><video src="https://github.com/user-attachments/assets/1dbda738-ba2e-45a0-a4a6-4278a0ff49db" controls></video><br><b>The shortest billiard path</b> (1:26)<br>On a strange table, is there anything shorter than straight across and back? <a href="notes/billiards-constant-width/">Read&nbsp;more</a></td>
</tr>
<tr>
<td width="50%" valign="top"><video src="https://github.com/user-attachments/assets/c081da23-c971-401b-9afe-2337cefe7d04" controls></video><br><b>Can any shape beat the cube?</b> (1:40)<br>An arrow walks over a cube. Can another shape force it to turn even more? <a href="notes/angular-spread/">Read&nbsp;more</a></td>
<td width="50%"></td>
</tr>
</table>

## All publications

Zenodo holds the official version of every note. Each title links to its record, with the text, the programs and the data. The sentences state what each note claims.

### Discrete and convex geometry

| Publication | Claim |
|---|---|
| [Improved best-known coverings of the sphere by N equal caps for 6 values of N: exact certificates and verification programs](https://doi.org/10.5281/zenodo.25584157)<br>[Explanation and animation](notes/sphere-coverings/) | Arrangements of 62, 63, 65, 67, 81 and 96 equal caps that cover the sphere, with smaller caps than the best ones listed on 23 December 2026. They are not claimed to be optimal. |
| [The angular spread of a convex polytope can exceed π: counterexamples to a conjecture of Gromov](https://doi.org/10.5281/zenodo.25610877)<br>[Explanation and animation](notes/angular-spread/) | Counterexamples in every dimension from 6 on to Gromov’s conjecture that the angular spread of a convex polytope is at most π, as printed in the main text of the arXiv version. The dimensions 3 to 5 are treated in the next note. The version suggested by a footnote remains open. |
| [Convex polytopes in dimension three with angular spread greater than π: counterexamples to a conjecture of Gromov](https://doi.org/10.5281/zenodo.25776495)<br>version 2 ([version 1](https://doi.org/10.5281/zenodo.25772736)) | The same conjecture fails in every dimension from 3 on. In dimension 3 a polytope with 12 triangular faces is a counterexample. For simple polytopes, dimensions 3 to 116 remain open, and so does the version suggested by a footnote. |
| [A spherical cap that cuts a prescribed fraction off two measures](https://doi.org/10.5281/zenodo.25786202) | For any two probability measures on a sphere of dimension at least 2 that vanish on single points and on the boundaries of all spherical caps, and for every number α between 0 and 1, some spherical cap has the measure α for both. This answers a question of Akopyan (2020). |
| [Shortest billiard trajectories in bodies of constant width](https://doi.org/10.5281/zenodo.25591494)<br>[Explanation and animation](notes/billiards-constant-width/) | In a body of constant width, in any dimension, every shortest closed billiard trajectory (with bounces at corners allowed) runs back and forth between two points. The case of the plane was known. |
| [Normal angles and the combinatorial spread of convex polytopes: on a conjecture of Gromov](https://doi.org/10.5281/zenodo.25647656)<br>version 2 ([version 1](https://doi.org/10.5281/zenodo.25590618)) | A bound that Gromov conjectured for simple polytopes: if opposite sides are many steps apart, the polytope hardly bends at some of its faces. For faces of codimension 2, Gromov proved it for all convex polytopes; for faces of lower dimension, general polytopes satisfy only a weaker bound. |
| [Convex polyhedra with many faces and dihedral angles at most 120° − ε are needles](https://doi.org/10.5281/zenodo.25590370) | For fixed ε > 0, a convex polyhedron with sufficiently many faces, all of whose dihedral angles are at most 120° − ε, must be long and extremely thin. This concerns a question of Gromov. |
| [Convex bodies homothetic to one of their illumination bodies](https://doi.org/10.5281/zenodo.25590795) | In every dimension from 3 on, some smooth bodies other than ellipsoids are homothetic to one of their illumination bodies. This contradicts one part of a conjecture of Werner and Ye (2011). |
| [On a conjecture of Bezdek and Lángi about arrangements of great circles](https://doi.org/10.5281/zenodo.25586756) | The arrangements of 5, 6, 9 and 15 great circles that leave room for the largest equal caps in all pieces of the sphere. The cases 6, 9 and 15 were conjectured by K. Bezdek and Z. Lángi. |
| [Extremal distributions of seven and eight great circles](https://doi.org/10.5281/zenodo.25589639) | The same question for 7 and 8 great circles: two optimal arrangements for 7 circles, and one for 8. |
| [Improved bounds for the sausage catastrophe in dimension four](https://doi.org/10.5281/zenodo.25589633) | In dimension four, a compact cluster of equal balls has a convex hull of smaller volume than a straight row for 326,277 balls and for every number from 327,781 on. |
| [Periodic tilings and tiles with forbidden symmetries](https://doi.org/10.5281/zenodo.25647659)<br>version 2 ([version 1](https://doi.org/10.5281/zenodo.25593610)) | A doubly periodic tiling of the plane by polygons, with finitely many tiles per period, cannot consist only of tiles with five-fold, seven-fold or higher rotational symmetry. For other tilings, the question remains open. |

### Topology: knots, strings and surfaces

| Publication | Claim |
|---|---|
| [The minimal number of generators of the Torelli group](https://doi.org/10.5281/zenodo.25612273)<br>[Explanation and animation](notes/torelli-group/) · version 2 ([version 1](https://doi.org/10.5281/zenodo.25591868)) | For g ≥ 3, the smallest number of generators of the Torelli group of a closed orientable surface of genus g is (4g³ − g)/3. Johnson proved the case g = 3 and asked about the others in 1983. |
| [The 4-move conjecture for 3-bridge knots](https://doi.org/10.5281/zenodo.25593321)<br>[Explanation and animation](notes/four-move-3-bridge-knots/) | Every 3-bridge knot can be untied by 4-moves. Nakanishi conjectured this for all knots in 1979; the general case remains open. |
| [Two conjectures of Przytycki on oriented 3-bridge links](https://doi.org/10.5281/zenodo.25596352) | Every oriented 3-bridge link can be turned into a trivial link by adding or removing three half twists of parallel strands or four half twists of antiparallel strands. Przytycki conjectured this for all oriented links in 1986; as far as we know, the general case remains open. |
| [Turaev's group of open virtual strings is not abelian](https://doi.org/10.5281/zenodo.25584149) | When open virtual strings are joined end to end, the order matters, even up to cobordism. This answers a question of Turaev (2004). |
| [Slice flat knots with at most eight crossings](https://doi.org/10.5281/zenodo.25589635) | Of the 1,289,741 non-trivial flat knots with at most eight crossings, exactly 42,168 are slice (reversed and mirrored copies count as one). |

### Analysis: functions and analytic surfaces

| Publication | Claim |
|---|---|
| [The index conjecture of Loewner and Titus for real-analytic functions](https://doi.org/10.5281/zenodo.25788400) | If f is a real-valued real-analytic function of two variables and ∂ⁿf/∂z̄ⁿ has an isolated zero, then the index of this zero is at most n, as Loewner conjectured around 1950; the case n = 2 is Hamburger’s theorem on umbilic points. According to the note, one step of the proof that Titus published in 1973 is not correct in general. |
| [Separation and the Carleson condition do not characterize harmonic interpolating sequences in higher dimensions](https://doi.org/10.5281/zenodo.25787580) | In the upper half-space of every dimension from 3 on, a sequence of points can be separated and satisfy the Carleson condition without being interpolating for the bounded harmonic functions. Whether these two necessary conditions are sufficient, as they are in the half-plane, was left open by Carleson and Garnett in 1975. |
| [Polynomial landscapes are rare: a conjecture of Arnold on Morse functions](https://doi.org/10.5281/zenodo.25790013) | Among the topological types of Morse functions on the sphere with T = 2k(k − 1) saddles, the share that is realised by polynomials of degree 2k tends to 0 as k grows, as Arnold expected in 2010. Up to factors that are exponential in T, the number of polynomial types is the square root of the number of all types. |
| [A short proof of Hamburger's theorem on umbilic points of analytic surfaces](https://doi.org/10.5281/zenodo.25777555) | On an analytic surface, an isolated umbilic has index at most 1. The theorem dates from 1940–41; as far as we know, only this short proof is new. |

### Graph theory

| Publication | Claim |
|---|---|
| [Tutte's 3-flow conjecture for graphs of treewidth at most five](https://doi.org/10.5281/zenodo.25775877) | Every 4-edge-connected graph of treewidth at most 5 has a nowhere-zero 3-flow. Tutte’s conjecture of 1972, without a bound on the treewidth, remains open. |
| [The Matthews–Sumner conjecture for graphs of treewidth at most seven](https://doi.org/10.5281/zenodo.25611706)<br>[Explanation and animation](notes/claw-free-treewidth-7/) | Every 4-connected claw-free graph of treewidth at most 7 has a Hamiltonian cycle. Matthews and Sumner conjectured this without a bound on the treewidth in 1984; that remains open. |
| [Thomassen's line graph conjecture for treewidth at most seven](https://doi.org/10.5281/zenodo.25595468)<br>version 2 ([version 1](https://doi.org/10.5281/zenodo.25590046)) | Every 4-connected line graph of a simple graph has a Hamiltonian cycle if its treewidth is at most 7. Thomassen’s conjecture of 1986, without such a bound, remains open. |
| [A second Hamiltonian cycle in graphs of minimum degree four and small carving width](https://doi.org/10.5281/zenodo.25590134) | In a simple graph with minimum degree at least 4 and carving width at most 6, a Hamiltonian cycle is never the only one. Sheehan’s conjecture of 1975 for all 4-regular graphs remains open. |
| [Berge–Fulkerson covers of cubic graphs of small carving width](https://doi.org/10.5281/zenodo.25584151) | Every bridgeless cubic graph of carving width at most 6 has six perfect matchings that together contain every edge exactly twice. The Berge–Fulkerson conjecture, without such a bound, remains open. |

### Combinatorics and scheduling

| Publication | Claim |
|---|---|
| [The Shearer–Kleitman conjecture on orthogonal chain decompositions holds for all sufficiently large n](https://doi.org/10.5281/zenodo.25614429)<br>[Explanation and animation](notes/orthogonal-chains/) · version 2 ([version 1](https://doi.org/10.5281/zenodo.25610666)) | For n = 14, n = 15 and all sufficiently large n, the subsets of an n-element set have ⌊n/2⌋ + 1 pairwise orthogonal decompositions into the smallest possible number of chains, as Shearer and Kleitman conjectured in 1979. Between 16 and a large, not computed bound, this remains open. |
| [Many pairwise orthogonal chain decompositions of the Boolean lattice](https://doi.org/10.5281/zenodo.25593969) | Explicit decompositions that settle the same conjecture for every n up to 13, and at least seven such decompositions for every n from 192 on. |
| [The possible numbers of bases of a matroid](https://doi.org/10.5281/zenodo.25647666)<br>version 2 ([version 1](https://doi.org/10.5281/zenodo.25587724)) | For every size and rank, each number from 1 up to the maximum is the number of bases of some matroid, with a single exception. This is Welsh’s conjecture (1969) as corrected by Mayhew and Royle. A complete formal proof in Lean is included. |
| [A matroid whose characteristic polynomial is not that of any representable matroid](https://doi.org/10.5281/zenodo.25789512) | There is a matroid of rank 3 with 13 points whose characteristic polynomial is not that of any matroid representable over a field, and there is one, the Steiner system S(3,6,22), that is not representable over any field but is determined, among simple matroids, by its characteristic polynomial. This answers two questions of Huh (2014). |
| [A better lower bound and optimal schedules for the constant-distance Travelling Tournament Problem](https://doi.org/10.5281/zenodo.25589629)<br>[Explanation and animation](notes/sports-schedules/) · version 2 ([version 1](https://doi.org/10.5281/zenodo.25584155)) | Schedules with the fewest possible trips for 18, 24, 30 and 36 teams and, among mirrored schedules, for 26, 32 and 38 teams, if all distances are equal and no team plays more than three home or away games in a row. |

### Matrices, differential equations and spectra

| Publication | Claim |
|---|---|
| [Matrices whose powers are P-matrices: a parity law, two negative answers, and the main question for real matrices up to order 7](https://doi.org/10.5281/zenodo.25611560) | If all powers of a real matrix of order at most 7 are P-matrices, then all its eigenvalues are positive. Order 8 is treated in the next note; from order 9 on, this question from 1986 is open as far as we know, because Xie (2026) found a gap in a proof published in 2024. |
| [Real matrices with P-matrix powers: all eigenvalues are positive up to order 8](https://doi.org/10.5281/zenodo.25785759) | If all powers of a real matrix of order at most 8 are P-matrices, then all its eigenvalues are positive; the same holds for real matrices of every order with at most four positive eigenvalues. In general, this question from 1986 remains open for real matrices from order 9 on. |
| [The probability that a random linear differential equation is stable](https://doi.org/10.5281/zenodo.25593740) | For linear differential equations whose constant coefficients are drawn independently from the standard normal distribution, the probability of stability at least halves when the order grows by one. An asymptotic formula describes large orders. This answers two questions of Gasull (2021). |
| [Isospectral drums with four-sided tiles](https://doi.org/10.5281/zenodo.25591480)<br>[Explanation and animation](notes/isospectral-drums/) | Two pairs of non-congruent polygons with the same Dirichlet and Neumann spectra, each made of 15 copies of a four-sided tile that are glued along all four sides. |

## How to check the work

- **Read a proof.** Each illustrated page explains the main idea, says what is not claimed, credits earlier work, and ends with two or three questions for an expert. An answer to one of them is the quickest way to help.
- **Check the formal proof.** The [note on matroids](https://doi.org/10.5281/zenodo.25647666) contains a complete proof in Lean. What needs a reader there is only the statement: does it say what the conjecture says?
- **Run a program.** Each illustrated page gives the command, the expected output and the time. Most checks take seconds; the longest take minutes.
- **Compare the files.** `python3 tools/check_against_zenodo.py` compares the files here with a stored list of the checksums on Zenodo; with `--live` it asks Zenodo itself.

Except for that formal proof, programs check only the finite parts of an argument. They do not replace a reader.

## Corrections

Please [open an issue](../../issues) if you find a mistake or know of earlier work that is missing. One sentence is enough, and you do not have to be sure. Corrected notes appear as new versions on Zenodo, and all corrections are listed in [AI-DISCLOSURE.md](AI-DISCLOSURE.md#mistakes).

## About this project

Sami Bouchebaba, who is not a mathematician, chose the goals, directed the AI systems and decided what to publish. Claude (Anthropic) found most of the results and wrote most of the notes and programs. GPT-6.3 Astra (OpenAI) was a second reader and checker; it also supplied some arguments and, for the note on Berge–Fulkerson covers, the published proof and the checking program. Reading by AI systems is not peer review: both can miss the same gap. [AI-DISCLOSURE.md](AI-DISCLOSURE.md) says what each system did for each illustrated note.

## Citation and licence

Please cite the single note with its DOI, not this repository. For example:

> Sami Bouchebaba, *The 4-move conjecture for 3-bridge knots*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25593321

Everything here may be used and changed under [CC BY 4.0](LICENSE) if you name the author; [LICENSES.md](LICENSES.md) lists the exceptions.
