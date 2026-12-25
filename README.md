# AI-Generated Results on Open Problems in Mathematics

*Research notes with proofs, programs and data, made available for expert review*

This repository presents research notes on open problems in geometry, topology, graph theory, combinatorics and related fields. The results, proofs, programs and illustrations were produced by AI systems, principally Anthropic's Claude. Sami Bouchebaba, who is not a mathematician, selected the research goals, directed the work and decided what to publish.

**To our knowledge, none of these notes has been verified by a human expert, and none has been peer-reviewed.** Each result should therefore be read as a claim. It is accompanied by the material needed to assess it: the published note, any programs and data used to check it, and an explanation in plain English.

[![A sphere with equal round blue caps around 62 points. The coral spots between the caps are not covered yet. The cap radius is 13.51 degrees.](notes/sphere-coverings/media/still.png)](notes/sphere-coverings/)

*What you see:* equal caps around 62 points on a sphere, still too small to cover it. In the [animation](notes/sphere-coverings/) they grow until no coral spot is left, and at that moment they are slightly smaller than the best caps that were listed before. The picture is drawn from the published points. It illustrates the result and does not prove it.

<!-- videos: begin -->
## Video summaries

Five short films introduce five of the notes in plain English, without formulas, in about a minute and a half each. Select a picture to play the video with sound.

<table>
<tr>
<td width="50%" valign="top"><a href="notes/sports-schedules/media/video.mp4"><img src="notes/sports-schedules/media/video_poster.png" width="100%" alt="Video. A map with 18 cities joined by gold lines beside 18 columns of bricks; two red bricks stand above the line marked 23."></a><br><b><a href="notes/sports-schedules/media/video.mp4">The season with the fewest trips</a></b> (1:37)<br>18 teams all visit each other. How few trips can the whole league manage? <a href="notes/sports-schedules/">The&nbsp;note</a></td>
<td width="50%" valign="top"><a href="notes/sphere-coverings/media/video.mp4"><img src="notes/sphere-coverings/media/video_poster.png" width="100%" alt="Video. A small planet with white fire station pins; blue circles around the stations leave some ground red, and a gold pin marks a house."></a><br><b><a href="notes/sphere-coverings/media/video.mp4">Fire stations on a planet</a></b> (1:29)<br>Where should 62 fire stations stand, so that no house is too far away? <a href="notes/sphere-coverings/">The&nbsp;note</a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="notes/four-move-3-bridge-knots/media/video.mp4"><img src="notes/four-move-3-bridge-knots/media/video_poster.png" width="100%" alt="Video. A knotted loop of string, with scissors at the two gold strands on its top; beside it a plain ring, with the words: after one trick."></a><br><b><a href="notes/four-move-3-bridge-knots/media/video.mp4">Can every knot be undone?</a></b> (1:20)<br>Cut, twist, glue: one trick that may undo every knot. <a href="notes/four-move-3-bridge-knots/">The&nbsp;note</a></td>
<td width="50%" valign="top"><a href="notes/billiards-constant-width/media/video.mp4"><img src="notes/billiards-constant-width/media/video_poster.png" width="100%" alt="Video. A rounded triangle and a rounded solid, each with a closed gold billiard path and a white ball."></a><br><b><a href="notes/billiards-constant-width/media/video.mp4">The shortest billiard path</a></b> (1:25)<br>On a strange table, is there anything shorter than straight across and back? <a href="notes/billiards-constant-width/">The&nbsp;note</a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="notes/angular-spread/media/video.mp4"><img src="notes/angular-spread/media/video_poster.png" width="100%" alt="Video. A cube with an arrow on its left side, and a round blue web of lines, with the words: a shadow from dimension 6."></a><br><b><a href="notes/angular-spread/media/video.mp4">Can any shape beat the cube?</a></b> (1:39)<br>An arrow walks over a cube. Can another shape force it to turn even more? <a href="notes/angular-spread/">The&nbsp;note</a></td>
<td width="50%"></td>
</tr>
</table>

The films illustrate the claims and do not prove them. The voice is AI-generated. The spoken words, and what is simplified, are in [videos/README.md](videos/README.md).

<!-- videos: end -->

## The notes

The sentences say what each note claims. More notes are published on Zenodo; their pages are being added here step by step.

| Note | The&nbsp;result&nbsp;in&nbsp;one&nbsp;sentence | How&nbsp;to&nbsp;check&nbsp;it | Status |
|---|---|---|---|
| **Geometry:<br>spheres&nbsp;and&nbsp;balls** | | | |
| [Covering&nbsp;a sphere&nbsp;with equal&nbsp;caps](notes/sphere-coverings/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25584157) | The note gives arrangements of 62, 63, 65, 67, 81 and 96 equal round caps that cover a whole sphere, with slightly smaller caps than the best ones that the standard record table listed on 23 December 2026; they are not claimed to be the best possible. | [Program](notes/sphere-coverings/unpacked/sphere_coverings_6_records_v1/reproduce.sh): under a minute (Python 3 and Ruby) | Checked&nbsp;by programs&nbsp;of two&nbsp;AI&nbsp;systems; now&nbsp;in&nbsp;the [record&nbsp;table](https://cohn.mit.edu/sloane/); no&nbsp;expert review&nbsp;yet |
| **Geometry:<br>convex&nbsp;bodies** | | | |
| [Cubes&nbsp;with bent&nbsp;faces (conjecture of&nbsp;Gromov)](notes/angular-spread/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25610877) | The angular spread of a convex polytope measures how far its opposite sides are apart if every step from face to face counts as much as the angle between the two faces; Gromov conjectured that it is never larger than π, its value for the cube, and the note gives counterexamples in every dimension from 6 on, while the dimensions 3, 4 and 5 and a weaker version of the conjecture are still open. | 10&nbsp;pages; [program for one example](notes/angular-spread/zenodo/check_polytope.py): 3&nbsp;seconds | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| [Shortest billiard&nbsp;paths in&nbsp;bodies&nbsp;of constant&nbsp;width](notes/billiards-constant-width/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25591494) | In a convex body that is equally wide in all directions, in any dimension, every shortest closed billiard path simply runs back and forth between two points; this was known in the plane and was asked for higher dimensions in 2014. | 6&nbsp;pages, no&nbsp;computer&nbsp;needed | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| **Tilings&nbsp;and&nbsp;drums** | | | |
| [Different&nbsp;drums with&nbsp;the&nbsp;same sound](notes/isospectral-drums/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25591480) | The note describes two pairs of polygons that have different shapes and, as drums, exactly the same tones; each polygon is made of 15 copies of a four-sided tile that are glued along all four sides, while in the classical examples only three sides are glued. | 11&nbsp;pages; programs for [the polygons](notes/isospectral-drums/zenodo/check_drums.py) and [the patterns](notes/isospectral-drums/zenodo/check_patterns.py): 5&nbsp;seconds | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| **Knots&nbsp;and&nbsp;surfaces** | | | |
| [Untying&nbsp;knots with&nbsp;4-moves](notes/four-move-3-bridge-knots/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25593321) | Every 3-bridge knot can be untied by 4-moves, which replace two parallel strands by four half twists, or the reverse; Nakanishi conjectured in 1979 that this works for every knot, and that is still open. | 8&nbsp;pages; [program](notes/four-move-3-bridge-knots/zenodo/check_graphs.py): 1&nbsp;second | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| [Generators&nbsp;of the&nbsp;Torelli group (question of&nbsp;Johnson)](notes/torelli-group/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25612273) | The Torelli group of a closed surface with g&nbsp;≥&nbsp;3 holes can be generated by (4g³&nbsp;−&nbsp;g)/3 elements and not by fewer; Johnson had proved this for g&nbsp;=&nbsp;3 and asked in 1983 whether it is true for all larger g. | 14&nbsp;pages, no&nbsp;computer&nbsp;needed; [one part in Lean](notes/torelli-group/zenodo/Torelli.lean); [test of the formulas](notes/torelli-group/zenodo/check_torelli.py) | Read&nbsp;by&nbsp;two AI&nbsp;systems; one&nbsp;part checked&nbsp;with Lean; no&nbsp;human expert&nbsp;yet |
| **Networks&nbsp;(graphs)** | | | |
| [Round&nbsp;trips in&nbsp;claw-free networks (Matthews and&nbsp;Sumner)](notes/claw-free-treewidth-7/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25611706) | A network is claw-free if no point has three neighbours without connections among them; every 4-connected claw-free network (it stays in one piece when any three points are removed) has a round trip through all its points if its treewidth is at most 7, which means that it is built like a tree from small parts; Matthews and Sumner conjectured in 1984 that no bound on the treewidth is needed, and that is still open. | 22&nbsp;pages; [program](notes/claw-free-treewidth-7/zenodo/check_columns.cpp): 2&nbsp;minutes; [two smaller cases](notes/claw-free-treewidth-7/zenodo/check_small.py): 3&nbsp;seconds | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| **Counting<br>and&nbsp;arranging** | | | |
| [Splitting&nbsp;all subsets into&nbsp;chains (Shearer and&nbsp;Kleitman)](notes/orthogonal-chains/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25614429) | The subsets of an n-element set can be split into the least possible number of growing chains in several ways so that no two subsets lie in a common chain twice; Shearer and Kleitman conjectured in 1979 that there are always ⌊n/2⌋&nbsp;+&nbsp;1 such ways, the most that are possible, and the note claims a proof for all n from an astronomically large, not computed number on; from n&nbsp;=&nbsp;16 up to there it is still open. | 19&nbsp;pages, no&nbsp;computer&nbsp;needed; [program](notes/orthogonal-chains/zenodo/check_families.py) for n&nbsp;=&nbsp;14&nbsp;and&nbsp;15: 1&nbsp;second | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| [League schedules with&nbsp;the fewest&nbsp;trips](notes/sports-schedules/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25589629) | The note gives schedules for leagues of 18, 24, 30 and 36 teams, and mirrored ones for 26, 32 and 38 teams, and proves that no schedule under the same rules needs fewer trips when all distances are equal. | 8&nbsp;pages; two programs ([schedules](notes/sports-schedules/zenodo/check_schedules.py), [proof](notes/sports-schedules/zenodo/lower_bounds.py)): 1&nbsp;second each | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |

The two AI systems are Claude (Anthropic), which also wrote the notes, and GPT-6.3 Astra (OpenAI). That is not peer review. [AI-DISCLOSURE.md](AI-DISCLOSURE.md) says who did what, and what would change the status.

Every folder has the same parts: a page that explains the idea, with an animation, and in `zenodo/` the exact files that are published on Zenodo. If you are an expert, the quickest way to help is to answer one of the two or three questions on the page of a note.

## Is something wrong?

Please [open an issue](../../issues) and say which note, which page or line, and what is wrong. You do not have to be sure, and one sentence is enough. If you know earlier work that we missed, please tell us that, too.

## How to cite

Please cite the single note with its DOI, not this repository. For example:

> Sami Bouchebaba, *The 4-move conjecture for 3-bridge knots*, version 1.0, Zenodo, 24 December 2026, https://doi.org/10.5281/zenodo.25593321

Zenodo has the official version of every note. `python3 tools/check_against_zenodo.py` compares the files here with the checksums given there.

## Licence

Everything here may be used and changed under [CC BY 4.0](LICENSE) if you name the author; some programs are under the MIT licence. Details are in [LICENSES.md](LICENSES.md).
