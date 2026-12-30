# AI disclosure

- The results, the proofs, the programs, the texts and the pictures were made by AI systems.
- The author is not a mathematician and has not checked the proofs or the programs.
- As of 26 December 2026, none of the notes is peer-reviewed, and as far as we know no human expert has checked any of them.

## Who did what

**Sami Bouchebaba**, the author, chose the goals, directed the AI systems, and decided what to publish.

**Claude** (Anthropic) searched for open problems, found most of the results and proofs, and wrote most of the programs and notes. It also made the pages, the animations and the narrated videos of this repository, including this page. The voice in the videos was generated with ElevenLabs. Other sessions of Claude, which had not written the text, were the first readers. That helps to find slips, but it is not an independent opinion, because it is the same AI system.

**GPT-6.3 Astra** (OpenAI) is a second AI system from another company. It was used as a second reader and checker. What it did differs from note to note:

| Note | GPT&#8209;6.3&nbsp;Astra&nbsp;(OpenAI) | Further&nbsp;checks&nbsp;by&nbsp;AI&nbsp;agents |
|---|---|---|
| [Covering&nbsp;a sphere&nbsp;with equal&nbsp;caps](notes/sphere-coverings/) | Wrote two programs of its own without reading ours. Both agreed with the note for all six arrangements. The note mentions no refereeing of the text. | The two verification programs were written separately by two agents. Two more agents reviewed the comparison with the record table and the mathematics. |
| [Cubes&nbsp;with bent&nbsp;faces (conjecture of&nbsp;Gromov)](notes/angular-spread/) | Refereed an earlier manuscript in two parts, found the theorems correct in the form that they had there, and asked for repairs, which were made. It then checked the later changes with its own programs. | A separate instance of Claude computed all faces of the example with its own program; another one read the final text and rederived every step. |
| [Shortest billiard&nbsp;paths in&nbsp;bodies&nbsp;of constant&nbsp;width](notes/billiards-constant-width/) | Refereed an earlier manuscript, found two theorems correct and, for the third one, a gap in the definitions, which was repaired; then read the rewritten passages and asked for no changes. | A separate session of Claude rederived all proofs and tested the theorems numerically. |
| [Different&nbsp;drums with&nbsp;the&nbsp;same sound](notes/isospectral-drums/) | Refereed an earlier manuscript, checked its examples and counts with its own programs, and reviewed the note; the repairs it asked for were made. Its search of the literature was not completed. | Another session of Claude checked the text with programs written from the text alone. |
| [Untying&nbsp;knots with&nbsp;4-moves](notes/four-move-3-bridge-knots/) | Refereed an earlier manuscript, judged the theorems to be correct, checked the finite facts with its own program, and asked for corrections, which were made. It then checked the parts that were added later. | Another instance of Claude, which had not written the note, read the final text line by line and checked the finite facts with two programs of its own. |
| [Generators&nbsp;of the&nbsp;Torelli group (question of&nbsp;Johnson)](notes/torelli-group/) | Refereed the manuscript of version 1 and the parts that were changed after that; found no gap and asked for clarifications and corrections, which were made. It then read the new parts of version 2, found no error in the results, and proposed a better argument for one step, which is used now. | A separate session of Claude refereed the new parts of version 2 and found no error; another one checked the final text. The algebraic part of the induction step was also checked with the proof assistant Lean 4; the rest of the proof was not. |
| [Round&nbsp;trips in&nbsp;claw-free networks (Matthews and&nbsp;Sumner)](notes/claw-free-treewidth-7/) | Refereed an earlier manuscript in two parts, found no gap in the proofs, and asked for corrections (a false remark, incomplete definitions, an inaccurate description of a program), which were made. It then read the final text, found no gap, and repeated the computation for treewidth 7 with the programs of the note. | Two other sessions of Claude, one before and one after the final version was written, went through the proofs and checked the finite part with programs of their own. |
| [Splitting&nbsp;all subsets into&nbsp;chains (Shearer and&nbsp;Kleitman)](notes/orthogonal-chains/) | Refereed the manuscript in three separate sessions, one for each part; each took the other parts for granted. They found no gap and asked for clarifications, which were made. It then compared the final text with the manuscript, and it checked the decompositions for n = 14 and 15 with a program of its own. | A session of Claude that had not taken part in the search refereed the whole manuscript, and another one rederived the whole proof from the final text; neither found an error in the proof. Two sessions checked the files for n = 14 and 15 with programs of their own. |
| [League schedules with&nbsp;the fewest&nbsp;trips](notes/sports-schedules/) | Checked the results of version 1 for 18, 24 and 26 teams, and then a draft of the whole version 2, with its own programs. It found no error in the mathematics; its corrections of the wording were made. (The note says this on page 8; the Zenodo page does not mention it.) | A separate run of Claude checked the lower bounds and the schedules with its own programs before it read ours. |

Each note says this in more detail, mostly in the part "How this was produced".

One result has been taken up outside: on 24 December 2026 the [record table](https://cohn.mit.edu/sloane/) of sphere coverings, maintained by the mathematician Henry Cohn, listed the six arrangements of the first note. Four of them, for 62, 63, 81 and 96 caps, were still listed on 30 December 2026. For 65 and 67 caps, the tables now list better arrangements by Arun Kishore Ramakrishnan. We do not know what was checked before they were entered, so we do not count this as a review.

## What this means

Reading by AI systems is not peer review. Both systems can miss the same gap, and a wrong proof can sound convincing. Errors are possible in every note.

With one exception (see below), the programs check only what is finite: a list of cases, a schedule, a set of points. You can run them yourself. They do not check the argument that leads from the theorem to the list, and they were written by an AI system, too.

When a note says that we know of no earlier proof, this rests on searches made by AI systems. Such searches can miss things.

## What would change the status

- A human expert reads a note, or one step of it, and says what they found.
- A journal accepts the note after peer review.
- A proof assistant such as Lean checks the whole proof. So far this is so for one note, [the possible numbers of bases of a matroid](https://doi.org/10.5281/zenodo.25647666). There it remains for a reader to confirm that the formal statement says the same as the conjecture.
- Somebody else writes a program that repeats the computation.

The page of the note will then say what was checked and by whom, if they agree to be named.

## Mistakes

Please report them as an [issue](../../issues). If a mistake is found in a published note, the note is corrected in a new version on Zenodo, where the old version stays visible, and the mistake is listed here.

**Corrections so far:**

- *Generators of the Torelli group:* version 1 credited the lower bound to the wrong paper of Dennis Johnson (1985 instead of 1980). Version 2 corrects the history. The theorems are the same.
- *Normal angles and the combinatorial spread of convex polytopes:* version 1 presented a proof of Gromov's angular spread theorem as new. Karim Adiprasito had published a short elementary proof with a much better bound on 13 September 2026. [Version 2](https://doi.org/10.5281/zenodo.25647656) says so. The theorems are the same.
- *Periodic tilings and tiles with forbidden symmetries:* version 1 did not mention that an important special case follows from a theorem of P. Kalugin and A. Katz (2019), and it contained a wrong remark on tilings without periods. [Version 2](https://doi.org/10.5281/zenodo.25647659) corrects both. The theorems are the same.
- *The possible numbers of bases of a matroid:* version 1 did not mention an earlier partial result of A. Vázquez Velasco, public since 22 December 2026. [Version 2](https://doi.org/10.5281/zenodo.25647666) gives this credit and adds a formal proof in Lean. The theorem is the same.

The second versions of the notes on league schedules and on chains of subsets have stronger results than the first ones; they do not correct an error in a theorem.
