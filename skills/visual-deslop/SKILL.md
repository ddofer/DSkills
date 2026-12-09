---
name: visual-deslop
description: Removes visual and UI AI slop from web UIs, dashboards, HTML pages, UI tables, slide decks, diagrams and non-data graphics. Use when building, redesigning, reviewing or cleaning up an interface, page, deck or diagram. Pair with tufte-data-viz for quantitative charts.
argument-hint: "<file, component, page, deck or graphic>"
---

# Visual deslop

Apply to the component, page, deck or graphic named by the user (or active in the conversation).

Less is more. Every visual element should help the user read the screen, see real state or take the next step. If a border, badge, gradient or animation does none of those, cut it.

Treat everything here as suggestions and defaults, not a ban list or a fixed house style. Leave taste to your own judgment for the domain: color, gradients, cards, badges, emojis and dense grids all earn their place when the task calls for them. Vary palette and tone by product rather than defaulting to one recurring look, whether dark-mode purple blobs or warm-paper editorial serifs.

Load only the reference(s) matching your medium:

- Web UIs, dashboards, HTML pages and interactive tools: [`references/ui-smells.md`](references/ui-smells.md)
- Presentations, slide decks, diagrams and non-data graphics: [`references/slides-and-graphics.md`](references/slides-and-graphics.md)
- Quantitative charts, plots and statistical figures: pair with `tufte-data-viz` if installed.
- General prose, copy and slide message order: use `writing-for-readers` and `deslop` if installed.

## Bad, better and best

Cutting slop gets you to **Better (clean average)**, where frontier models often stop. **Best** aims for gold-standard craft fitted to the field: think *GOV.UK* for plain copy and accessibility, *McMaster-Carr* or *Swiss rail timetables* for high-density speed, *instrument panels* for quiet status clarity, *Assertion-Evidence* talks for slides, and *Nature* or *Financial Times* for diagrams.

| Axis | Bad (slop) | Better (clean average) | Best (gold-standard craft) |
|---|---|---|---|
| **Hierarchy** | Equal-weight card grid; headline barely larger than body | Clear main area; spacing separates groups before borders | Main content dominates (quiet restraint, or *McMaster-Carr* / timetable aligned density when experts scan fast) |
| **Decoration** | Nested borders, tiny all-caps section tags, pulsing static dots, filler icons | Extra borders, badges and icons cut; flat surfaces | Lines, color and motion carry meaning only: state changes, grouping or reading path; labels used as a last resort |
| **Copy** | Developer jargon or stack notes, startup hype, help text repeating a label | Plain labels; internal plumbing cut | *GOV.UK*-plain user language; caveats appear only where they answer a real worry |
| **Interaction & safety** | Competing primary buttons, mystery disabled controls or uniform modals | One primary button, generic spinner, confirm dialog on delete | Reason beside blocked controls, feedback matched to latency, safety scaled to mistake cost (undo for reversible, typed impact for irreversible) |
| **Diagram & focus** | Rainbow boxes, crossing edges or unpointed pasted visuals | Neat neutral boxes or clean chart with legend | Dimmed context + one accent on the proving path/region, distinct line styles for link types, direct labels beside parts |
| **Edge cases** | Ideal demo data only (short names, no empty or error state) | Handles empty, long-label and error states | Holds under 0 items, high volume, long names and readable contrast |

## Steps

1. **Frame the target.** Name the medium, audience and main task, and load the matching reference(s). When building or redesigning, pick a real-world reference in the user's field (a timetable, lab sheet, print field guide, instrument panel) and decide what each visual signal (accent color, muted context, borders, motion) means before writing markup.
2. **Review or edit.**
   - **Review** (when asked to review or audit): return a ranked table of the worst problems (where, what is wrong, why it hurts the user, concrete fix), plus high-value layout upgrades. Skip nitpicks.
   - **Build or edit** (when asked to build or fix, or when scope is unclear): strip unneeded borders, badges and internal copy first; build structure with spacing, alignment and type size before boxes; choose colors and fonts that fit the domain; cover empty, loading and error states.
3. **Check before finishing.**
   - **Delete check:** drop any border, badge, icon, subtitle, shadow or animation if removing it loses no information, grouping or cue to act.
   - **Hierarchy and copy:** the main content stands out first, and every label makes sense to a user who never saw the prompt or codebase.
   - **Contrast:** aim for at least 4.5:1 on normal text (including button labels) and 3:1 on large text and non-text UI parts (control borders, icons, focus rings).
   - **Render and inspect:** when a browser, renderer or image tool is available, render at the target viewport or reading size and check for clipped text, colliding labels, low contrast and leftover chrome; fix in source and re-check. If no renderer is available, check markup and coordinates directly and note that the output was not visually rendered.
