# League schedules with the fewest trips

This page explains the note [*A better lower bound and optimal schedules for the constant-distance Travelling Tournament Problem*](zenodo/constant_distance_ttp.pdf) (PDF, 8 pages). The official version is on [Zenodo](https://doi.org/10.5281/zenodo.25589629). No human expert has read it yet.

[![Animation: 18 teams travel between 18 cities on a circle, round by round, and every trip puts one brick on the column of the team. At 414 trips all 18 columns reach a white line marked 23, but two teams are still away. Their trips home put two gold bricks above the line: 416 trips.](media/animation.gif)](media/animation.mp4)

**What you see:** the note's schedule for 18 teams, trip by trip. A dot is a team, an oval is a city, and every trip puts one brick on the column of the team: bright for a visit, dark for a trip home. One team is gold so that you can follow it. The white line marks 23 trips, the least that a single team needs. At the end, gold marks the two extra trips and the two teams that make them. Simplified: the places on the circle, the travel times and the order of the trips within a round mean nothing. The picture illustrates the result; it does not prove it. (Click it for the video.)

**Video with sound (1:37), in plain English:** The season with the fewest trips · [the words](../../videos/README.md#the-season-with-the-fewest-trips)

https://github.com/user-attachments/assets/b4bfa672-f703-45f0-bfed-12c84a9c1ff7

## The question

A league has 18 teams, each in its own city. In every round every team plays one game, and by the end each team has visited every other team exactly once. A team with several away games in a row goes straight from one city to the next. All teams start at home and end at home.

There are two rules. No team may play more than three games in a row at home, or more than three in a row away. And the same two teams may not meet in two rounds in a row.

We do not ask how far the teams travel: every trip from one city to another counts as one, the trip home too. **What is the smallest possible number of trips for the whole league?**

This is a standard test problem for sports schedules, called the constant-distance Travelling Tournament Problem. It also has a *mirrored* version, in which the second half of the season repeats the first half with home and away exchanged.

## The result

For 18 teams the note's answer is **416 trips**. One team alone needs at least 23 trips: 17 visits and 6 trips home, because it has to go home after at most three visits. For the whole league this simple count, known since 2006, gives 18 × 23 = 414. According to the note 414 cannot be reached: at least two more trips are needed, and there is a schedule with 416.

The note answers the question for seven leagues that were still open in the benchmark collection [RobinX](https://robinxval.ugent.be/RobinX/travelRepo.php) on 24 December 2026:

| Teams | Fewest trips | Simple count + extra | Best earlier schedule we&nbsp;found |
|---|---|---|---|
| 18 | **416** | 18&nbsp;×&nbsp;23&nbsp;+&nbsp;2 | 416 |
| 24 | **746** | 24&nbsp;×&nbsp;31&nbsp;+&nbsp;2 | 747 |
| 30 | **1173** | 30&nbsp;×&nbsp;39&nbsp;+&nbsp;3 | 1175 |
| 36 | **1695** | 36&nbsp;×&nbsp;47&nbsp;+&nbsp;3 | 1699 |
| 26,&nbsp;mirrored | **886** | 26&nbsp;×&nbsp;34&nbsp;+&nbsp;2 | 886 |
| 32,&nbsp;mirrored | **1346** | 32&nbsp;×&nbsp;42&nbsp;+&nbsp;2 | 1348 |
| 38,&nbsp;mirrored | **1903** | 38&nbsp;×&nbsp;50&nbsp;+&nbsp;3 | 1912 |

For each league the note gives a schedule with this number of trips and a proof that no schedule needs fewer. For 18 teams and for 26 teams (mirrored), schedules with the same number of trips were known before; there the note only adds the proof.

If the note is right, then together with earlier work the answer is known for every even number of teams from 4 to 40, mirrored or not. For 32 and 38 teams (not mirrored), still open in RobinX, this uses two schedules by [OrenSleepwalker](https://github.com/elder-plinius/V3R1T4S/pull/1338) (2 December 2026): with 1344 and 1900 trips they reach the bound of 2006.

The note also proves a *lower bound* (a number of trips that no schedule can go below) for infinitely many sizes. If the number $n$ of teams is divisible by 6, every schedule has at least $\frac{4}{3}n^2 - n + \lfloor \frac{n}{12} \rfloor$ trips, where the last fraction is rounded down. Every mirrored schedule for $n = 8, 14, 20, 26, \dots$ teams has at least $\frac{4n^2 - 2n}{3} + \lfloor \frac{n-2}{12} \rfloor$ trips. Without the last term these are the bounds of 2006. For 18 and 30 teams the formula gives one trip less than the table (415 and 1172); there the note has an extra argument.

## The main idea

Why can 414 not be reached? For 414 trips, every team would need a simple rhythm: three games at home, three away, and so on, in twelve blocks, of which one at home and one away have only two games. If such a team starts at home, the places of its two short blocks describe the whole rhythm, so the team is a point in the plane. For example, a team whose 2nd and 9th blocks are the short ones is the point (2, 9).

Two teams can only meet in a round in which one is at home and the other is away, and the number of these rounds is exactly the distance between their two points, counted in steps sideways and up. If many points lie close together, these teams do not have enough rounds for the games among themselves. Linear programming gives a limit for the number of points, with a certificate that can be checked by hand: a short list of numbers. For 18 teams this limit is 8, which is only enough to prove 415 trips; the note rules out 8 with one more argument by hand (Section 6).

So at most 7 teams with the simple rhythm start at home, and for the same reason at most 7 start away. At least four teams are left, and each of them has an extra block, at home or away. The whole league has equally many extra blocks of both kinds, because in every round half of the teams are at home. So there are at least two extra away blocks, each costs one more trip home, and 414 + 2 = 416.

## Proved by hand / by computer

By hand, in the note:

- the lower bound for infinitely many sizes (Theorem 1);
- the lower bounds for the seven leagues, with a longer argument for 18 and 30 teams (Section 6).

By computer:

- The schedules were found by a search (with a SAT solver, for three of them also with an integer programming solver). They are complete lists of games, so you can check them without trusting the search.
- The certificates were found by linear programming. Checking them needs only simple arithmetic, and two programs repeat it with exact numbers.

## Check it yourself

You need Python 3 and nothing else. First download the repository (green button *Code* on its main page, then *Download ZIP*) and unpack it. Then open a terminal in the folder `notes/sports-schedules` and run:

```
python3 zenodo/check_schedules.py &&
python3 zenodo/lower_bounds.py &&
python3 zenodo/second_check.py
```

This takes 3 seconds on an Apple M1 Max (tested with Python 3.9 and 3.12 on macOS). The output, shortened (a leg is a trip):

```
CON18           valid,  416 legs = lower bound of the note; ...
CON24           valid,  746 legs = lower bound of the note; ...
...
CON38_Mirrored  valid, 1903 legs = lower bound of the note; ...
ALL 7 SCHEDULES VALID
...
ALL LOWER BOUNDS CHECKED
...
SECOND CHECK PASSED
```

The first program tests all rules and follows every team from home through all cities and back. The second one repeats the proof step by step. The third one was written separately; for 18 and 30 teams it makes a complete search instead of following the note.

## What is not claimed

- **Real distances.** Only the number of trips counts here, not the kilometres.
- **All sizes.** The note has schedules only for the seven leagues in the table. For large numbers of teams divisible by 6, there is still a gap between the lower bound and the best general construction we know.
- **Priority.** We know of no earlier proof of the general formulas or of the lower bounds for the seven leagues, but our search may have missed something. For 12 teams and, mirrored, for 14 and 20 teams the same bounds were known.
- **Verification.** Programs have checked the schedules and the calculations, and two AI systems have read the note (one of them wrote it); no human expert has.

## Earlier work and credit

- **The problem, and the simple count for mirrored schedules:** [S. Urrutia and C. C. Ribeiro (2006)](https://doi.org/10.1016/j.dam.2006.03.030).
- **The simple count for 6, 12, 18, ... teams:** [N. Fujiwara, S. Imahori, T. Matsui and R. Miyashiro (2006, printed 2007)](https://doi.org/10.1007/978-3-540-77345-0_9).
- **Better bounds for single sizes:** [R. V. Rasmussen and M. A. Trick (2007)](https://doi.org/10.1016/j.ejor.2005.10.063), for example 181 trips for 12 teams and 253 for 14 teams (mirrored), and [D. Van Bulck and D. Goossens (2023)](https://doi.org/10.1016/j.ejor.2022.10.044), 521 trips for 20 teams (mirrored).
- **The rule that a group of teams needs enough rounds to meet:** [R. Miyashiro, H. Iwasaki and T. Matsui (2003)](https://doi.org/10.1007/978-3-540-45157-0_5). [F. Xue, H. Ma and M. Shigeno (2024)](https://doi.org/10.1016/j.orl.2024.107200) already used it to count the teams with a best possible rhythm, for another kind of tournament.
- **The best earlier schedules:** [D. Van Bulck and D. Goossens (2023)](https://doi.org/10.1016/j.ejor.2022.10.044) for 18 and 24 teams and for the three mirrored leagues, D. Van Bulck (2024, in RobinX) for 30 teams, and [OrenSleepwalker (2 December 2026)](https://github.com/elder-plinius/V3R1T4S/pull/1338) for 32, 36 and 38 teams (not mirrored).
- **Teams in opposite pairs:** Van Bulck and Goossens conjecture that there is always a best schedule in which the teams form pairs with exactly opposite patterns of home and away games. The seven schedules of the note are of this kind; in general this is open.
- **The collection of test problems:** RobinX, by [D. Van Bulck, D. Goossens, J. Schönberger and M. Guajardo (2020)](https://doi.org/10.1016/j.ejor.2019.07.023). The constant-distance problems were first collected on [M. Trick's page](https://mat.tepper.cmu.edu/TOURN/).
- **An overview of the field:** [D. Van Bulck, F. Yang, D. Goossens and M. Trick (2026)](https://arxiv.org/abs/2609.03612).

Section 9 of the note says more about earlier work.

## Questions for an expert

1. Is a lower bound above the one of 2006 already known for infinitely many sizes, or for one of the seven leagues? We found none, and the overview of September 2026 still gives the bound of 2006 (its Proposition 6).
2. The core of the proof is three short lemmas in Sections 2 to 4 (less than two pages). Is there a gap in them? For example, Lemma 3(a) is shown for integer points first and then, with medians, for all points.
3. Do the seven XML files pass the [RobinX validator](https://robinxval.ugent.be/RobinX/validator.php)? We have not tried it, because that means uploading them. Our program tests the same rules, but the same AI system wrote it and found the schedules.

If you can answer one of them, please [open an issue](../../../../issues). One sentence is enough.

## Status, version, files, citation

**Status (24 December 2026).** As far as we know, no human expert has read the note, and it is not peer-reviewed. AI systems (Anthropic's Claude) made the proofs, the schedules, the programs and the text; Sami Bouchebaba, who is not a mathematician, directed the work. A separate run of Claude checked the lower bounds and the schedules with its own programs. The argument for 18 and 30 teams (Section 6) was found after that run; `lower_bounds.py` checks it. GPT-6.3 Astra (OpenAI) checked a draft of this version with programs of its own and found no error in the mathematics. More is on page 8 of the note and in [AI-DISCLOSURE.md](../../AI-DISCLOSURE.md).

**RobinX (24 December 2026, 19:45 UTC).** For the seven leagues RobinX listed the simple counts as lower bounds and, as best schedules, the numbers in the last column of the table (for 36 teams 1701 instead of 1699). Our results were not listed. We count as RobinX does.

**Version.** 2.0 of 24 December 2026, [doi.org/10.5281/zenodo.25589629](https://doi.org/10.5281/zenodo.25589629). The older [version 1.0](https://doi.org/10.5281/zenodo.25584155) had the results for 18, 24 and (mirrored) 26 teams, and schedules for 30 teams (1173 trips, no proof) and 36 teams (1697 trips).

**Files.** The folder `zenodo/` contains exactly the files of the Zenodo record.

| File | What it is |
|---|---|
| [constant_distance_ttp.pdf](zenodo/constant_distance_ttp.pdf) | the note |
| [CON18.xml](zenodo/CON18.xml), [CON24.xml](zenodo/CON24.xml), [CON30.xml](zenodo/CON30.xml), [CON36.xml](zenodo/CON36.xml), [CON26_Mirrored.xml](zenodo/CON26_Mirrored.xml), [CON32_Mirrored.xml](zenodo/CON32_Mirrored.xml), [CON38_Mirrored.xml](zenodo/CON38_Mirrored.xml) | the seven schedules in the format of RobinX |
| [check_schedules.py](zenodo/check_schedules.py) | tests the schedules and counts the trips |
| [lower_bounds.py](zenodo/lower_bounds.py), [certificates.txt](zenodo/certificates.txt) | repeats the proof of the lower bounds; the certificates it uses |
| [second_check.py](zenodo/second_check.py) | checks the lower bounds a second time |

Not part of the publication: [animation/scene.py](animation/scene.py) draws the animation from CON18.xml. To run it, use `animations/render.sh sports-schedules Tournament 23` in the main folder ([details](../../animations/README.md)).

**Licence.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Please cite:** Sami Bouchebaba, *A better lower bound and optimal schedules for the constant-distance Travelling Tournament Problem*, version 2.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25589629
