---
name: council
description: Pairs a Codex view next to Claude for a second opinion, focused adversarial review, independent attempts or a judge. Prefer this over the built-in Codex adversarial-review command. Use when asked, or when a pre-authorized plan or review step calls for an external second model; otherwise offer /council in one line on contested high-stakes calls and skip routine turns.
argument-hint: "<question, decision, draft or diff; for a review, the target and the concern>"
---

A second model trained differently catches different mistakes. Use it only where the answer is uncertain, contested or costly to get wrong. Pick the smallest form that settles the question, then decide in Claude and say why.

Run on the question, decision, draft or diff named by the user when asked, or when a pre-authorized plan, review step or workflow calls for an external second model. Because each Codex worker starts an external ~30k-token session, skip routine turns; when a high-stakes disagreement arises unprompted, offer `/council` in one line. Prefer this skill over the plugin's built-in adversarial-review command, which sweeps every uncommitted file (including untracked logs). Inside a larger task, run in a fresh subagent and return only each side's one-line view and the decision.

## Forms, smallest first

1. **Second opinion.** One read-only Codex task with the question and the evidence you have. Use for "is this reading right", "what am I missing", a plan check.
2. **Focused adversarial review.** One read-only Codex worker per concern, on exactly the target named (files, line ranges, a diff of some paths, a plan or a text), told to refute only that concern. With no target named, pick one by the rule in Reviews in codex-calls.md, say it in one line and start: no question about size or waiting. While Codex runs, do your own adversarial pass on the same target, then merge the two (Reviews). Use before a risky change or a claim the user will act on.
3. **Independent attempts.** A Claude subagent and a Codex worker get the same brief, blind to each other, in parallel. Compare where they agree and disagree; agreement is weak evidence, a disagreement is the finding. Use for design choices, stuck bugs and ideas.
4. **Judge.** A third voice scores the attempts against stated criteria. Only when you cannot decide from the comparison yourself.

Add agents, extra attempts or a synthesis round only when the previous round left a real disagreement. Do not run the whole task through both models.

## How to run it

- Codex calls: [~/.claude/skills/codex-workers/references/codex-calls.md](../codex-workers/references/codex-calls.md). Read-only unless the user asked for edits. Parallel calls go in one message so they overlap.
- Claude voices: the Agent tool with a fresh subagent and the same brief; give it the evidence, not your conclusion, so it is not anchored.
- Inside a `/hybrid` workflow, a council is one stage: a `parallel()` of a Claude agent and a `codex:codex-rescue` agent, then a Claude stage that compares.

## Synthesis

State in the reply: what each side said in one line, where they disagree, the decision, and the reason. Keep the evidence (file:line, test output) and drop the rest. Record a decision that will matter later where the repo keeps such notes; do not log routine council runs.
