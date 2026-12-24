# Improved best-known coverings of the sphere by N equal caps for 6 values of N

Sami Bouchebaba

Version 1.0, 2026-12-24. Zenodo, https://doi.org/10.5281/zenodo.25584157

## Abstract

We give explicit configurations of N points on the unit sphere, for N = 62, 63, 65, 67, 81 and 96, that were found by a computer search and are not peer-reviewed, and whose covering radius is strictly smaller than the value listed in the covering table of Sloane’s tables of point configurations on spheres, maintained by Henry Cohn; optimality is not claimed for any N. Each configuration is given exactly, as rational points on the sphere. Two verification programs in exact arithmetic, written separately in Python and in Ruby, each certify for every N an enclosure of the covering radius of width at most 2.001·10⁻¹¹° and that the covering radius is at least 10⁻⁶° below the table value. The gains are between 1.6·10⁻³° (N = 63) and 5.82·10⁻³° (N = 62). Four of the beaten rows (N = 62, 65, 67 and 96) are uncredited rows from the original 1994 calculations of Hardin, Sloane and Smith; N = 81 is a row Henry Cohn improved in 2026, and N = 63 is a row credited to VerifyHash, 2026. The search and both verification programs were written and run by an AI system (Anthropic's Claude) under the author's direction, and no human has checked the code (Section 7).

## 1. Introduction

For points p₁, …, p_N on the unit sphere S² ⊂ R³, the covering radius is

  R\* = max over x ∈ S² of minᵢ ∠(x, pᵢ),

the smallest angle r such that the N caps of angular radius r centred at the points cover S². Minimising R\* is the problem of covering the sphere by N equal caps. For the N considered here we know of no proof of optimality; the reference is a table of the best configurations found.

In 1994 R. H. Hardin, N. J. A. Sloane and W. D. Smith computed coverings for n = 4, …, 130, which they called "putatively optimal" [2]. Their values form the covering table ("Coverings by N spherical caps in 3 dimensions") of Sloane’s tables of point configurations on spheres, now maintained by Henry Cohn [1]. The page invites improvements ("Please let me know if you can improve on any of these records."), lists covering radii in degrees rounded up to 7 decimals, and credits improvements in a reference column; the configurations are in the data set [3] as files cov3-N.txt. In 2026 Cohn improved ten rows (N = 51, 52, 53, 55, 63, 81, 82, 83, 117 and 130; row 63 was improved again by VerifyHash in December 2026 [7]); for example, rows 63 and 81 changed from the 1994 values 16.3679364° and 14.3767803° to 16.3647680° and 14.3685811°. VerifyHash also holds the credits for N = 64 and 104. The page attributes the remaining uncredited rows to the 1994 calculations. For the four uncredited rows beaten here, the same values appear in a copy of Cohn's page dated 2024-11-21 [4]. Sloane's original page [2] agrees for N = 67 and lists values 10⁻⁷° lower for N = 62, 65 and 96. Rathbun [5] gives algebraic numbers for putatively optimal coverings for some N and claims no improvement to the table.

This note gives configurations that beat 6 rows of the table. The gains are small, but every claim can be checked exactly: the points are rational and lie exactly on the sphere, and two short programs certify the comparison with the table in exact arithmetic.

## 2. The statement

The statement:

> Improved best-known coverings of the sphere S² by N equal spherical caps for 6 values of N (N = 62, 63, 65, 67, 81, 96): for each N, an explicit configuration of N points whose covering radius is strictly smaller than the value listed in the covering table of Sloane’s tables of point configurations on spheres (maintained by Henry Cohn; fetched 2026-12-23). Four of the beaten rows (N = 62, 65, 67 and 96) are uncredited rows from the original 1994 calculations of Hardin, Sloane and Smith; N = 81 is a row Henry Cohn improved in 2026, and N = 63 is a row credited to VerifyHash, 2026. This is a computer-found record, not an optimality result, and it is not peer-reviewed.

**Dates.** The configurations and both verifiers were finished on 2026-11-26. The table was fetched again on 2026-12-23 (2026-12-23T16:07:36Z) and both verifiers were re-run against it: all 6 rows are beaten. Between the two dates the table's row for N = 63 improved from 16.3647680° (Henry Cohn, 2026) to 16.3635589° (VerifyHash, 2026 [7]), and rows 64 and 104, not treated here, also changed. The other five rows are unchanged.

**Table 1.** R\* is the covering radius of the new configuration; "none (1994)" means that the table's reference column is empty.

| N | table value (deg) | credit in the table | new R\*: certified enclosure (deg) | new value as the table would list it (deg) | gain (deg) | gain relative to the table value |
|---|---|---|---|---|---|---|
| 62 | 16.4906597 | none (1994) | [16.4848347680457, 16.4848347680657] | 16.4848348 | 5.825·10⁻³ | 0.035% |
| 63 | 16.3635589 | VerifyHash, 2026 | [16.3619581061725, 16.3619581061925] | 16.3619582 | 1.601·10⁻³ | 0.0098% |
| 65 | 16.1114062 | none (1994) | [16.1091618722472, 16.1091618722672] | 16.1091619 | 2.244·10⁻³ | 0.014% |
| 67 | 15.8581808 | none (1994) | [15.8547004900371, 15.8547004900571] | 15.8547005 | 3.480·10⁻³ | 0.022% |
| 81 | 14.3685811 | Henry Cohn, 2026 | [14.3647922714309, 14.3647922714509] | 14.3647923 | 3.789·10⁻³ | 0.026% |
| 96 | 13.2112887 | none (1994) | [13.2090759994230, 13.2090759994430] | 13.2090760 | 2.213·10⁻³ | 0.017% |

The enclosures are those printed by V1 (13 decimals); V2 prints its own certified ends to 14 decimals, and they agree to the 13 decimals that V1 prints. The gain estimates the improvement over the listed value. It is the listed value minus the upper endpoint, rounded to four significant digits. Rounding up both ends of each enclosure to 7 decimals gives the same value, shown in the fifth column: this is how the table would list the new radius.

**Conventions.** The table measures the angular covering radius in degrees, and smaller is better; its page says: "All numbers in these tables are rounded in the worse direction. For example, minimal distances in packings are rounded down, while covering radii are rounded up." This definition was checked against the closed forms for N = 4, 6 and 12, and against all 127 data files of the table, which reproduce the listed values as angular radii, rounded up. A row counts only if R\* is strictly smaller for the same N. Every gain is more than 16,000 times the last listed digit, so no rounding question arises. The comparison is with the general covering table, not the separate table of coverings with icosahedral symmetry.

**The incumbents.** On 2026-11-26 the data files cov3-N.txt of the 6 rows were evaluated exactly (by V2 below), and each gave its table value of that day after rounding up. (The newer file behind row 63 was not evaluated; its listed value is above the new R\*.) So every new R\* is below the radius of the old configuration, and no new configuration is congruent to an old one. The combinatorial types differ too: for example, the new N = 81 configuration has 19, 55 and 7 hull vertices of degree 5, 6 and 7, against 14, 65 and 2 for the old one.

## 3. Proof outline: what the computer checks

For an ordered triple T = (a, b, c) of the points, write n_T = (b − a) × (c − a) and h_T = det(a, b, c) / |n_T|. When det(a, b, c) > 0, h_T is the distance from the centre to the plane of T, and arccos h_T is the angular circumradius of the spherical triangle abc.

**The classical fact.** If the centre of the sphere lies strictly inside the convex hull of the points, then R\* = max over hull facets F of arccos h_F. So cos²R\* = min over facets of h_F², a rational number when the points are rational. Both verifiers prove the two inequalities behind this fact, each its own way.

- **Upper bound (all that a record needs).**
  - V1: let a list of triangles, each with det(a, b, c) > 0, contain every directed edge once and its reverse once. Then the radial projections of the triangles cover S² (a degree argument: the number of projected triangles containing a point is locally constant off the edges, does not change across an edge, and is at least 1). If x lies in the projection of T, write x = q/|q| with q = αa + βb + γc and α + β + γ = 1, α, β, γ ≥ 0. Then |q| ≥ h_T and |q| = x·q ≤ max(x·a, x·b, x·c), so x lies within angle arccos h_T of a, b or c. Hence R\* ≤ max_T arccos h_T.
  - V2: every ray from the centre leaves the hull through a point q of an accepted facet triangle abc (Carathéodory's theorem in the facet plane), with |q| ≤ 1 and q·n = h for the facet's unit normal n; as above, max(x·a, x·b, x·c) ≥ |q| ≥ h.
- **Lower bound.** If no point lies strictly beyond the plane of T (its circumcap is empty), the unit normal of T is at angle exactly arccos h_T from a, b and c and at least that from every point. So R\* ≥ arccos h_T.

**What V1 checks** (`verify/V1/verify_cover.py`; Python; every test uses integers and `fractions`). The points satisfy x² + y² + z² = 1 exactly and are distinct. The supplied triangle list, after exact edge flips (none were needed), must be a closed, consistently oriented, connected surface on all N points with det(a, b, c) > 0 for every triangle and V − E + F = 2. Every triangle is tested against every other point for an empty circumcap (exact 4×4 integer determinants). cos²R\* = min over triangles of det(a, b, c)²/|n_T|² is computed exactly.

**What V2 checks** (`verify/V2/verify_cover.rb`; Ruby; every test uses Integer and Rational; written without reading V1). There are exactly N distinct points, exactly on S². Each of the N(N − 1)(N − 2)/6 triples is accepted as a facet triple if and only if all points lie in one closed half-space of its plane; since three distinct points of a sphere are never collinear, every hull facet is found without the triangle file (which V2 only compares with its own facets). For every accepted plane the centre must lie strictly on the points' side. cos²R\* is the exact minimum of L₃²/(L₀² + L₁² + L₂²) over accepted triples, where L is the plane's cofactor vector.

**From cos²R\* to degrees.** "R\* < d" is certified by h_min² > (an upper bound of cos d°)², which is valid because h_min > 0 and cos d° > 0; "R\* > d" is certified in the same way with a lower bound. V1 uses π ∈ [3.141592653589793238462643383279502884197, 3.141592653589793238462643383279502884198] and the Taylor polynomial of cos to order 80 with its Lagrange remainder. V2 encloses π by Machin's formula, keeping both alternating partial sums (the enclosure is narrower than 10⁻⁸⁰ and is checked against 50 known digits), and cos by alternating partial sums, rounding outward to the 10⁻⁶⁰ grid. Floating point only chooses the centre of the enclosure and the order in which V2 tests points; every decision is exact.

**What the checks found in all 6 rows.** The hull is a simplicial sphere with 2N − 4 facets; no fourth point lies on any facet plane; the centre is strictly inside; V1 needed no flips and found no point beyond any facet; and the facet sets of V1 and V2 are identical. Each verifier certifies an enclosure of R\* that agrees with Table 1 to the 13 decimals printed there, and R\* < R(N) − 10⁻⁶° (V1 certifies R\* ≤ R(N) − 10⁻⁶°, which still gives the strict inequality with the table value R(N)).

## 4. The certificate

- **The record objects** are the files `certificates/exact/N<N>_points_exact.txt`: N points, one per line, `x,y,z` with exact rationals `p/q`. The points are inverse stereographic projections of points (u, v) ∈ 10⁻²²Z², which always gives rational points exactly on S²; how they were obtained is not part of any proof. In homogeneous integer coordinates they have at most 45 digits.
- **The triangle files** `certificates/triangles/N<N>_triangles.txt` list the 2N − 4 hull triangles (0-based indices), as produced by the search program. V1 re-checks them exactly; V2 only compares them with its own facet set.
- **The 40-decimal files** `certificates/decimal40/cov3-<N>.txt` round each exact coordinate to 40 decimal places (35 to 40 significant digits), in the format of the table's data set. Rounding moves each point by less than 7·10⁻³⁹°, and the covering radius changes by at most the largest point displacement (if every point moves by at most ε, then for every x the distance to the nearest point changes by at most ε), so these files have the same covering radius to that accuracy. V2's tool `posted_to_exact.rb` maps each decimal row exactly onto S², and V2 then gives an enclosure identical to that of the exact file.

## 5. Verification and reproducibility

`reproduce.sh` runs 25 checks from inside the deposit: the SHA-256 of every file, and for each row V1 and V2 on the exact file against the table value, a comparison of their printed numbers with Table 1 (`verify/compare_claims.py`, which does no mathematics), and V2 on the 40-decimal file. It needs python3 (standard library), ruby and `shasum` or `sha256sum`, and takes about one minute on one core; `expected_output.txt` is the output of the test run, which ended `ALL PASS (25 of 25 checks)`.

Before this deposit, both verifiers were run by their authors, re-run from scratch by a reviewing agent (all on 2026-11-26), and run again against the table as fetched at 2026-11-26T20:06:05Z, 2026-12-09T00:57:32Z and 2026-12-23T16:07:36Z; the two programs gave consistent enclosures, and all 6 rows were beaten each time.

**A third check, not included here.** The reviewing agent for mathematical correctness wrote a third exact program that does not use the facet fact. It cuts the surface of a cube into squares (a quadtree) and certifies a square when a single point p satisfies V·p > 0 and (V·p)² ≥ C|V|² at the four corner vectors V, where C is a rational upper bound of cos² of the target radius; then the whole cone over the square lies within the target radius of p. It proved, in all 6 rows, that every point of the sphere lies within R(N) − 10⁻⁶° of the configuration (R(N) as of 2026-11-26), and that R\* is at most the verifiers' upper end plus 10⁻⁷°.

**A check by a different AI system, not included here.** An AI system from a different company (OpenAI's GPT-6.3 Astra) wrote two more programs without reading V1 or V2. One finds every vertex of the polar polytope by exact rational clipping. The other cuts the sphere into small cells and proves directly from the definition, without the facet fact, that every point of the sphere lies within the new value (as rounded up to 7 decimals) of the configuration. Both confirmed all 6 rows and rejected all 18 negative controls. For each N, the tests moved a point, deleted a point or lowered the proposed radius limit.

**Self-tests (in the campaign, not in this deposit).** V1 reports "does NOT beat" on the table's own configurations for N = 54 and 130 and fails on an open surface and on points off the sphere; V2 encloses the octahedron's radius arccos(1/√3), rejects a configuration inside a hemisphere, and reproduces all 127 values of the table from its data files.

## 6. Limitations

- **Optimality is not claimed for any N.** Longer searches would probably improve several of these rows further. The gains are small, 0.0098% to 0.035% of the listed radius.
- **The table changes.** The comparison is with the table as fetched on 2026-12-23. Other groups are improving rows of Cohn's tables, and the maintainer, who improved ten covering rows in 2026, may hold improvements that are not posted.
- **The programs were written by AI agents and no human has checked them.** The two verifiers were written separately, in different languages and with different methods, but they share the input files and rely on the same classical fact, each with its own proof; the two checks that avoid that fact are not in this deposit. This deposit contains no proof in a proof assistant.
- **Novelty.** On 2026-11-26 automated searches of arXiv, Zenodo, GitHub and the web found no public configuration equal to or better than any of the 6. On 2026-12-23 the table was fetched again, and arXiv, Zenodo, GitHub, Hexagon and the web were searched again. For the six N claimed here, the only new competing value found is the VerifyHash entry for N = 63, which the configuration here improves. Steve Altes and Remy Altes published improved coverings for other N, including 85, 87, 93, 95, 102, 106 and 115, on GitHub on 20 December 2026 (https://github.com/SteveAltes/equal-cap-sphere-coverings). This deposit makes no claim for those seven N. Google Scholar was not searched, the live version of Sloane's original page and the PDF file in the data set's record could not be read by the agents, and the earlier numerical literature on coverings of the sphere by equal circles was not read. If any of these lists a covering at least as good for one of the 6 N, that row is not a new record.

## 7. How this was produced

I am the author of this note and take responsibility for it. The configurations were found by a computer search that was designed, written and run by AI agents (Anthropic's Claude) in an autonomous research campaign that I directed: basin hopping with a local optimiser of the covering radius; some runs included a move designed to flip an edge of the triangulation. The search and both verification programs were written and run by an AI system (Anthropic's Claude) under my direction; I have not checked the code myself, so the exact certificates in this deposit, and the two verifiers that anyone can re-run on them, are the evidence. Further AI agents reviewed the result, for its match with the table's conventions, for novelty and for mathematical correctness, and found no error in the mathematics; no human expert has checked it. The search programs are not included. This note was also drafted by the AI system.

## References

1. H. Cohn (maintainer). *Sloane’s tables of point configurations on spheres*, section "Coverings by N spherical caps in 3 dimensions". https://cohn.mit.edu/sloane/ (fetched 2026-11-26, 2026-12-09 and 2026-12-23).
2. R. H. Hardin, N. J. A. Sloane and W. D. Smith. *Spherical Coverings*: a library of putatively optimal coverings of the sphere with n equal caps. http://neilsloane.com/coverings/ (summary of results dated Feb 1994; page last modified Oct 31 2015; read in the Internet Archive copy of 2026-05-08). The page's own reference is R. H. Hardin, N. J. A. Sloane and W. D. Smith, *Spherical Codes*, book in preparation.
3. The data set of the tables (files cov3-N.txt). DSpace@MIT, https://hdl.handle.net/1721.1/147004 (downloaded 2026-11-26).
4. Internet Archive copy of the table page of 2024-11-21. https://web.archive.org/web/20241121072936/https://cohn.mit.edu/sloane/
5. R. L. Rathbun. *Some spherical coverings on S2 and their algebraic numbers*. arXiv:2008.04441 (2020). https://arxiv.org/abs/2008.04441
6. This deposit (certificates, verifiers and `reproduce.sh`): https://doi.org/10.5281/zenodo.25584157
7. VerifyHash. *New Exact Rational S^2 Spherical Covering Upper Bounds (N = 63, 64, 104)*. Zenodo (21 December 2026). https://doi.org/10.5281/zenodo.25500116
8. Steve Altes and Remy Altes (research direction), with Perplexity Computer (research, computation and writing). *Improved equal-cap coverings of the two-sphere at 157 point counts*. Working manuscript, 19 December 2026. https://github.com/SteveAltes/equal-cap-sphere-coverings
