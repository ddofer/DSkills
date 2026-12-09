# Forms

What each kind of reader needs first, and what to leave out. The rules in `SKILL.md` still apply. For a paper see `paper.md`; for a rebuttal use `academic-rebuttal`.

## Calibration (Bad, better, best)

Frontier models easily clear **Bad** and stop at **Better (clean average)**. Aim for **Best**:

| Axis | Bad | Better (clean average) | Best (Williams / GOV.UK / Economist) |
|---|---|---|---|
| **Lead & scale** | Throat-clearing opener or bare numbers without context | Clean finding with one number and a baseline | Phenomenon is the subject of sentence 1; delta sits against a decision benchmark (chance, ceiling, target, cost), with the new point in the closing stress position |
| **Precision & limits** | Stacked hedges or boilerplate "Limitations" tail | Direct claim with a polite generic caveat | Plain verbs for actions, exact domain terms where precision earns its keep; limits stated as the exact regime boundary where the claim stops holding |
| **Stance & rhythm** | Symmetric "both sides have merits" or abstract filler | Polite, buzzword-free prose in uniform medium sentences | Varied sentence length anchored in concrete particulars; commits to one default with the observable condition that reverses it |

## README

The reader asks, in this order: what is this, is it for me, how do I run it?

- Open with what the thing does and who it is for, in a sentence or two a newcomer understands.
- Next, the shortest command that works, ready to paste, and what it prints or writes.
- Then what the user needs before that command works (install, data, access), the inputs and outputs, and the options people really use.
- Research code adds the commands that train and evaluate, where the weights are, and a results table with the exact command behind each row.
- Steps are numbered and start with a verb. Put the condition before the action ("On the login node, run…"). Examples use real names, not `foo`.
- Then the limits and traps a user will hit.
- Leave out the history, the design rationale, the tour of the code, how each check works inside and anything `--help` prints. Link to them. A small tool's README fits one screen.
- Done when a newcomer could run the first command from this page alone, and you have run every command on it.

## Results report or artifact

The reader decides something from this page: whether to believe the result and what to do next.

- Open with the bottom line in two or three sentences: what we learned, how sure we are, what we recommend.
- Then what the data are and how they look, in a few lines: what was measured, on what, compared with what.
- Then the findings. A long report lists them first, numbered, each a claim with its number and comparison. Each finding gets a section with a short heading (a takeaway claim or a short noun phrase, whichever fits best); one figure or table carries it, and the prose gives only the number a reader would quote. Define a term in a clause where it is first used, not in a glossary ahead of the result.
- Then the limits that change what to believe, next steps and, in a long report, a short glossary.
- Leave out the order things were done in, dead ends (unless knowing one saves the reader the same trip), checks that changed nothing, and file paths. Sources go in a list at the end.
- A section of a report is short: its claim, the evidence, what it means.

## Review of a proposal, design doc, plan or pull request

For an academic peer review (as reviewer or Area Chair), use `review-final-pass` if installed. For a proposal, RFC, plan or pull request, the author and team act on it:

- Open with what the work proposes or changes in your own words, then your call and the one or two reasons that decide it.
- Rank major concerns most serious first, and keep the list short: a long flat list buries the blocker. Each concern states what is wrong, where (file, line, section or figure), why it matters, and what would resolve it.
- Check the code, text, tables or tests before calling something missing, and verify every number or symbol you quote.
- Separate blockers (breaks correctness, safety or the central goal) from optional improvements and minor nits.
- Praise only what is specifically good. Judge the work against its stated goal rather than asking for a different project.

## Status note, email, handoff, pull-request text, reply at the end of a task

The reader was not watching. They want the outcome, then what they must do. If they were in the conversation, skip what they already know: give the answer, then only the facts they lack.

- First sentence: the outcome (done, partly done, blocked) and the one result that matters.
- Then what the reader must decide or do, each with the options, how hard each is, and your recommendation.
- Then what changed, how it was checked, what was not checked, and what is left. Every "done" names its check.
- Aim for a minute's reading, about 150 words. The full account and its tables stay in the notes. Give a path or link the reader can open; don't append them. Never cut to fit a failed or skipped check, a decision the reader owes, or a risk.
- Leave out the story of how you got there, the restated request and closing offers. Use only names the reader already has: no labels or run names coined during the work.
- Paths, commands and job ids the reader will need go in one block at the end.

## Slides

- One message per slide. Use a short claim (decision decks) or noun phrase (reference decks) as the title; the body is its evidence, usually one figure.
- Cut whatever you will not talk about.
- For slide layout and visual cleanup, use `visual-deslop` if it is installed.
