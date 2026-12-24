# Different drums with the same sound

This page explains the note [*Isospectral drums with four-sided tiles*](zenodo/isospectral_drums.pdf) (PDF, 11 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25591480). As far as we know, no human expert has read the note.

[![Animation: two different flat shapes, each built in four steps from 15 copies of one four-sided gold tile; dark gold marks its mirror images. The shapes tilt and become drums. Their skins swing in the same rhythm but in different patterns. Between the drums a ladder grows from low to high tones: the left half of each rung comes from the left drum, the right half from the right drum, and the halves always meet. At the end there are 22 rungs.](media/animation.gif)](media/animation.mp4)

**What you see:** the first of the two pairs in the note, built from one tile and its mirror images (dark gold). Every rung of the ladder is one tone; its left half belongs to the left drum, its right half to the right drum. We computed the tones of each drum on its own, and the 22 lowest agree within 0.002 %. Simplified: a real skin moves much faster and much less. The film illustrates the result; it does not prove it. (Click it for the video.)

## The question

A drum is a skin that is fixed along its edge. It can sound with infinitely many tones, from a lowest one upwards, and how high they are depends on its shape. In 1966 Mark Kac asked: **Can one hear the shape of a drum?** In other words: must two drums with exactly the same tones have the same shape?

The answer has been known since 1992: no. Carolyn Gordon, David Webb and Scott Wolpert found [two different shapes with the same tones](https://arxiv.org/abs/math/9207215). In the classical examples each shape is made of equal tiles. Neighbouring tiles are mirror images of each other, *glued* along a common side, and only three sides of the tile are used. **Can it be done with four?** (Cutting the tiles of a known pair into smaller ones does not count.)

## The result

The note adds new examples: two pairs of polygons. It claims for each pair:

- The two polygons have different shapes, but **all their tones agree**, infinitely many.
- Both are made of 15 copies of one four-sided tile, glued along all four sides. At two inner points four tiles meet in a ring.
- The tones also agree if the edge of the skin can move freely up and down.
- All this stays true if the tile is changed a little and keeps its two right angles.
- The polygons are not the classical examples with another tile: none of the 17 patterns of 1994 fits them.

The note also counts the pairs of four-sided patterns that come from one finite geometry. Six kinds pass two necessary tests: the two above, one that needs a tile with more sides, and three that are impossible with any tile. A second theorem was mostly known before: among the pairs without rings, only the sixteen classical ones are *irreducible* (the note explains this word).

## The main idea

1. Take one tone of the left drum and cut the movement of its skin into 15 pieces, one for each tile.
2. On each tile of the right drum put the sum of seven of these pieces. A piece that has to be turned over to fit gets a minus sign.
3. A recipe says which seven, so that the sums fit together along all glued sides and are zero on the edge. Then the right drum has this tone, too.
4. The recipe can be reversed, so both drums have the same tones. This is called *transplantation*.
5. The recipe and the gluing rules come from a finite geometry. Its 15 points are the tiles of the left drum, its 15 planes those of the right drum, and every plane contains seven points.
6. The tile must be chosen so that its copies do not overlap. The rings of four tiles need right angles, so it has two.

## Proved by hand / by computer

By hand, in the note:

- such a recipe gives equal tones (Lemma 1, well known), and ours fits the gluing rules (Section 3);
- the tiles do not overlap, and the shapes are different (Section 3, with the first computer check);
- three kinds are impossible, and the classical patterns do not fit (Section 4);
- the second theorem, except for a finite list (Section 5); it uses the classification of the finite simple groups.

By computer, with exact numbers:

- the edge of each polygon is one closed line that does not touch itself;
- the lists of patterns, and an example with a five-sided tile for the third kind.

## Check it yourself

You need Python 3.6 or later and nothing else. Download the repository (on its main page: *Code*, then *Download ZIP*), unpack it, open a terminal in `notes/isospectral-drums`, and run:

```
python3 zenodo/check_drums.py &&
python3 zenodo/check_drums_2.py &&
python3 zenodo/check_patterns.py
```

This takes 4 seconds on an Apple M1 Max (tested on macOS with Python 3.9 and 3.12). The output, shortened:

```
...
pair I : transplantation, two unfoldings into simple 20-gons of area 15 x 25, not congruent: ok
pair II: transplantation, two unfoldings into simple 20-gons of area 15 x 25, not congruent: ok
...
PASS
...
PASS
...
PASS
```

The first two programs check the polygons and the recipe in different ways. The third one checks the lists, and a C++ program ([how to run it](zenodo/README.txt)) checks them again. `PASS` says nothing about the parts that are proved by hand.

The tones in the film come from `python3 animation/tones.py` (2 seconds; needs NumPy and SciPy), which knows only the corners of each drum. That they agree is an illustration, not a proof.

## What is not claimed

- **A new answer to Kac's question.** It was answered in 1992.
- **All such pairs.** Which shapes have the same tones is open in general. The counting is only for one finite geometry.
- **The same loudness.** How loud each tone is depends on where you hit the drum.
- **Priority.** We know of no earlier pair of this kind, but our search may have missed something.

## Earlier work and credit

- **The question:** [M. Kac (1966)](https://doi.org/10.2307/2313748).
- **The first pair in the plane:** [C. Gordon, D. L. Webb and S. Wolpert (1992)](https://arxiv.org/abs/math/9207215), with a method of [T. Sunada (1985)](https://doi.org/10.2307/1971195).
- **Transplantation:** [P. Buser (1986)](https://doi.org/10.5802/aif.1054). **The 17 classical patterns:** [P. Buser, J. Conway, P. Doyle and K.-D. Semmler (1994)](https://arxiv.org/abs/1005.1839).
- **Finite geometry, and an overview:** [O. Giraud and K. Thas (2010)](https://arxiv.org/abs/1101.1239). Their Section IV.C already suggests looking for pairs with rings of tiles.
- **Cutting tiles into smaller ones:** [P. Herbrich (2011)](https://arxiv.org/abs/1111.6789) got infinitely many pairs of patterns in this way.
- **The group theory of the second theorem:** [M. D. Fried (2005)](https://arxiv.org/abs/0910.3974) and others, see the note.

We have not seen the full texts of Kac and Sunada (see page 10 of the note).

## Questions for an expert

1. **Is it new?** Do you know an earlier pair with four or more glued sides that is not just a known pair with its tiles cut into smaller ones?
2. **Does it contradict a known theorem?** By Theorem 1.1 of [J. Schillewaert and K. Thas (2011)](https://arxiv.org/abs/1108.3650), all transplantable pairs with a doubly transitive group are in a known list. Ours have such a group and are not in the list. According to the note, the proof there assumes patterns without rings (Remark 2.3). Do you agree?
3. **Is the proof of Lemma 1 complete?** (Page 3, half a page.) It must also cover the two inner points where four tiles meet.

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** Not peer-reviewed; read by two AI systems. Anthropic's Claude found the results and wrote the note and the programs; Sami Bouchebaba, who is not a mathematician, directed the work. OpenAI's GPT-6.3 Astra refereed an earlier manuscript, checked its examples and lists with its own programs, found the proof that the classical patterns do not fit, and then reviewed the note. The repairs it asked for were made; its search of the literature was not completed. Another session of Claude checked the text. See page 10 of the note and [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25591480](https://doi.org/10.5281/zenodo.25591480). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record.

| File | What it is |
|---|---|
| [isospectral_drums.pdf](zenodo/isospectral_drums.pdf) | the note |
| [certificate.txt](zenodo/certificate.txt) | the tile, the gluing rules, all tiles and corners, and the patterns |
| [check_drums.py](zenodo/check_drums.py), [check_drums_2.py](zenodo/check_drums_2.py) | two checks of the polygons |
| [check_patterns.py](zenodo/check_patterns.py), [check_patterns_2.cpp](zenodo/check_patterns_2.cpp) | two checks of the lists of patterns |
| [README.txt](zenodo/README.txt) | how to run the programs |

Not part of the publication: [tones.py](animation/tones.py) computes the tones, and [scene.py](animation/scene.py) draws the film (`animations/render.sh isospectral-drums SameTones 12.4` in the main folder, [details](../../animations/README.md)).

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *Isospectral drums with four-sided tiles*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25591480
