---
name: results-page
description: Builds one self-contained results page from finished, verified analyses, for a cold reader such as a PI deciding whether to invest.
disable-model-invocation: true
---

The reader is **cold**: they know the field, not the project, and decide from this page alone.

## Steps

1. **Catalogue.** Have a subagent list every finding across the analyses, including ones an earlier draft dropped. For each: one plain sentence, the key number with its comparison and interval, the test set, the source file, its status (registered, exploratory or withdrawn), and whether the draft has it and, if not, why. Done when every analysis on disk is placed as main, supplement or dropped-with-reason, and withdrawn results are out.
2. **Facts.** Have a subagent collect the data, model, training and test-set facts the page needs, each with its source. Anything it cannot trace is marked unverified and stays off the page. Done when every number in the data and model sections has a source.
3. **Draft in pitch order** (HTML page by default, or Markdown if requested; keep the core blocks and include conditional blocks only when they fit the study):
   - *Core:* bottom line (what we made or learned, and why it merits more work); problem and bet; what we built (diagram, data, models or system); how we tested (baselines, readouts, measures and chance levels); findings grouped in parts with claim headings; limits, what we do not claim, and what an expert will ask; next steps and a recommendation.
   - *When applicable:* pre-specified vs exploratory analyses and departures from a plan when one existed, a worked example figure (chosen by a stated rule, with rule and hit rate in the caption), what is new, benchmarks (pending cells blank), what exists and what it cost, and a short glossary (only when specialized terms would slow the target reader).

   Done when every catalogued main finding sits in a section.
4. **Figures.** When figures are needed, one script draws every figure from the results files and writes every plotted value, with its source, to a numbers file. A figure stays only if a sentence cannot say it. In HTML, embed script-drawn figures directly as inline SVG or data URIs so the page stays self-contained. Done when the script reruns cleanly and every caption's first sentence is the finding.
5. **Verify.** Run two independent subagents on the draft:
   - a **number check**: every number and causal word against its source, flagging overstatement;
   - a **cold-reader audit**: every term with where it is first used and where it is defined, plus sentences that stumble and what a PI would still miss.

   Apply every item or state why not. Repeat up to two rounds, and note any remaining unresolved items in the final report.
6. **Deliver.** Confirm with the user before committing or publishing; then write/publish to the agreed target, commit the source and figure script if approved, and report the path or link, what changed, and anything left unverified.

## Rules

- Define each specialized term, acronym, model or dataset once in plain words where it first appears (1-clause glosses in the bottom line only for terms needed to read it).
- Say plainly when the main hypothesis failed.
- Prose follows `writing-for-readers` (if installed); where this skill sets page order, captions or preregistration disclosures, this skill wins; figures follow `tufte-data-viz` and page layout follows `visual-deslop` if installed.
