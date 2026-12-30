# Covering a sphere with equal caps

How small can 62 equal round caps be if they cover a whole ball? For six numbers of caps between 62 and 96, this note gives an arrangement with slightly smaller caps than the best one that the standard [record table](https://cohn.mit.edu/sloane/) listed before. On 24 December 2026 the table listed all six. Four of them, for 62, 63, 81 and 96 caps, were still listed on 30 December 2026. For 65 and 67 caps, the table now lists better arrangements by Arun Kishore Ramakrishnan.

[The note](zenodo/NOTE.md) (a text file) · [official version on Zenodo](https://doi.org/10.5281/zenodo.25584157) · As far as we know, no human expert has checked it yet.

[![Animation: a coral ball with 62 white points. Equal blue caps grow around the points. A round lens beside the ball magnifies two of the last gaps, and small rings mark all of them. At the cap radius 16.4848348 degrees all the last gaps close at the same moment, and the whole ball is blue. Three equal gold lines lead from one of the last spots to its three nearest points.](media/animation.gif)](media/animation.mp4)

**What you see:** equal caps grow around the 62 published points; coral is what no cap covers yet. The round lens on the right shows two of the last gaps 4.5 times larger, and small rings mark all of them. At 16.4848348° they close, all at the same moment. Simplified: only the front half of the ball is drawn. The picture illustrates the result; it does not prove it. (Click it for the video.)

**Video with sound (1:30), in plain English:** Fire stations on a planet · [the words](../../videos/README.md#fire-stations-on-a-planet)

https://github.com/user-attachments/assets/101b137c-227a-4fcd-8958-502d4db5664b

## The question

Put 62 points on a ball and draw a round cap around each of them. All caps have the same size. If they are big enough, they cover the whole ball. **Where should the points be, so that the caps can be as small as possible?**

The size of a cap is the angle between its middle and its rim, seen from the centre of the ball. The smallest size with which the caps around given points cover the ball is called the *covering radius* of these points. Think of 62 fire stations on a round planet: the covering radius is the distance from the worst placed house to its nearest station. Smaller is better.

One can ask this for every number of points. For the numbers in this note, we know of no proof that any arrangement is the best possible one. What exists is a [record table](https://cohn.mit.edu/sloane/) with the best arrangements found so far, for 4 to 130 points. R.&nbsp;H.&nbsp;Hardin, N.&nbsp;J.&nbsp;A.&nbsp;Sloane and W.&nbsp;D.&nbsp;Smith computed it in 1994, and Henry Cohn maintains it today.

## The result

For six numbers of points, the note gives an arrangement with a smaller covering radius than the one in the table of 23 December 2026:

| Points | This&nbsp;note | Before | Gain | Old&nbsp;value&nbsp;found&nbsp;by |
|---|---|---|---|---|
| 62 | **16.4848348°** | 16.4906597° | 0.0058° | Hardin,&nbsp;Sloane&nbsp;and&nbsp;Smith,&nbsp;1994 |
| 63 | **16.3619582°** | 16.3635589° | 0.0016° | VerifyHash,&nbsp;2026 |
| 65 | **16.1091619°** | 16.1114062° | 0.0022° | Hardin,&nbsp;Sloane&nbsp;and&nbsp;Smith,&nbsp;1994 |
| 67 | **15.8547005°** | 15.8581808° | 0.0035° | Hardin,&nbsp;Sloane&nbsp;and&nbsp;Smith,&nbsp;1994 |
| 81 | **14.3647923°** | 14.3685811° | 0.0038° | Henry&nbsp;Cohn,&nbsp;2026 |
| 96 | **13.2090760°** | 13.2112887° | 0.0022° | Hardin,&nbsp;Sloane&nbsp;and&nbsp;Smith,&nbsp;1994 |

The radii are rounded up, as in the table. **The gains are tiny**, less than 0.04 % of the radius. On a ball as big as the Earth, each of the 62 caps would have a radius of about 1833 km, and the gain would be about 650 metres.

Four of the six old values had stood since 1994. The new ones are records, not final answers: a better arrangement may exist for each of the six numbers. This has already happened for 65 and 67: on 30 December 2026 the table listed 16.1091204° and 15.8529825°, both found by [Arun Kishore Ramakrishnan](https://github.com/arunkishore/sphere-coverings). The other four were still listed. A listing is not a peer review (see [Status](#status-version-files-citation)).

## The main idea

The ball has infinitely many spots, but only finitely many of them matter.

1. Let the caps grow, and look at a spot that is covered last. It has at least three nearest points, all equally far away: with only one or two, a small step would lead to a spot that is even farther from its nearest point.
2. So this last spot is the centre of a circle through three of the points, with no point inside. In the film, the three gold lines at the end are radii of such a circle.
3. There are only finitely many such circles, one for each triangle of the *convex hull*, the solid with flat faces that has the points as its corners. For 62 points there are 120.
4. The covering radius is the radius of the largest of these circles, because the centre of each circle is a spot whose nearest points are exactly one radius away. For 62 points, 94 circles are equally large (up to 10⁻¹² degrees, see [gaps.py](animation/gaps.py)); that is why so many gaps close together in the film.
5. All coordinates are fractions, and every point lies exactly on the sphere, so a computer can find the largest circle without any rounding. Only the last step, the comparison with a value in degrees, uses safe lower and upper bounds for π and the cosine.

A computer search found the arrangements: it improved one, disturbed it, and improved it again, many times.

## Proved by hand / by computer

**By hand**, in Section 3 of the [note](zenodo/NOTE.md):

- the covering radius is the radius of the largest circle (steps 1 to 4; this is a classical fact);
- the bounds for π and for the cosine are safe (step 5).

**By computer**, with exact fractions, for each of the six arrangements:

- every point lies exactly on the sphere;
- the centre of the ball lies strictly inside the solid (the classical fact needs this);
- the list of triangles is complete, and no point lies inside one of the circles;
- the covering radius lies in an interval about 2·10⁻¹¹ degrees wide, below the table value of 23 December 2026.

Two programs do this in different ways. One, in Python, checks a given list of triangles. The other, in Ruby, finds the triangles without this list: it tests every triple of points, 142,880 of them for 96 points.

## Check it yourself

First download the repository (green button **Code** on its main page, then *Download ZIP*) and unpack it, or clone it. You need Python 3.6 or later and Ruby 2.5 or later, but no extra packages. (Ruby is part of macOS; on Debian or Ubuntu, `sudo apt install ruby` installs it.) Then open a terminal in the folder `notes/sphere-coverings` and run:

```
sh unpacked/sphere_coverings_6_records_v1/reproduce.sh
```

This takes 23 seconds on an Apple M1 Max (tested on macOS with Python 3.9 and 3.12 and Ruby 2.6). The output, shortened:

```
reproduce.sh: 6 improved coverings of the sphere by N equal caps (deposit version 1.0)
...
PASS integrity: all 31 files listed in SHA256SUMS have the recorded SHA-256
PASS N=62 V1 exact: R* in [16.4848347680457, 16.4848347680657] deg; ...
PASS N=62 V2 exact: R* in [16.48483476804567, 16.48483476806568] deg; ...
...
ALL PASS (25 of 25 checks)
```

`R*` is the covering radius, V1 is the Python program, and V2 is the Ruby program. The full output goes to a new folder `reproduce_logs` next to the script; you can delete it afterwards.

Without Ruby, the Python program can check one arrangement alone, in less than a second:

```
cd unpacked/sphere_coverings_6_records_v1
python3 verify/V1/verify_cover.py certificates/exact/N62_points_exact.txt \
    certificates/triangles/N62_triangles.txt 16.4906597
```

The number at the end is the old table value, and the last line of the output ends with `BEATS RECORD BY MARGIN`.

These programs show that the listed points cover the sphere with smaller caps than the old arrangement. They do not show that no better arrangement exists.

## What is not claimed

- **Best possible.** We claim this for none of the six arrangements. Longer searches would probably improve several of them.
- **Other numbers of points.** The note claims nothing about them.
- **Priority.** The comparison is with one table. The AI systems also searched arXiv, Zenodo, GitHub and the web, but they did not read the older literature on covering a sphere with equal circles. If a covering that is at least as good was published there, that row is not a new record.
- **A check by a person.** As far as we know, no human has checked the programs. The two programs were written separately, but by the same AI system (Claude); they read the same data and rely on the same classical fact (step 4).

## Earlier work and credit

- **The table:** R.&nbsp;H.&nbsp;Hardin, N.&nbsp;J.&nbsp;A.&nbsp;Sloane and W.&nbsp;D.&nbsp;Smith computed the coverings in 1994. [Henry Cohn](https://cohn.mit.edu/sloane/) maintains the table and improved ten of its rows in 2026, among them the rows for 63 and 81 points. The coordinates are in the [data set](https://hdl.handle.net/1721.1/147004) of the table.
- **63 points:** [VerifyHash](https://doi.org/10.5281/zenodo.25500116) (21 December 2026) improved the rows for 63, 64 and 104 points. Our arrangement of 63 points is a little better again.
- **Other numbers of points:** [Steve Altes and Remy Altes, with Perplexity Computer](https://github.com/SteveAltes/equal-cap-sphere-coverings) (20 December 2026), improved the rows for 85, 87, 93, 95, 100, 102, 106, 115, 116, 120 and 127 points.
- **Exact values:** [R. L. Rathbun](https://arxiv.org/abs/2008.04441) (2020) gives algebraic numbers for the best-known coverings with some numbers of points.

## Questions for an expert

1. **Is it new?** Do you know a paper or a list with a covering radius for 62, 63, 65, 81 or 96 points that is as small as ours, or smaller? (For 67 points, there is one now; see above.)
2. **Can it be improved?** The six arrangements are already the end of a local optimisation, so a local optimiser that starts from them will probably not get further. Does your global search, with big jumps, find a smaller radius for one of the six numbers? Our [files with 40 decimals](unpacked/sphere_coverings_6_records_v1/certificates/decimal40/) have the same format as the data set of the table.
3. **Is the proof complete?** It is in Section 3 of the note and is short. The point to look at is the upper bound for the Python program (V1): a closed surface of triangles that all have the same orientation, seen from the centre, covers every direction at least once. Is the degree argument for this complete as written?

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** The note is not peer-reviewed, and as far as we know, no human expert has checked the proof or the programs. AI systems (Anthropic's Claude) made the search, the programs and the text; Sami Bouchebaba, who is not a mathematician, directed the work. One of the AI agents that reviewed the result wrote a third exact program, which does not use step 4. GPT-6.3 Astra, an AI system of another company (OpenAI), checked all six arrangements with two programs of its own, written without reading ours; both agree with the values above. These three programs are not published. More is in Sections 5 to 7 of the note and in [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**The record table.** On 24 December 2026 (20:45 UTC) [the table](https://cohn.mit.edu/sloane/) listed all six values of this note, credited to "Sami Bouchebaba, 2026", with a link to the Zenodo record, and its [data set](https://hdl.handle.net/1721.1/147004) contained our six files with 40 decimals, byte for byte. On 30 December 2026 it still listed four of them; the rows for 65 and 67 points had smaller values by Arun Kishore Ramakrishnan. A listing is not a peer review: we do not know what was checked before the values were entered.

**Version.** 1.0 of 24 December 2026, [10.5281/zenodo.25584157](https://doi.org/10.5281/zenodo.25584157). There are no older versions.

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record, and `unpacked/` the contents of the zip file.

- [NOTE.md](zenodo/NOTE.md): the note
- [README.md](zenodo/README.md): the description published with it
- [sphere_coverings_6_records_v1.zip](zenodo/sphere_coverings_6_records_v1.zip): the arrangements and the programs, together with both texts
- [certificates/exact/](unpacked/sphere_coverings_6_records_v1/certificates/exact/): the six arrangements, with fractions as coordinates
- [certificates/decimal40/](unpacked/sphere_coverings_6_records_v1/certificates/decimal40/): the same with 40 decimals
- [verify_cover.py](unpacked/sphere_coverings_6_records_v1/verify/V1/verify_cover.py) and [verify_cover.rb](unpacked/sphere_coverings_6_records_v1/verify/V2/verify_cover.rb): the two programs, V1 and V2

Not part of the publication:

- [gaps.py](animation/gaps.py) computes the depth of every gap and prints how many of them are equally deep (`python3 animation/gaps.py`, less than a second)
- [scene.py](animation/scene.py) draws the animation (`animations/render.sh sphere-coverings SphereCovering 4.4` in the main folder, [details](../../animations/README.md))

**Licence.** Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The programs of the note: [MIT](unpacked/sphere_coverings_6_records_v1/LICENSE-CODE).

**Please cite:** Sami Bouchebaba, *Improved best-known coverings of the sphere by N equal caps for 6 values of N: exact certificates and verification programs*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25584157
