# Improved best-known coverings of the sphere by N equal caps for 6 values of N: exact certificates and verification programs

**Version 1.0** · Author: Sami Bouchebaba · 2026-12-24 · DOI: https://doi.org/10.5281/zenodo.25584157

## Summary in plain English

This deposit contains 6 arrangements of points on a sphere that were found by a computer search; they are not peer-reviewed, and optimality is not claimed for any of them. Put N points on a ball and find the spot on its surface whose nearest point is farthest away: that distance, measured as an angle, is the arrangement's covering radius, and smaller is better. For N = 62, 63, 65, 67, 81 and 96, each new arrangement has a smaller covering radius than the best one listed in the standard record table, which Henry Cohn of MIT maintains. The improvements are tiny, between about 0.0016 and 0.006 degrees. Every point is written down exactly, as fractions, and two separate checking programs, which anyone can re-run with one command, prove that each arrangement beats the table.

## The statement

> Improved best-known coverings of the sphere S² by N equal spherical caps for 6 values of N (N = 62, 63, 65, 67, 81, 96): for each N, an explicit configuration of N points whose covering radius is strictly smaller than the value listed in the covering table of Sloane’s tables of point configurations on spheres (maintained by Henry Cohn; fetched 2026-12-23). Four of the beaten rows (N = 62, 65, 67 and 96) are uncredited rows from the original 1994 calculations of Hardin, Sloane and Smith; N = 81 is a row Henry Cohn improved in 2026, and N = 63 is a row credited to VerifyHash, 2026. This is a computer-found record, not an optimality result, and it is not peer-reviewed.

**Status.** These are improved best-known coverings, found by computer and checked by two exact verification programs; optimality is NOT claimed, and the result has not been peer-reviewed. **Re-checked on 2026-12-23:** the table was fetched again (16:07 UTC) and both verifiers were re-run against it; all 6 rows are beaten.

**Table 1.** The 6 rows. R\* is the covering radius of the new configuration.

| N | table value (deg) | credit in the table | new R\*: certified enclosure (deg) | new value as the table would list it (deg) | gain (deg) | gain relative to the table value |
|---|---|---|---|---|---|---|
| 62 | 16.4906597 | none (1994) | [16.4848347680457, 16.4848347680657] | 16.4848348 | 5.825·10⁻³ | 0.035% |
| 63 | 16.3635589 | VerifyHash, 2026 | [16.3619581061725, 16.3619581061925] | 16.3619582 | 1.601·10⁻³ | 0.0098% |
| 65 | 16.1114062 | none (1994) | [16.1091618722472, 16.1091618722672] | 16.1091619 | 2.244·10⁻³ | 0.014% |
| 67 | 15.8581808 | none (1994) | [15.8547004900371, 15.8547004900571] | 15.8547005 | 3.480·10⁻³ | 0.022% |
| 81 | 14.3685811 | Henry Cohn, 2026 | [14.3647922714309, 14.3647922714509] | 14.3647923 | 3.789·10⁻³ | 0.026% |
| 96 | 13.2112887 | none (1994) | [13.2090759994230, 13.2090759994430] | 13.2090760 | 2.213·10⁻³ | 0.017% |

- **Table value:** as listed on 2026-12-23 (`certificates/table_values_2026-12-23.txt`).
- **"none (1994)":** the table's reference column is empty; the page attributes these rows to the original 1994 calculations of R. H. Hardin, N. J. A. Sloane and W. D. Smith.
- **Enclosure.** V1 certifies the displayed interval of width 2·10⁻¹¹°. V2 independently certifies an interval of width at most 2.001·10⁻¹¹°. Its endpoints round to the same 13 decimal places in the supplied run.
- **New value as the table would list it:** rounding up both ends of the enclosure to 7 decimals gives this same value.
- **Gain** is the listed table value minus the upper endpoint, rounded to four significant digits. Relative gain divides the unrounded difference by the listed value. Both are estimates.

**Conventions.** The covering radius of points p₁, …, p_N on the unit sphere S² is R\* = max over x ∈ S² of minᵢ ∠(x, pᵢ), in degrees; smaller is better, and a row counts only if R\* is strictly smaller for the same N. The table's page says: "All numbers in these tables are rounded in the worse direction. For example, minimal distances in packings are rounded down, while covering radii are rounded up." Cohn's page does not define "covering radius"; Sloane's original coverings page does: "How should one place n points on a sphere so as to minimize the maximum distance of any point on the sphere from the closest one of the n points? This maximum distance is called the covering radius". Every gain is more than 16,000 times the last listed digit, so no rounding question arises. The comparison is with the general covering table, not the separate table of coverings with icosahedral symmetry; none of the 6 N has the icosahedral form 2 + 10(i² + ij + j²).

**The gains, stated plainly.** The gains are between 1.6·10⁻³° (N = 63) and 5.82·10⁻³° (N = 62), median 2.9·10⁻³°, that is 0.0098% to 0.035% of the listed radius. For comparison, Henry Cohn's own ten 2026 improvements to this table gained between 1.2·10⁻³° and 4.5·10⁻²° (median 6.5·10⁻³°), so these gains are of the same order but mostly smaller.

## What is checked, and by which program

Two exact verifiers, written separately by two different AI agents in different languages and with different methods, agree on all 6 rows: V1 (Python, exact rational tests) checks a supplied triangulation with exact edge flips and empty circumcaps; V2 (Ruby, exact Integer/Rational tests) tests every triple of points as a hull facet. Both certify every covering radius with rigorous enclosures of π and cos. Both rest on the classical fact that, when the centre of the sphere lies strictly inside the convex hull of the points, the covering radius equals the largest angular circumradius of a hull facet; each proves it its own way (V1 by a degree argument on its triangulated surface, V2 by following each ray from the centre to the hull boundary).

| what | program (in this deposit) | what it checks, in exact arithmetic |
|---|---|---|
| V1 | `verify/V1/verify_cover.py` (python3, standard library only: integers and `fractions`) | Every point satisfies x² + y² + z² = 1 exactly, and the points are distinct. The triangle file, after exact edge flips (none were needed), is a closed, consistently oriented surface on all N points with det(a, b, c) > 0 for every triangle and V − E + F = 2. Every triangle is a hull facet (no point lies strictly beyond its plane). cos²R\* = min over triangles of det(a, b, c)² / \|(b − a) × (c − a)\|² as an exact rational. It then certifies an enclosure of R\* in degrees and R\* ≤ R(N) − 10⁻⁶°, using a 40-digit rational enclosure of π and Taylor polynomials of cos with a remainder bound. |
| V2 | `verify/V2/verify_cover.rb` (ruby, Integer and Rational only) | Exactly N distinct points, each exactly on S². Every one of the N(N − 1)(N − 2)/6 triples is tested as a hull facet (accepted iff all points lie in one closed half-space of its plane), so the whole hull is found without the triangle file. The centre lies strictly on the points' side of every accepted plane. cos²R\* is the exact minimum over the facets. π (Machin's formula) and cos (alternating Taylor bounds, rounded outward) are enclosed rigorously; it certifies an enclosure of R\* and R\* < R(N) − 10⁻⁶°. The triangle file is only compared with V2's own facet set (identical in all 6 rows), never used in its proof. |
| 40-decimal files | `verify/V2/posted_to_exact.rb`, then V2 | Each row of `cov3-N.txt` is mapped exactly onto the sphere (stereographic coordinates to 10⁻⁵⁰); V2 then certifies the result against R(N), and its enclosure is identical to that of the exact file. |
| stated numbers | `verify/compare_claims.py` (python3) | It compares both programs' endpoints with `certificates/claimed_values.txt` to within 10⁻¹³°, checks the upward rounding of V2's endpoints and V2's reported gain, and checks both table inputs. |

Floating point is used only to choose guesses and orderings (the centre of the enclosure, the order in which V2 tests points); every decision is exact. R(N) is the table value of row N, read from `certificates/table_values_2026-12-23.txt`. `NOTE.md` §3 gives the mathematical argument.

## What is not checked

- **Optimality.** It is not claimed for any N, and nothing here bears on it. Longer searches would probably improve several of these rows further.
- **The live table.** `reproduce.sh` compares with the values fetched on 2026-12-23 and does not fetch the page. The table can change; compare with https://cohn.mit.edu/sloane/ before relying on a row.
- **The incumbents.** That each table value is the covering radius (rounded up) of the table's own data file `cov3-N.txt` was checked with V2 for all 127 rows on 2026-11-26 (rows 63, 64 and 104 have changed since, and their new data files were not checked); the data set is not included here, so `reproduce.sh` does not repeat that check.
- **A third, hull-free check.** A reviewing AI agent's program cut the sphere into small cells and proved directly from the definition that every point of the sphere lies within R(N) − 10⁻⁶° of the configuration, in all 6 rows. R(N) there is the table value of 2026-11-26. That program is not included in this deposit.
- **A check by a different AI system.** An AI system from a different company (OpenAI's GPT-6.3 Astra) wrote two more programs without reading V1 or V2. One finds every vertex of the polar polytope by exact rational clipping. The other cuts the sphere into small cells and proves directly from the definition, without the facet fact, that every point of the sphere lies within the new value (as rounded up to 7 decimals) of the configuration. Both confirmed all 6 rows and rejected all 18 negative controls. For each N, the tests moved a point, deleted a point or lowered the proposed radius limit. These programs are not included in this deposit.
- **The search programs** (floating point; not needed to check the result) are not included.
- **No human has checked the programs**, and this deposit contains no proof in a proof assistant.
- **Novelty** rests on automated searches only (see below).

## Credits and prior work

- **The record table** is the covering table ("Coverings by N spherical caps in 3 dimensions") of *Sloane’s tables of point configurations on spheres*, maintained by Henry Cohn at https://cohn.mit.edu/sloane/. Its page says: "These tables of point configurations on spheres were created by N. J. A. Sloane based on joint work with R. H. Hardin, W. D. Smith, and others." The covering section says: "These calculations were done by R. H. Hardin, N. J. A. Sloane, and W. D. Smith in 1994. The corresponding files in the data set are named cov3-N.txt. The reference column credits improvements since the original calculations."
- **Four of the beaten rows** (N = 62, 65, 67 and 96) are uncredited rows, which the page attributes to the original 1994 calculations of R. H. Hardin, N. J. A. Sloane and W. D. Smith; the corresponding rows appear on Sloane's original coverings page (summary headed "Copyright R. H. Hardin, N. J. A. Sloane & W. D. Smith, Feb 1994"; page last modified 31 Oct 2015; read in an Internet Archive copy of 2026-05-08) and on Cohn's page in a Wayback Machine snapshot of 2024-11-21. On Sloane's original page, which rounds to nearest, rows 62, 65 and 96 read 10⁻⁷ lower; every new R\* is below those values too.
- **Two more of the beaten rows:** N = 81 is credited "Henry Cohn, 2026", and N = 63 is credited "VerifyHash, 2026" (Zenodo, https://doi.org/10.5281/zenodo.25500116, 21 December 2026, which improved Cohn's 2026 value 16.3647680°).
- **The 40-decimal files** follow the format of the table's data set (one point per line, coordinates separated by commas) and the precision of Cohn's 2026 data files.
- **Related work.** R. L. Rathbun, arXiv:2008.04441 (2020), gives algebraic numbers for putatively optimal coverings for some N and claims no improvement to the table.
- **Novelty searches.** On 2026-11-26 the table was fetched nine times, and automated searches of arXiv, Zenodo, GitHub (code, repositories, issues and pull requests) and the web found no public configuration equal to or better than any of the 6. On 2026-12-23 the table was fetched again, and arXiv, Zenodo, GitHub, Hexagon and the web were searched again. For the six N claimed here, the only new competing value found is the VerifyHash entry for N = 63, which the configuration here improves. Steve Altes and Remy Altes published improved coverings for other N, including 85, 87, 93, 95, 102, 106 and 115, on GitHub on 20 December 2026 (https://github.com/SteveAltes/equal-cap-sphere-coverings). This deposit makes no claim for those seven N. Google Scholar was not searched, the live version of Sloane's original page and the PDF file in the data set's record could not be read by the agents, and the earlier numerical literature on coverings of the sphere by equal circles was not read; if any of these lists a covering at least as good for one of these N, that row is not a new record.

## How to reproduce

Requirements: a POSIX shell, python3 3.6 or later (standard library only), ruby 2.5 or later (no gems), and `shasum` or `sha256sum`. No network access; nothing is installed.

```
unzip sphere_coverings_6_records_v1.zip
cd sphere_coverings_6_records_v1
sh reproduce.sh
```

- It runs 25 checks, each printing one line that starts with PASS or FAIL: the SHA-256 of every file listed in `SHA256SUMS`, then four checks for each of the 6 rows (V1, V2, the stated numbers, V2 on the 40-decimal file).
- The last line must be `ALL PASS (25 of 25 checks)`. The complete output of the test run is in `expected_output.txt`; on another platform the last printed digit of an enclosure may differ, but no PASS or FAIL may.
- Time: about 1 minute on one core of a recent laptop (each verifier run takes a few seconds). Every job runs under `nice -n 10`, with `ulimit -t 1800` and one thread.
- The full verifier outputs are written to `reproduce_logs/`.

To check one row by hand (here N = 62, table value 16.4906597):

```
python3 -I verify/V1/verify_cover.py certificates/exact/N62_points_exact.txt certificates/triangles/N62_triangles.txt 16.4906597
ruby verify/V2/verify_cover.rb certificates/exact/N62_points_exact.txt 62 16.4906597 --triangles certificates/triangles/N62_triangles.txt
```

V1's last line ends `-> BEATS RECORD BY MARGIN`; V2's ends `-> BEATS`, with exit code 0. V1 does not take N as an argument: read its `points=` line.

## Files and licences

| path | content |
|---|---|
| `README.md` | This file. |
| `NOTE.md` | A short research note: statement, proof outline, certificate, verification, limitations, references. |
| `certificates/exact/N<N>_points_exact.txt` | **The record objects** (6 files): N points, one per line, `x,y,z` as exact rationals `p/q`, each exactly on the unit sphere. |
| `certificates/triangles/N<N>_triangles.txt` | The 2N − 4 hull triangles of each configuration (0-based point indices): input to V1, compared by V2. |
| `certificates/decimal40/cov3-<N>.txt` | The same configurations rounded to 40 decimal places, in the format of the table's data set. |
| `certificates/table_values_2026-12-23.txt` | The 6 table values and credits as fetched on 2026-12-23, with the fetch details. |
| `certificates/claimed_values.txt` | The values of Table 1 (enclosure, value as the table would list it, gain) that `reproduce.sh` compares with the verifiers' output. |
| `verify/V1/verify_cover.py` | Verifier V1 (Python). Its docstring refers to a search report of the campaign that is not included here; the same mathematics is in `NOTE.md` §3. |
| `verify/V2/verify_cover.rb`, `verify/V2/posted_to_exact.rb` | Verifier V2 (Ruby) and its tool that maps a decimal file exactly onto the sphere. |
| `verify/compare_claims.py` | Compares the verifiers' printed numbers with Table 1. |
| `reproduce.sh` | Runs all checks (see above). |
| `expected_output.txt` | The output of `reproduce.sh` in the test run. |
| `CITATION.cff` | Citation metadata. |
| `LICENSE`, `LICENSE-CODE` | The licences. |
| `SHA256SUMS` | SHA-256 of every other file. |

**Licences.** Text and data (`README.md`, `NOTE.md`, `expected_output.txt`, `CITATION.cff` and everything under `certificates/`) are licensed under CC BY 4.0 (`LICENSE`). The programs (`reproduce.sh` and everything under `verify/`) are licensed under the MIT licence (`LICENSE-CODE`). The table values are quoted from the source named above, for comparison.

## How this was produced

I am the author of this deposit and take responsibility for it. The configurations were found by a computer search that was designed, written and run by AI agents (Anthropic's Claude) in an autonomous research campaign that I directed. The search and both verification programs were written and run by an AI system (Anthropic's Claude) under my direction; I have not checked the code myself, so the exact certificates in this deposit, and the two verifiers that anyone can re-run on them, are the evidence. Two further AI agents reviewed the result, one for its match with the table's conventions and for novelty, one for mathematical correctness; neither found an error in the mathematics or in the comparison with the table, and they asked only for changes of wording and for decimal files at a fixed precision (the 40-decimal files here). No human expert has checked the result. This README, `NOTE.md`, `reproduce.sh` and `verify/compare_claims.py` were also drafted by the AI system.

## How to cite

Sami Bouchebaba. *Improved best-known coverings of the sphere by N equal caps for 6 values of N: exact certificates and verification programs*, version 1.0. Zenodo, 2026-12-24. https://doi.org/10.5281/zenodo.25584157
