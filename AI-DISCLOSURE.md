# AI disclosure

- The results, the proofs, the programs, the texts and the pictures were made by AI systems.
- The author is not a mathematician and has not checked the proofs or the programs.
- As of 24 December 2026, none of the notes is peer-reviewed, and as far as we know no human expert has checked any of them.

## Who did what

**Sami Bouchebaba**, the author, chose the goals, directed the AI systems, and decided what to publish.

**Claude** (Anthropic) searched for open problems, found the results and the proofs, wrote and ran the programs, and wrote the notes. It also made the pages and the animations of this repository, including this page. Other sessions of Claude, which had not written the text, were the first readers. That helps to find slips, but it is not an independent opinion, because it is the same AI system.

**GPT-6.3 Astra** (OpenAI) is a second AI system from another company. It was used as a second reader and checker. What it did differs from note to note:

| Note | GPT&#8209;6.3&nbsp;Astra&nbsp;(OpenAI) | Further&nbsp;checks&nbsp;by&nbsp;AI&nbsp;agents |
|---|---|---|
| [Covering&nbsp;a sphere&nbsp;with equal&nbsp;caps](notes/sphere-coverings/) | Wrote two programs of its own without reading ours. Both agreed with the note for all six arrangements. The note mentions no refereeing of the text. | The two verification programs were written separately by two agents. Two more agents reviewed the comparison with the record table and the mathematics. |
| [Untying&nbsp;knots with&nbsp;4-moves](notes/four-move-3-bridge-knots/) | Refereed an earlier manuscript, judged the theorems to be correct, checked the finite facts with its own program, and asked for corrections, which were made. It then checked the parts that were added later. | Another instance of Claude, which had not written the note, read the final text line by line and checked the finite facts with two programs of its own. |
| [League schedules with&nbsp;the fewest&nbsp;trips](notes/sports-schedules/) | Checked the results of version 1 for 18, 24 and 26 teams, and then a draft of the whole version 2, with its own programs. It found no error in the mathematics; its corrections of the wording were made. (The note says this on page 8; the Zenodo page does not mention it.) | A separate run of Claude checked the lower bounds and the schedules with its own programs before it read ours. |

Each note says this in more detail, mostly in the part "How this was produced".

One result has been taken up outside: since 24 December 2026 the [record table](https://cohn.mit.edu/sloane/) of sphere coverings, maintained by Henry Cohn, lists the six arrangements of the first note. We do not know what was checked before they were entered, so we do not count this as a review.

## What this means

Reading by AI systems is not peer review. Both systems can miss the same gap, and a wrong proof can sound convincing. Errors are possible in every note.

The programs check only what is finite: a list of cases, a schedule, a set of points. You can run them yourself. They do not check the argument that leads from the theorem to the list, and they were written by an AI system, too.

When a note says that we know of no earlier proof, this rests on searches made by AI systems. Such searches can miss things.

## What would change the status

- A human expert reads a note, or one step of it, and says what they found.
- A journal accepts the note after peer review.
- A proof assistant such as Lean checks the proof.
- Somebody else writes a program that repeats the computation.

The page of the note will then say what was checked and by whom, if they agree to be named.

## Mistakes

Please report them as an [issue](../../issues). If a mistake is found in a published note, the note is corrected in a new version on Zenodo, where the old version stays visible, and the mistake is listed here.

**Corrections so far:** none for the notes in this repository (24 December 2026). Version 2 of the note on league schedules has stronger results than version 1; it does not correct an error.
