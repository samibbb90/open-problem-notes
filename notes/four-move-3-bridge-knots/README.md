# Untying knots with 4-moves

This page explains the note [*The 4-move conjecture for 3-bridge knots*](zenodo/four_move_conjecture_3_bridge_knots.pdf) (PDF, 8 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25593321).

**Claim.** Every 3-bridge knot can be untied by 4-moves. For *all* knots this is a conjecture from 1979, and it is still open.

**Status.** Read by two AI systems (Claude, which also wrote it, and GPT-6.3 Astra), by no human expert yet; not peer-reviewed.

[![Animation: a knot with three gold bridges at the top. The two strands of its left column are cut, turned by four half turns and glued again: three crossings disappear and one new crossing appears. Then the string bends, without any cut, into a plain circle.](media/animation.gif)](media/animation.mp4)

**What you see:** the knot 8₅, which needs three bridges (the gold arcs). Where the string has a gap, it passes behind. Bending alone never turns this knot into a circle, but after one 4-move on its left column bending is enough. This is an easy example, chosen by us: other knots can need several 4-moves, with bending in between. The film illustrates the result; it does not prove it. (Click it for the video.)

**Video with sound (1:21), in plain English:** Can every knot be undone? · [the words](../../videos/README.md#can-every-knot-be-undone)

https://github.com/user-attachments/assets/924e5159-110e-4b83-a2ff-8a78f301b7a3

## The question

A knot, for mathematicians, is a closed loop of string. If it is really knotted, no bending and stretching turns it into a plain circle, the *unknot*. Now allow one more kind of step, the **4-move**: take two pieces of the string that run side by side, cut both, turn the two ends on one side of the cut together by four half turns, in either direction, and glue the ends together again. In short: cut, turn, glue. Between these steps you may bend and stretch the string as you like, but it must not pass through itself.

**Can every knot be untied in this way?** Yasutaka Nakanishi conjectured in 1979 that the answer is yes. This is Problem 1.59 (3)(a) in [Kirby's list](https://math.berkeley.edu/~kirby/problems.ps.gz) of problems in low-dimensional topology (a compressed PostScript file; [Przytycki's survey](https://arxiv.org/abs/1512.09162) quotes it as Conjecture 2.2 (a)). **For all knots, it is still open today.**

## The result

The note claims a proof of this statement:

> **Every 3-bridge knot can be untied by 4-moves.**

The *bridge number* tells how many peaks a knot needs: places where the string stops going up and starts to go down. A 3-bridge knot can be placed in space with three peaks, but not with fewer. In the film the three peaks are gold.

For knots with fewer bridges this was known before. The note contains more:

- **Theorem 1.** The same is true for every knot that can be placed so that every horizontal plane, except at the finitely many heights where the string turns, meets it in at most six points (the technical term is *trunk at most 6*). Such knots can have arbitrarily many bridges.
- **Theorem 2.** By 4-moves, every link of two loops that can be placed in this way can be turned into two separate circles or into two simply linked circles (the Hopf link). Whether the linking number (how often one loop winds around the other) is even or odd decides which. This answers a question of Akio Kawauchi for these links.
- **Theorem 3.** Theorem 1 stays true if crossings in the picture are replaced by more complicated pieces, the algebraic tangles: the new knot can still be untied by 4-moves.
- **Corollary 5** (for specialists). A closed orientable 3-manifold *M* of Heegaard genus at most 2 with H₁(*M*;&nbsp;ℤ/2)&nbsp;=&nbsp;0 can be turned into the 3-sphere by finitely many Dehn surgeries on knots, in each of which the new meridian meets the old one exactly four times.

## The main idea

1. Place the knot so that its three valleys lie below its three peaks, and cut it with a horizontal plane in between. (In the film this is a horizontal line through the three columns; the plane meets the string in six points.)
2. The lower part consists of three simple arcs and, on top of them, a *braid*: six strands that only run upwards and wind around each other.
3. Because of the 4-moves, four half twists of two neighbouring strands count as nothing, so we calculate with braids under this extra rule.
4. We would like to sort all lower parts into finitely many classes. Two lower parts are in the same class if 4-moves and bending turn one into the other. But there are infinitely many classes.
5. This infinity has a simple source: one special braid *c* and its variants (its conjugates). If we ignore them, at most 240 classes are left.
6. The key step shows that *c* does no harm. As soon as the first peak joins two of the six ends by a cap (an arc over the peak), every variant of *c* can be replaced by a movement of the other four ends, which does not touch the cap. *c* and its inverse have together at most 480 variants, so a computer can check this.
7. After the first cap, two simple arcs with four ends are left, and for these it was known that there are at most six classes.
8. The second cap leaves a single arc without a knot, and the third cap closes it to a circle.

## Proved by hand / by computer

**By hand**, in the note:

- from knots to braids (Section 2): every lower part comes from a braid; braids that are equal under the rule give lower parts of the same class; and nine simple braids leave the three arcs at the bottom unchanged (Lemma 7);
- the Main Lemma, which is step 6, from four finite facts (F1) to (F4) (Section 4);
- Theorems 1, 2 and 3 from the Main Lemma and a fifth finite fact (F5) (Sections 5 and 6);
- that there are infinitely many classes (Proposition 4, with a small calculation that `check_bracket.py` does), and Corollary 5, with a theorem of Birman and Hilden (Section 7).

**By computer:**

- the facts (F1) to (F5). They are statements about the braids with six and with four strands under the rule in step 3 and two simple deformations. The proof consists of nine finite graphs (3410 vertices, 9256 edges), which a program checks with one simple rule, the *marking rule*. Why this rule is a proof is shown by hand (Lemma 9 of the note);
- the same five facts again, with a second program that uses another method and not the graphs.

## Check it yourself

You need Python 3.8 or later and nothing else. Download the repository (on its main page: Code, then Download ZIP) or clone it, open a terminal in `notes/four-move-3-bridge-knots`, and run:

```
cd zenodo
python3 check_graphs.py
```

This takes 0.2 seconds (Apple M1 Max; tested on macOS with Python 3.9 and 3.12) and prints:

```
generators of H and H': free group test ok
graph 1:  170 vertices,  283 edges, all marked ( 169 by the tree,  114 by the rule,  7 rounds)
...
graph 9:    6 vertices,   18 edges, all marked (   5 by the tree,   13 by the rule,  1 rounds)
(F1) z1, z2, z3, z4 commute with c in Q
(F2) the 240 cosets Z*u cover Q; the longest word u has 5 letters
(F3) 480 cosets H*s4*u^-1*c^(+-1)*u: 120 are H*s4, and each ... occurs 64, 24, 2 times
(F4) 240 cosets of HK, 192 of them with ends 5 and 6 on different arcs, all of the form HK*s4*j
(F5) 6 classes of trivial 2-tangles: t0', t0'*s2^2 and t0'*s2*s1^k (k = 0,1,2,3)
total: 9 graphs, 3410 vertices, 9256 edges
PASS
```

The other two programs also end with `PASS`: `python3 verify.py` (9 seconds) is the second method, and `python3 check_bracket.py` (2 seconds) does the calculation behind step 4 and tests (F3) in another way.

`PASS` from `check_graphs.py` or `verify.py` means that this program has checked all five finite facts; `check_bracket.py` checks only the two points just named. No `PASS` says anything about the part that is proved by hand: for Theorem 1 this is about two pages (Sections 2, 4 and 5), and Lemma 9 in Section 8, which explains why the marking rule is a proof.

<details>
<summary>How the example in the film was made and checked</summary>

The knot is a computed curve in space, and the last part of the film is a computed motion of this curve ([make_data.py](animation/make_data.py)). A second program, [check_example.py](animation/check_example.py), checks from the coordinates that

- the first curve has 8 crossings and the Jones polynomial of 8₅ (so bending alone cannot turn it into a circle), and really needs three bridges;
- the 4-move changes four half twists and nothing else;
- the string never passes through itself during the motion, and the last curve has no crossings.

To run it from the folder of the note: `python3 animation/check_example.py` (2 seconds). The [Knot Atlas](https://katlas.org/wiki/8_5) lists 8₅ as the pretzel knot P(3,3,2) with bridge index 3. That pretzel knots can be untied by 4-moves was known long before our note (see [below](#earlier-work-and-credit)).

</details>

## What is not claimed

- Nothing about all knots: Nakanishi's conjecture is open, also for 4-bridge knots in general, and it may be false.
- Nothing about links with three or more loops. The corresponding statement is [known to be false](https://arxiv.org/abs/math/0309140) for three loops.
- Nothing about how many 4-moves a knot needs.
- The knot in the film is not in the note, and that it can be untied is not new.

## Earlier work and credit

The years are those of the journals; the arXiv versions behind the links can be older.

- **The questions** come from Yasutaka Nakanishi (1979, knots) and Akio Kawauchi (1985, links). M. K. Dąbkowski and J. H. Przytycki [showed in 2004](https://arxiv.org/abs/math/0309140) that the answer for links is no if there are three loops.
- **Known before for** algebraic knots (in the sense of Conway), among them 2-bridge and pretzel knots, and for closed 3-braids. See [Przytycki's survey](https://arxiv.org/abs/1512.09162) (2016), which also contains the six classes used in step 7.
- **Up to 12 crossings,** and for the family of knots called 6\*: M. K. Dąbkowski, S. Jablan, N. A. Khan and R. K. Sahi, [*On 4-move equivalence classes of knots and links of two components*](https://doi.org/10.1142/S0218216511008668) (2011). **We have read only the abstract of this paper, not the full text.**
- **Links of two loops** (Theorem 2): known before for algebraic links and closed 3-braids ([Przytycki's survey](https://arxiv.org/abs/1512.09162), Theorems 3.4 and 3.6), for links with at most 11 crossings and for the family 6\* (the 2011 paper), and for alternating links with 12 crossings (the two papers together).
- **Other families:** knots of weak genus two ([A. Stoimenow, 2008](https://arxiv.org/abs/math/0303012)), the 2-cable of the trefoil ([N. Askitas, 1999](https://doi.org/10.1142/S0218216599000171)), and since December 2026 certain cables of the figure-eight knot ([D. Ali](https://arxiv.org/abs/2612.33831)). A [computer search by W. A. Stanggassinger](https://doi.org/10.5281/zenodo.24867722) (2026) reports success for all prime knots with 13 and 14 crossings and for most of those with 15 and 16.
- **On all knots:** N. Askitas [showed in 2026](https://arxiv.org/abs/2606.24268) that 4-moves can turn every knot into a knot with trivial Alexander polynomial.
- **On 3-bridge knots:** M. Brittenham, S. Hermiller and R. G. Todd [proved in 2013](https://arxiv.org/abs/1209.6240) (Theorem 4.8) that an invariant of 4-moves due to Dąbkowski and Sahi has the same value for every 3-bridge knot as for the unknot. So this invariant cannot find a 3-bridge counterexample; the note says that there is none.
- **The trunk of a knot,** the number in Theorem 1, was introduced by [M. Ozawa](https://arxiv.org/abs/0905.4340) (2010).

We know of no earlier proof for all 3-bridge knots (searched on 24 December 2026). The complete list of references is in the note.

## Questions for an expert

The shortest way in: the idea of the proof (page 2), Lemma 7 (page 3) and Section 4 (page 4).

1. **Is it new?** Is Theorem 1 in the literature, or does it follow quickly from known work? In particular, does the full text of the 2011 paper above say more about 3-bridge knots than its abstract?
2. **Lemma 7** (page 3): with the conventions of Figure 1, do the nine braids in the list (2) really leave the three cups unchanged? The proof rests on this list, because (F3) and (F4) use it. Figure 2 shows four of the nine, and the generators found by [Hilden (1975)](https://doi.org/10.2140/pjm.1975.59.475) allow a quick comparison. Our program tests the list in a free group (first line of the output); a few drawings would be an independent check.
3. **The proof of the Main Lemma** (page 4, Section 4, a quarter of a page): does the lemma follow from the facts (F1) to (F4) as written? The point to look at is whether it is enough to treat one conjugate of *c* or *c*⁻¹ at a time.

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status on 24 December 2026.** As far as we know, no human expert has read the note, and it is not peer-reviewed. An AI system, Anthropic's Claude, found the proof and wrote the note and the programs under the direction of the author, who is not a mathematician and has not verified the mathematics. A second AI system, OpenAI's GPT-6.3 Astra, refereed an earlier manuscript and asked for corrections, which were made; it then read the parts that were added later. Another instance of Claude read the final text. Section 9 of the note says exactly what they did and which mistakes they found; see also [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25593321](https://doi.org/10.5281/zenodo.25593321). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record:

| File | What it is |
|---|---|
| [four_move_conjecture_3_bridge_knots.pdf](zenodo/four_move_conjecture_3_bridge_knots.pdf) | the note |
| [check_graphs.py](zenodo/check_graphs.py), [graphs.txt](zenodo/graphs.txt) | the check of (F1) to (F5) with nine graphs |
| [verify.py](zenodo/verify.py), [certificate.txt](zenodo/certificate.txt) | the second check, by coset enumeration |
| [check_bracket.py](zenodo/check_bracket.py) | infinitely many classes; a further test |
| [README.txt](zenodo/README.txt) | how to run the programs |

The film in `media/` and its source in `animation/` are not part of the publication. To draw it again, run `animations/render.sh four-move-3-bridge-knots FourMove 2` in the main folder ([details](../../animations/README.md)).

**Companion note.** [Two conjectures of Przytycki on oriented 3-bridge links](https://doi.org/10.5281/zenodo.25596352) treats related moves on links with directions.

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *The 4-move conjecture for 3-bridge knots*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25593321

```bibtex
@misc{bouchebaba2026fourmove,
  author    = {Bouchebaba, Sami},
  title     = {The 4-move conjecture for 3-bridge knots},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0},
  doi       = {10.5281/zenodo.25593321}
}
```
