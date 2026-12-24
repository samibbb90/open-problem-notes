# Splitting all subsets into chains

This page explains the note [*The Shearer–Kleitman conjecture on orthogonal chain decompositions holds for all sufficiently large n*](zenodo/shearer_kleitman_large_n.pdf) (PDF, 19 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25614429). As far as we know, no human expert has read the note.

[![Animation: the 16 subsets of {1, 2, 3, 4} stand in five rows, and thick blue lines join them to 6 growing chains. Two more pictures appear beside this one, with the same sets in other chains. Twice, the sets of one chain turn gold; in the other two pictures they lie on different chains. Then the set 124 is joined to 14, 24 and 12, one in each picture, so nothing is left for a fourth way.](media/animation.gif)](media/animation.mp4)

**What you see:** the 16 subsets of {1, 2, 3, 4}, split into 6 growing chains in three ways; 124 means {1, 2, 4}, and ∅ is the empty set. Every line adds one element, and the thick lines are the chains. Gold sets that share a chain in one picture lie on different chains in the other two. Later, coral marks the partners of 124 that are already used. Simplified: this is the known case n&nbsp;=&nbsp;4; the note is about enormous n. The film illustrates the question; it does not prove the result. (Click it for the video.)

## The question

Take all subsets of the set {1, 2, ..., n}. A *chain* is a row of subsets in which each one contains the one before, for example ∅, {1}, {1, 2}, {1, 2, 3}. Now split all subsets into as few chains as possible. This takes as many chains as there are subsets of the middle size ⌊n/2⌋ (half of n, rounded down); for n&nbsp;=&nbsp;4 these are 6.

Two such ways are *orthogonal* if no two subsets that share a chain in one way share a chain in the other. **How many ways can we find, any two of them orthogonal?**

More than ⌊n/2⌋ + 1 are impossible: a subset with one element more than the middle size (in the film: 124) contains only ⌊n/2⌋ + 1 subsets of the middle size, and every way must put it into a chain with a different one of them. J. Shearer and D. J. Kleitman conjectured in 1979 that ⌊n/2⌋ + 1 ways always exist.

## The result

The note claims:

> **There is a number n₀ such that ⌊n/2⌋ + 1 pairwise orthogonal ways exist for every n ≥ n₀, even or odd.**

The number n₀ is not computed. It is astronomically large (one estimate in the proof needs n > 10<sup>8000</sup>), so the theorem says nothing about any concrete n. **The conjecture itself, for all n, is still open:**

| n | Are there ⌊n/2⌋ + 1 ways? | Source |
|---|---|---|
| 1 to 7 | yes, by computer | Däubel, Jäger, Mütze and Scheucher (2019) |
| 8 to 13 | yes, by computer | our earlier note (see below) |
| 14 and 15 | yes, by computer | [two files](#status-version-files-citation) in this folder |
| from 16 up to n₀ | **open** | |
| from n₀ on | yes, if the proof is right | Theorem 1 of this note |

**The earlier note,** [*Many pairwise orthogonal chain decompositions of the Boolean lattice*](https://doi.org/10.5281/zenodo.25593969), is a separate publication. Its theorem for large n was weaker and is now replaced, but its computer results remain useful: besides n ≤ 13, they give at least 7 ways for every n ≥ 192.

## The main idea

1. All ways are built at the same time, from the middle size outwards: each step attaches the subsets of the next size to the chains.
2. Every way must use a different line to join a new subset, and the chains that this subset joins must not meet anywhere else.
3. Near the middle there is no spare room: for even n, one step must use every line between two sizes exactly once.
4. So the ways are divided into groups that stand in a row. Most lines get a random group, but a few may choose between two neighbouring groups.
5. This is the key step: now the exact conditions fall apart into separate problems, one for every gap in the row.
6. Each is a flow problem, like water in pipes: a solution in fractions, found by spreading random errors until they almost cancel out, gives a solution in whole numbers.
7. Every group is split again in the same way. After ten rounds the groups are tiny and chains rarely meet; in the last round, one common random choice at every subset avoids the few meetings that are left.

## Proved by hand / by computer

**By hand**, in the note:

- the theorem for all large n (Sections 3 to 10);
- more than ⌊n/2⌋ + 1 ways are impossible (Section 1).

**By computer:**

- the 8 ways for n = 14 and for n = 15, found with a SAT solver. The files contain all chains, so you need not trust the search.

## Check it yourself

You need Python 3.8 or later and nothing else. Download the repository (green button *Code*, then *Download ZIP*), unpack it, open a terminal in the folder `notes/orthogonal-chains`, and run:

```
python3 zenodo/check_families.py
```

This takes half a second (Apple M1 Max; tested on macOS with Python 3.9 and 3.12) and prints, shortened:

```
n = 14: 8 pairwise orthogonal decompositions into 3432 chains; 283436 pairs ..., all different
n = 15: 8 pairwise orthogonal decompositions into 6435 chains; 601599 pairs ..., all different
PASS
```

`PASS` means that each file contains 8 orthogonal ways. It says nothing about large n.

Two more programs also end with `PASS`: `python3 zenodo/test_lemmas.py` (1 second) tests three steps of the proof on small examples, and `python3 animation/find_family.py` (0.2 seconds) finds and checks the three ways in the film.

## What is not claimed

- Nothing for n from 16 up to n₀, and no value of n₀.
- Nothing about *symmetric* chain decompositions, in which every chain lies evenly around the middle size.
- We know of no earlier proof for large n (searched on 24 December 2026), but we may have missed something.

## Earlier work and credit

- **The smallest number of chains:** [N. G. de Bruijn, C. van Ebbenhorst Tengbergen and D. Kruyswijk (1951)](https://pure.tue.nl/ws/files/4373475/597494.pdf).
- **The conjecture,** and two ways for every n ≥ 2: [J. Shearer and D. J. Kleitman (1979)](https://doi.org/10.1002/sapm1979603271). We had no access to this paper and quote it from the next two.
- **Three ways** for every n ≥ 24: [H. Spink (2019)](https://arxiv.org/abs/1706.08545), who writes that the conjecture had been checked up to n&nbsp;=&nbsp;4.
- **Three ways for n ≥ 4, four for n ≥ 60,** and the conjecture for n ≤ 7: [K. Däubel, S. Jäger, T. Mütze and M. Scheucher (2019)](https://arxiv.org/abs/1810.09847). Their Figure 1 shows three orthogonal ways for n&nbsp;=&nbsp;4.
- **Exact splitting with flows:** closest to step 5 is a construction of [V. Jain and H. T. Pham (2024)](https://arxiv.org/abs/2212.06109), Section 3.2, with one fixed group in place of the neighbour; see also [Kang, Kelly, Kühn, Methuku and Osthus (2023)](https://arxiv.org/abs/2206.14472). One problem for every gap in a row is a well-known idea in image analysis ([J. Darbon and M. Sigelle, 2006](https://doi.org/10.1007/s10851-006-8803-0)).

## Questions for an expert

1. **Section 6 up to Lemma 4** (pages 8 to 10) is the main tool and can be read alone. Is the exact splitting along a row of groups right, and is it already known?
2. **Section 10** (pages 16 and 17): the flows depend on the whole network, and still the Lovász local lemma is used in every round. This needs (10.1): each bad event depends on at most a fixed power of n random choices. Is that right?
3. **Is it new?** Do you know a bound by others that grows with n? Does the paper of 1979 state the conjecture for all n ≥ 1?

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** The note is not peer-reviewed, and as far as we know, no human expert has read it. AI systems (Anthropic's Claude) found the proof and wrote the note and the programs; Sami Bouchebaba, who is not a mathematician, directed the work. A second AI system, GPT-6.3 Astra (OpenAI), refereed the manuscript in three sessions, one for each part. Each took the other parts for granted, and none found a gap; the clarifications that they asked for were made. Two more sessions of Claude, not involved in the search for the proof, each checked the whole proof and found no error in it. See also Section 11 of the note and [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**Version.** 2.0 of 24 December 2026, [10.5281/zenodo.25614429](https://doi.org/10.5281/zenodo.25614429). [Version 1.0](https://doi.org/10.5281/zenodo.25610666) of the same day claimed less: at least n/2 − n<sup>0.999</sup> ways for all large n.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record.

| File | What it is |
|---|---|
| [shearer_kleitman_large_n.pdf](zenodo/shearer_kleitman_large_n.pdf) | the note |
| [family_14.bin](zenodo/family_14.bin), [family_15.bin](zenodo/family_15.bin) | the 8 ways for n = 14 and for n = 15 |
| [check_families.py](zenodo/check_families.py) | checks these two files; its text describes their format |
| [test_lemmas.py](zenodo/test_lemmas.py) | three small tests of steps of the proof |
| [README.txt](zenodo/README.txt) | how to run the programs |

Not part of the publication: [find_family.py](animation/find_family.py) finds the three ways in the film, and [scene.py](animation/scene.py) draws it. To make the film again, run `animations/render.sh orthogonal-chains OrthogonalChains 8.2` in the main folder ([details](../../animations/README.md)).

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *The Shearer–Kleitman conjecture on orthogonal chain decompositions holds for all sufficiently large n*, version 2.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25614429
