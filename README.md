# Mathematical notes written by AI systems

This repository collects short mathematical notes. AI systems, mainly Anthropic's Claude, found the results and wrote the notes, the programs and the pictures; Sami Bouchebaba, who is not a mathematician, chose the goals, directed the work and decided what to publish. **As far as we know, no human expert has checked any of these notes yet**, so please take every result as a claim that comes with what you need to check it: the published note, its programs, and an explanation in plain English.

[![A sphere with equal round blue caps around 62 points. The coral spots between the caps are not covered yet. The cap radius is 13.51 degrees.](notes/sphere-coverings/media/still.png)](notes/sphere-coverings/)

*What you see:* equal caps around 62 points on a sphere, still too small to cover it. In the [animation](notes/sphere-coverings/) they grow until no coral spot is left, and at that moment they are slightly smaller than the best caps that were listed before. The picture is drawn from the published points. It illustrates the result and does not prove it.

## The notes

The sentences say what each note claims.

| Note | The&nbsp;result&nbsp;in&nbsp;one&nbsp;sentence | How&nbsp;to&nbsp;check&nbsp;it | Status |
|---|---|---|---|
| **Geometry** | | | |
| [Covering&nbsp;a sphere&nbsp;with equal&nbsp;caps](notes/sphere-coverings/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25584157) | The note gives arrangements of 62, 63, 65, 67, 81 and 96 equal round caps that cover a whole sphere, with slightly smaller caps than the best ones that the standard record table listed on 23 December 2026; they are not claimed to be the best possible. | [Program](notes/sphere-coverings/unpacked/sphere_coverings_6_records_v1/reproduce.sh): under a minute (Python 3 and Ruby) | Checked&nbsp;by programs&nbsp;of two&nbsp;AI&nbsp;systems; now&nbsp;in&nbsp;the [record&nbsp;table](https://cohn.mit.edu/sloane/); no&nbsp;expert review&nbsp;yet |
| **Knots** | | | |
| [Untying&nbsp;knots with&nbsp;4-moves](notes/four-move-3-bridge-knots/)<br>[Zenodo](https://doi.org/10.5281/zenodo.25593321) | Every 3-bridge knot can be untied by 4-moves, which replace two parallel strands by four half twists, or the reverse; Nakanishi conjectured in 1979 that this works for every knot, and that is still open. | 8&nbsp;pages; [program](notes/four-move-3-bridge-knots/zenodo/check_graphs.py): 1&nbsp;second | Read&nbsp;by&nbsp;two AI&nbsp;systems; no&nbsp;human expert&nbsp;yet |
| **Schedules** | | | |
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
