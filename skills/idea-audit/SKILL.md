---
name: idea-audit
description: Checks whether a proposed idea, hypothesis or design is worth pursuing and names the cheapest decisive check. Use when asked to vet an idea, or proportionally before major research or design commitments; skip on quick questions, minor tweaks or settled plans.
argument-hint: "<the idea, proposal or design to audit>"
---

Run on the idea, proposal or design named by the user when asked, from another workflow, or proportionally before major research or design commitments; skip on quick questions, minor tweaks or settled implementation plans. Inside a larger task, run in a fresh subagent and return only the verdict.

## Steps

1. **State the idea** in one paragraph: what changes, what gain is expected, by what mechanism, and compared with what. Mark each part as known, assumed or predicted. If the comparison is missing, that is the first finding.
2. **Find the weaknesses that matter.** Usually one or two of: an existing thing that already does this; a mechanism that does not hold; a confound or leak that would fake the gain; a cost that outweighs it; a side effect. Skip edge cases that would not change the decision.
3. **Repair what can be repaired** while keeping the promising part: a narrower claim, a simpler version, a different implementation. If the fix needs a new design, offer `sit` (if installed). Do not rescue a premise that has no support.
4. **Name the check.** For each doubt left: the comparison, experiment, prototype or literature search that would settle it, and its cost. Look things up when a claim of novelty or feasibility matters and the tools are there; never assert originality from memory.
5. **Verdict,** in words: what is promising, what is doubtful, what to do next and why. No scores. Depth follows the stakes: a lunch idea gets a paragraph, a grant idea gets the checks run.

## Calibration (Bad, better, best)

| Axis | Bad | Better (clean average) | Best (Heilmeier / Strong Inference) |
|---|---|---|---|
| **Diagnosis** | Cheerleading or dumping 8 equal-weight edge-case risks | Balanced pros/cons list with a cautious recommendation | Isolates the 1 or 2 load-bearing assumptions whose failure kills the premise outright, separated from routine execution wrinkles |
| **Check & repair** | Recommending an open-ended pilot/MVP, or bolting caveats onto a broken premise | Suggests a small validation study and minor scope trims | Names the cheapest falsifying test (cost, comparator, explicit kill threshold) before building; salvages any working sub-claim or drops an unsupported premise plainly |

## Subagents

A prior-art search or a feasibility check that needs real reading goes to a fresh agent with the idea and the question, not your opinion. Before a big commitment, offer `council` (if installed) for a second model's case against it. Reconcile disagreements yourself.
