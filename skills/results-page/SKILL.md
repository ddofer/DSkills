---
name: results-page
description: Builds one self-contained results page from finished, verified analyses, for a cold reader such as a PI deciding whether to invest.
disable-model-invocation: true
---

The reader is **cold**: they know the field, not the project, and decide from this page alone.

## Steps

1. **Catalogue.** Have a subagent list every finding across the analyses, including ones an earlier draft dropped. For each: one plain sentence, the key number with its comparison and interval, the test set, the source file, its status (registered, exploratory or withdrawn), and whether the draft has it and, if not, why. Done when every analysis on disk is placed as main, supplement or dropped-with-reason, and withdrawn results are out.
2. **Facts.** Have a subagent collect the data, model, training and test-set facts the page needs, each with its source. Anything it cannot trace is marked unverified and stays off the page. Done when every number in the data and model sections has a source.
3. **Draft in pitch order:**
   - bottom line: what we made or learned, and why it is worth more work;
   - a worked example figure, chosen by a stated rule, with the rule and the hit rate in the caption;
   - what is new, one claim per item;
   - what was tested in advance versus explored;
   - the problem and the bet;
   - what we built (diagram, data, models);
   - how we tested: every baseline, readout and measure defined in tables, with chance levels;
   - findings grouped in parts, each heading a claim;
   - uses and limits;
   - benchmarks, with pending cells left blank;
   - what an expert will ask;
   - departures from the plan;
   - what we do not claim;
   - what exists and what it cost;
   - next steps and a recommendation;
   - glossary.

   Done when every catalogued main finding sits in a section.
4. **Figures.** One script draws every figure from the results files and writes every plotted value, with its source, to a numbers file. A figure stays only if a sentence cannot say it. Done when the script reruns cleanly and every caption's first sentence is the finding.
5. **Verify.** Run two independent subagents on the draft:
   - a **number check**: every number and causal word against its source, flagging overstatement;
   - a **cold-reader audit**: every term with where it is first used and where it is defined, plus sentences that stumble and what a PI would still miss.

   Apply every item or state why not. Repeat up to two rounds, and note any remaining unresolved items in the final report.
6. **Publish** the page, commit its source with the figure script, and report the link, what changed, and anything left unverified.

## Rules

- Define each term, acronym, model and dataset in plain words where it first appears, including in the bottom line, which comes before the definitions.
- Say plainly when the main hypothesis failed.
- Prose follows `writing-for-readers`; where this skill sets page order, captions or preregistration disclosures, this skill wins; figures follow `tufte-data-viz` and page layout follows `visual-deslop` if installed.
