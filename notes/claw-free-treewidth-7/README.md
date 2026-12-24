# Round trips in claw-free networks

This page explains the note [*The Matthews–Sumner conjecture for graphs of treewidth at most seven*](zenodo/matthews_sumner_treewidth_7.pdf) (PDF, 22 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25611706). As far as we know, no human expert has read the note.

[![Animation: a ring-shaped network of 24 blue points. A claw, that is, one point with three neighbours and no links among them, is laid on it in two places; each time two of its three toes are linked, shown in gold. Three points are taken away, and a light still runs through all the others. Then a gold round trip visits all 24 points, and the network opens until this trip is a circle.](media/animation.gif)](media/animation.mp4)

**What you see:** a network of 24 points that obeys two rules, and a round trip through all its points. At the end the same network is drawn with the trip as a circle; only the links matter. Simplified: this is an easy example, made by us, and the film tries the claw in only two of 168 places and takes away three points in only one of 2,024 ways (our program checks all). It illustrates the result; it does not prove it. (Click it for the video.)

## The question

A network has points, and some pairs of them are linked. A **round trip** follows the links, visits every point exactly once and returns to its start. Could two simple rules guarantee that there is one?

1. **No claws:** of any three neighbours of a point, at least two are linked with each other.
2. **4-connected:** there are at least five points, and the network stays in one piece if any three points are taken away.

M. M. Matthews and D. P. Sumner [conjectured in 1984](https://doi.org/10.1002/jgt.3190080116) that these two rules are always enough. **In general, this is still open.**

The second rule alone is not enough: link each of four points with each of five others, and there is no round trip.

## The result

The note claims:

> **Every network that obeys both rules and has treewidth at most 7 has a round trip.**

For specialists: every 4-connected claw-free graph of treewidth at most 7 is hamiltonian (Theorem 1, with a computer-assisted proof).

*Treewidth* at most 7 means that groups of at most 8 points, arranged like a tree, cover the network: every link lies inside a group, and the groups that contain the same point hang together. Such a network can be very long, but it must be narrow.

- **Our [earlier note](https://doi.org/10.5281/zenodo.25595468)** treats *line graphs*, a special kind of claw-free networks. The new theorem contains its result on round trips.
- **Theorem 3:** the conjecture for bounded treewidth and the *dominating cycle conjecture* for cubic graphs of bounded width imply each other, with explicit bounds.

## The main idea

1. By a theorem of Ryjáček, one can add links to a claw-free network, without changing whether it has a round trip, until it is a line graph: its points are the edges of another graph *H*, linked if they share an end.
2. It is then enough to find a closed walk in *H* that uses no edge twice and contains an end of every edge.
3. But the new links can make the treewidth as large as you like, so the note covers the original network with groups, as economically as possible. Then the groups that contain a given point form a path, because three ends would give a claw.
4. Each point of *H* is split into several, one for every place where such a path ends. After some repairs this gives a *cubic* graph (three edges at every point) that can be put together part by part, with never more than six edges leading out of a part.
5. What matters about a part is how a cycle can pass through it, and it is enough to know the worst parts: 3,728 small graphs. A computer checks that two of them, joined in any way that can occur, are never worse than some graph of the list.

## Proved by hand / by computer

**By hand:**

- the whole main idea except its last sentence (Sections 3 to 10 of the note; steps 1 and 2 use known theorems);
- for treewidth at most 5 the whole theorem (one argument is in the earlier note), and Theorem 3.

**By computer:**

- for treewidth 7: 37,043,260,132 ways to join two parts, and 96 last steps, checked by two C++ programs with different methods;
- for treewidth at most 6: a list of 29 graphs is enough, with 209,277 joins and 96 last steps; a Python program checks this, too.

## Check it yourself

You need Python 3.8 or later, a C++ compiler (macOS: the Xcode command line tools; Linux: g++ or clang) and 1 GB of free memory. Download or clone the repository, open a terminal in `notes/claw-free-treewidth-7`, and run:

```
python3 zenodo/check_small.py &&
c++ -O3 -std=c++17 zenodo/check_columns.cpp -o /tmp/check_columns &&
/tmp/check_columns zenodo/pieces_w6_short.txt 6
```

This takes about 90 seconds on an Apple M1 Max (tested on macOS with Python 3.9 and 3.12). The output, shortened:

```
...
PASS
W = 6
pieces with 4 ports                                    4
pieces with 5 ports                                   27
pieces with 6 ports                                 3697
...
joins                                        37043260132
...
closings with K2                                      96
...
failures                                               0
PASS
```

The first `PASS` is for treewidth at most 6, the second one for treewidth 7. For the other method, write `check_groups` instead of `check_columns` (two minutes). No `PASS` says anything about the part that is proved by hand, about 16 pages.

## What is not claimed

- **The general conjecture.** It is open. If the note is right, a counterexample must have treewidth at least 8. We have not tried treewidth 8; it would need a new list.
- **Paths.** The note does not claim that any two points are the ends of a path through all points.

## Earlier work and credit

- **Step 1:** [Z. Ryjáček (1997)](https://doi.org/10.1006/jctb.1996.1732). It follows that the conjecture is equivalent to that of [C. Thomassen (1986)](https://doi.org/10.1002/jgt.3190100308) on line graphs. **Step 2:** [F. Harary and C. St. J. A. Nash-Williams (1965)](https://doi.org/10.4153/CMB-1965-051-3).
- **Cubic graphs:** [H. Fleischner and B. Jackson](https://doi.org/10.1016/S0167-5060(08)70458-8) showed that the dominating cycle conjecture, due to P. Ash and B. Jackson, is equivalent, too.
- **Known for any treewidth:** claw-free networks that are 7-connected ([S. Zhan, 1991](https://doi.org/10.1016/0012-365X(91)90401-M), with step 1), or 5-connected with at least six links at every point ([T. Kaiser and P. Vrána, 2012](https://arxiv.org/abs/1009.3754)).

Apart from our earlier note on line graphs, we know of no earlier proof of Theorem 1 (searched on 24 December 2026).

## Questions for an expert

1. **Is it new?** Does the theorem, even for treewidth 5 or 6, follow quickly from known results?
2. **Lemma 11** (page 8): at a vertex of degree at least 6, two edges can be split off without creating a small edge cut, or the closed walk that we need exists already. Is this known? The proof takes two pages.
3. **Lemma 14, step (f)** (page 16, less than a page): do the exchanges always come to an end? One of the AI readers found this unclear in an earlier manuscript, and it was rewritten.

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status on 24 December 2026.** As far as we know, no human expert has read the note, and it is not peer-reviewed. An AI system, Anthropic's Claude, found the proof and wrote the note and the programs under the direction of the author, who is not a mathematician and has not verified the mathematics. A second one, OpenAI's GPT-6.3 Astra, refereed an earlier manuscript and asked for corrections, which were made; it then read the final text, found no gap, and ran our two programs for treewidth 7. Two other sessions of Claude read the proofs and checked the finite part with their own programs. More is in Section 14 of the note and in [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25611706](https://doi.org/10.5281/zenodo.25611706). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record:

| File | What it is |
|---|---|
| [matthews_sumner_treewidth_7.pdf](zenodo/matthews_sumner_treewidth_7.pdf) | the note |
| [pieces_w4.txt](zenodo/pieces_w4.txt), [pieces_w5.txt](zenodo/pieces_w5.txt), [pieces_w6_short.txt](zenodo/pieces_w6_short.txt) | the lists of 4, 29 and 3,728 parts |
| [check_small.py](zenodo/check_small.py) | the check for treewidth at most 6 |
| [check_columns.cpp](zenodo/check_columns.cpp), [check_groups.cpp](zenodo/check_groups.cpp) | two checks for treewidth 7, with different methods |
| [extra_tests.py](zenodo/extra_tests.py) | tests of two lemmas and of the examples in Section 12 (6 seconds) |
| [check_log.txt](zenodo/check_log.txt), [README.txt](zenodo/README.txt) | complete outputs; how to run the programs |

The film (`media/`, `animation/`) is not part of the publication. Its network is a small relative of the examples in Section 12 of the note; `python3 animation/network.py` checks both rules, the trip and treewidth at most 6. To draw the film again, run `animations/render.sh claw-free-treewidth-7 ClawFree 15.3` in the main folder ([details](../../animations/README.md)).

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *The Matthews–Sumner conjecture for graphs of treewidth at most seven*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25611706

```bibtex
@misc{bouchebaba2026matthewssumner,
  author    = {Bouchebaba, Sami},
  title     = {The {Matthews--Sumner} conjecture for graphs of treewidth at most seven},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0},
  doi       = {10.5281/zenodo.25611706}
}
```
