# Cubes with bent faces

This page explains the note [*The angular spread of a convex polytope can exceed π: counterexamples to a conjecture of Gromov*](zenodo/angular_spread_of_polytopes.pdf) (PDF, 10 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25610877). As far as we know, no human expert has read the note.

**Claim.** In every dimension from 6 on, a conjecture of M. Gromov (2022) is false as it is printed in the main text of the paper on arXiv. The dimensions 3, 4 and 5 are treated in [a later note](https://doi.org/10.5281/zenodo.25776495): the conjecture fails there, too. A weaker version that Gromov may have meant later is open ([see below](#what-is-not-claimed)).

[![Animation: an arrow stands upright on a cube and walks over the top to the opposite side. It turns by 90 degrees at each of two edges, 180 degrees in total. Then every face of the cube is bent into a low pyramid, and the arrow walks back. The two big turns are smaller now, and it makes two small turns on a zigzag around the tip: 173.30 degrees in total. At the end four bars show the totals for the dimensions 3, 4, 5 and 6: 173.30, 176.92, 179.45 and 180.39 degrees. Only the last bar passes the line at 180 degrees.](media/animation.gif)](media/animation.mp4)

**What you see:** an arrow that always stands upright walks over a cube to the opposite side. It turns at every edge, and the bar adds up these angles: 180°. Then every face is bent into a low pyramid, and the arrow walks back. The two big turns (blue) are smaller now, but a zigzag around the tip adds small ones (gold). **In 3D this is not enough:** 173.30°. By symmetry, the other pairs of sides give the same number. The dimensions 4 to 6 cannot be drawn; the film only shows their computed totals, as bars cut at the left. It illustrates the result and does not prove it. (Click it for the video.)

**Video with sound (1:40), in plain English:** Can any shape beat the cube? · [the words](../../videos/README.md#can-any-shape-beat-the-cube)

https://github.com/user-attachments/assets/c081da23-c971-401b-9afe-2337cefe7d04

## The question

Take a body with flat faces and without dents, such as a cube, and walk on it from one face to another, across edges but never over a corner. At every edge your upright direction turns by some angle. The smallest possible sum of these angles is the *distance* of the two faces. Opposite sides of a cube have the distance 90° + 90° = 180°, or π in radians.

Other bodies can have many faces. We sort them into sides that lie around the body like those of a cube: left and right, front and back, top and bottom; in *n* dimensions there are *n* such pairs. The *angular spread* of the body is the largest distance that all pairs can have at the same time, with the best sorting. (Page 1 of the note has the exact definition.)

**Can it be larger than π?** Gromov proved in 2022 that it stays below a bound that depends only on the dimension, and conjectured that the best bound is π, the value of the cube.

## The result

The note claims a proof of this statement:

> **In every dimension *n* ≥ 6 there is a convex polytope with angular spread larger than π.**

(A convex polytope is a body as above, in any dimension.) It also contains:

- **An example in dimension 6** with 22,584 faces, described by only seven lists of six numbers (up to order and signs). Its angular spread is at least π + 0.0068, about 180.39°.
- **Very high dimensions:** for *n* ≥ 200,000 at least 3.55 is possible, about 203°.
- **Simple polytopes:** for *n* ≥ 117 there are examples in which only *n* faces meet at each corner. So the conjecture does not fail only because of complicated corners.

## The main idea

1. Bend all faces of the cube a little, and walk from the left side over the top to the right side.
2. At each of the two old edges, the arrows on both faces now lean towards each other, each by a small angle δ. So each big turn is smaller by 2δ: we lose 4δ.
3. On the top, the arrow leans to the left by δ at first and to the right by δ at the end. Swinging over directly would win back only 2δ.
4. But the creases run diagonally. Each small turn tilts the arrow equally strongly in all *n* − 1 directions of the top, and only one of them is the direction of our walk. So the way must zigzag, and by the theorem of Pythagoras the small turns add up to at least 2δ·√(*n* − 1).
5. This is more than 4δ if √(*n* − 1) is larger than 2, that is, from dimension 6 on.

This is exact only in the limit of very small bends. The note estimates the error and shows that no other way is shorter.

The bars in the film are for the bend 1/10 ([paths.py](animation/paths.py) computes them; only dimension 6 is in the note):

| Dimension | Faces | Angles on a shortest way (small ones: mean) | Total |
|---|---|---|---|
| 3 | 24 | 2 × 78.579° + 2 × 8.069° | 173.30° |
| 4 | 112 | 2 × 78.579° + 4 × 4.941° | 176.92° |
| 5 | 1,040 | 2 × 84.018° + 4 × 2.853° | 179.45° |
| 6 | 22,584 | 2 × 85.408° + 6 × 1.596° | **180.39°** |

## Proved by hand / by computer

**By hand**, in the note:

- all dimensions *n* ≥ 6, and the bound π + 0.0057 for the example (Sections 2 to 5);
- 3.55 for *n* ≥ 200,000 (Section 6);
- simple polytopes for all sufficiently large *n* (Section 7).

**By computer**, with exact numbers:

- simple polytopes for all *n* ≥ 117: a check of 116 lists of whole numbers (Section 7);
- a second check of the example in dimension 6, with all its faces. It gives the better bound π + 0.0068 (Section 8).

## Check it yourself

You need Python 3.8 or later. Download the repository (on its main page: Code, then Download ZIP), open a terminal in the folder `notes/angular-spread`, and run:

```
python3 zenodo/check_polytope.py &&
python3 zenodo/check_table.py &&
python3 zenodo/check_flat.py &&
python3 zenodo/check_flat2.py
```

This takes 4 seconds on an Apple M1 Max (tested on macOS with Python 3.9 and 3.12). The output, shortened:

```
facet with normal vector (80, 8, 0, 0, 0, 0): 9 vertices, 17 adjacent facets
...
22584 facets, 85980 pairs of adjacent facets
...
angular distance of opposite labels: at least pi + 0.00682377
PASS
...
```

Each program ends with `PASS`. The first one knows only the seven lists and computes all faces (facets), all neighbours and the shortest way. The second one repeats Section 5. The last two check the 116 lists with different methods. No program checks the general proofs in Sections 2 to 4, 6 and 7.

## What is not claimed

- **Dimensions 3, 4 and 5** are not covered by this note. [A later note](https://doi.org/10.5281/zenodo.25776495) (30 December 2026) shows that the conjecture fails there, too; in dimension 3 a polytope with 12 triangular faces is a counterexample. For simple polytopes, dimensions 3 to 116 remain open. Opposite sides of the bent cubes in the table are less than 180° apart there, and Section 9 of the note explains why small bends of a cube do not help for *n* ≤ 5, at least in first order.
- **The other version of the conjecture** is open. A footnote in version 2 of Gromov's paper on arXiv seems to replace the conjecture by a weaker one: the smallest turn at an edge, times the spread counted in steps, is at most π.
- **All dimensions together:** the note does not say whether one number bounds the angular spread in every dimension. Adiprasito and Mecenero ([December 2026](https://kaguprasetya.com/wp-content/uploads/2026/12/Gromov_s_Angular_Spread_Theorem-1.pdf)) also give counterexamples from dimension 6 on, and show that no single bound works for all dimensions.
- **Priority:** we know of no earlier counterexample (searched on 24 December 2026).

## Earlier work and credit

- **The theorem and the conjecture:** M. Gromov, *Convex polytopes, dihedral angles, mean curvature and scalar curvature*, Theorem 1.A and Conjecture 1.C ([arXiv](https://arxiv.org/abs/2207.13346), 2022; [journal](https://doi.org/10.1007/s00454-024-00657-7), 2024).
- **The request:** on 13 September 2026 K. Adiprasito [posted a short proof](https://kaguprasetya.com/2026/09/13/gromovs-angular-spread-theorem/) of a much better upper bound (π + *e* log *n* for *n* ≥ 8), expressed doubt about the constant π, and asked for a better bound or a counterexample. The bound uses an idea of [I. Izmestiev](https://arxiv.org/abs/0704.0349) (2010). The note answers the request and does not use the bound.

## Questions for an expert

1. **Which constant is meant?** Does the [journal version](https://doi.org/10.1007/s00454-024-00657-7) of Gromov's paper have the footnote to Conjecture 1.C, and what does it mean? We could read only the arXiv versions.
2. **Is the counting right?** The heart of the proof is half a page in Section 4 (pages 4 and 5): at least 2<sup>*m*</sup>(*p* + *p*′)/2 of the sign vectors satisfy (16).
3. **Does the example fit the definition?** Lemma 1 (page 3) shows that the bent cubes have the sides that Gromov's definition asks for.

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** As far as we know, no human expert has read the note, and it is not peer-reviewed. An AI system, Claude (Anthropic), found the proofs and wrote the note and the programs. Sami Bouchebaba, who directed the work, is not a mathematician and has not verified the mathematics. A second AI system, GPT-6.3 Astra (OpenAI), refereed an earlier manuscript and asked for repairs, which were made; then it checked the later changes. Page 10 of the note and [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md) say more.

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25610877](https://doi.org/10.5281/zenodo.25610877). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record.

| File | What it is |
|---|---|
| [angular_spread_of_polytopes.pdf](zenodo/angular_spread_of_polytopes.pdf) | the note |
| [check_polytope.py](zenodo/check_polytope.py) | computes the example in dimension 6 from its definition |
| [check_table.py](zenodo/check_table.py) | repeats the calculation in Section 5 |
| [check_flat.py](zenodo/check_flat.py), [check_flat2.py](zenodo/check_flat2.py), [flat_vectors.txt](zenodo/flat_vectors.txt) | two checks of the 116 lists for the simple polytopes, and the lists |
| [README.txt](zenodo/README.txt) | how to run the programs |

Not part of the publication: [paths.py](animation/paths.py) computes the table above (`python3 animation/paths.py`, 5 seconds; with `--save` it also writes [data.json](animation/data.json)), and [scene.py](animation/scene.py) draws the film (`animations/render.sh angular-spread BentCube 13.2` in the main folder, [details](../../animations/README.md)).

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *The angular spread of a convex polytope can exceed π: counterexamples to a conjecture of Gromov*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25610877
