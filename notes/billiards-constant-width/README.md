# Shortest billiard paths in bodies of constant width

This page explains the note [*Shortest billiard trajectories in bodies of constant width*](zenodo/shortest_billiard_trajectories.pdf) (PDF, 6 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25591494). As far as we know, no human expert has read the note.

**Claim.** In a body of constant width, in any dimension, no closed billiard path is shorter than two widths. (In the plane this was known.)

[![Animation: a rounded triangle that has the same width in every direction. A ball runs straight across and back, and its path is laid out as a gold bar, 2 widths long; a white line marks this length. A path with three bounces gives a longer bar, 2.34. Then the shape turns and becomes a slice of a solid. A path with four bounces in this solid gives the longest bar, 2.58.](media/animation.gif)](media/animation.mp4)

**What you see:** three closed billiard paths, each laid out as a bar; the white line marks 2 widths. Small white lines and discs show the wall at each bounce. The flat shape is also a slice of the solid, and the path with four bounces does not lie in one plane. Simplified: these are three computed examples, not from the note, and more than three dimensions cannot be drawn. The film illustrates the result; it does not prove it. (Click it for the video.)

**Video with sound (1:26), in plain English:** The shortest billiard path · [the words](../../videos/README.md#the-shortest-billiard-path)

https://github.com/user-attachments/assets/1dbda738-ba2e-45a0-a4a6-4278a0ff49db

## The question

A billiard ball leaves the edge of the table at the same angle at which it came. If it returns to its starting point in the starting direction, it repeats the same way for ever: a closed path. **How short can a closed path be?**

The note studies tables of *constant width*: equally wide in every direction, like a circle, or like the [British 50p coin](https://en.wikipedia.org/wiki/Curve_of_constant_width), which is not round. There the ball can run straight across and back, and this closed path is two widths long. Is a path with more bounces ever shorter?

For flat tables the answer is no; this goes back to 1989. But a ball can also fly inside a solid, and the question makes sense in any dimension. From dimension three on, it was [asked in 2014](https://doi.org/10.4171/OWR/2014/40) and later [stated as a conjecture](https://arxiv.org/abs/2204.06209).

## The result

> **Claim.** In every convex body of constant width, in any number of dimensions, the shortest closed billiard paths run back and forth between two points. They are two widths long, and every closed path with more bounces is longer.

(*Convex* means: without dents. A bounce at a corner is allowed if it obeys the law for some plane that touches the body there.)

The note contains more, for specialists:

- **Theorem 1.** The same is true for every convex body that is an intersection of balls whose radius is the smallest width of the body.
- **Theorem 2 and Corollary 1.** A formula for D. Tsodikovich's *billiard product* in every dimension. With Theorem 1 it shows that all bodies of constant width reach the value 16; Tsodikovich had proved that this is the maximum and that no other body reaches it.
- **Theorem 3.** A proof of a [conjecture of D. Bezdek and K. Bezdek](https://arxiv.org/abs/1110.4324) (2009) on rounded disk-polygons in the plane.

## The main idea

1. Let the ball run with speed 1 and look at its velocity, an arrow of length 1; the ball comes back to its start, so the average arrow is zero.
2. The length of the path is a sum of *costs*, one for each bounce, and a cost depends only on the change of the arrow and on the body.
3. Costs obey the triangle inequality, so the four changes between any four moments cost together at most the length of the path.
4. The new step is the choice of these moments: a random one, the one half a round later, and a random one in each half. Because the average arrow is zero, the squares of the four changes add up to 8 on average, and so to at least 8 for some choice.
5. At constant width, a change and its opposite cost together the width times the size of the change; with the Cauchy–Schwarz inequality, "at least 8" then gives "at least two widths".

Back and forth is the limiting case: two changes of size 2, and 2² + 2² = 8. A closer look shows that paths with more bounces are longer.

## Proved by hand / by computer

**By hand:** everything. For constant width the proof takes about one and a half pages: the paragraph before (2) on page 1, Section 2, and parts of Section 3.

**By computer:** nothing.

## Check it yourself

Checking this proof means reading. Start with "Idea of the proof" on page 2.

There is also a small experiment with the solid of the film; it is not part of the note. Download the repository (green button *Code* on its main page, then *Download ZIP*), unpack it, open a terminal in the folder `notes/billiards-constant-width`, and run (Python 3.8 or later, nothing else is needed):

```
python3 animation/paths.py
```

It takes 5 seconds on an Apple M1 Max (tested on macOS with Python 3.9 and 3.12) and prints:

```
The paths of the film (1 is the width of the solid)
  2 bounces: length 2.000000, largest error in the law of reflection 4e-16
  3 bounces: length 2.338269, largest error in the law of reflection 7e-16
  4 bounces: length 2.584792, largest error in the law of reflection 3e-16
More closed paths in the solid, from 80 random starts each
  3 bounces: found  4 different lengths, the shortest of them 2.33827
  4 bounces: found  8 different lengths, the shortest of them 2.58479
  5 bounces: found 12 different lengths, the shortest of them 2.86807
  6 bounces: found 16 different lengths, the shortest of them 3.00075
None of them is as short as 2
```

The program starts at random, and it does not find all closed paths. It could find a counterexample, but it cannot show that there is none. (The tiny errors can differ on another computer.)

## What is not claimed

- **Other shapes.** In which convex bodies do the shortest closed paths have two bounces? Not in all: in a triangle with three equal sides, the path through the midpoints of the sides is only 1.73 times as long as the smallest width. In general this question of [S. Zelditch](https://doi.org/10.1007/PL00001633) (2000) is open.
- **Priority.** For three or more dimensions we know of no earlier proof, but our search (24 December 2026) may have missed something.

## Earlier work and credit

- **The plane:** [K. Bezdek and R. Connelly (1989)](https://doi.org/10.1080/00029890.1989.11972283), in the language of covering curves; see also [D. Bezdek and K. Bezdek (2009)](https://arxiv.org/abs/1110.4324) and [A. Balitskiy (2016)](https://arxiv.org/abs/1409.5782).
- **The question in higher dimensions:** A. Akopyan, A. Balitskiy, R. Karasev and A. Sharipova in a [report of 2014](https://doi.org/10.4171/OWR/2014/40) (page 2242), and [D. Tsodikovich (2024)](https://arxiv.org/abs/2204.06209), who also introduced the billiard product.
- **Another class of bodies:** [M. Ghomi (2004)](https://doi.org/10.1007/s00039-004-0458-7) proved that two bounces are best if the inscribed ball touches the wall at two opposite points.
- **One estimate of the proof:** the first part of inequality (6), for all bounces instead of four moments, is already in [public work of A. Kriebel](https://github.com/AlecKriebel/Math/pull/471) (3 October 2026, Attempt 4), which leaves the problem open.

The years are those of the journals; the complete list is in the note.

## Questions for an expert

1. **Is it new?** Do you know a proof for bodies of constant width in three or more dimensions, perhaps in another language: closed curves covered by a translate of a body (Corollary 2), or the Ekeland–Hofer–Zehnder capacity (Corollary 3)?
2. **Lemma 2** (pages 2 and 3, a third of a page) is the new step. Does each of the four changes really have the expected square 2? There a random arc, up to half a round long, is compared with the shorter arc between two random points.
3. **Equality** (page 4): is this part complete, also for bodies with corners?

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** As far as we know, no human expert has read the note, and it is not peer-reviewed. Anthropic's AI system Claude found the proofs and wrote the note; Sami Bouchebaba, who is not a mathematician and has not checked the mathematics, directed the work. A second AI system, OpenAI's GPT-6.3 Astra, refereed an earlier manuscript. It judged the proofs of Theorems 1 and 3 to be correct and found a gap in the definitions for Theorem 2, which was repaired. It then read the proofs that were rewritten later and asked for no changes. Another session of Claude checked the final text. Section 7 of the note and [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md) say more.

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25591494](https://doi.org/10.5281/zenodo.25591494). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the one file of the Zenodo record, [shortest_billiard_trajectories.pdf](zenodo/shortest_billiard_trajectories.pdf).

Not part of the publication:

- [paths.py](animation/paths.py) computes the shape, the solid and the paths of the film, and looks for more paths
- [scene.py](animation/scene.py) draws the film (`animations/render.sh billiards-constant-width ConstantWidth 18` in the main folder, [details](../../animations/README.md))

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *Shortest billiard trajectories in bodies of constant width*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25591494

```bibtex
@misc{bouchebaba2026billiards,
  author    = {Bouchebaba, Sami},
  title     = {Shortest billiard trajectories in bodies of constant width},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0},
  doi       = {10.5281/zenodo.25591494}
}
```
