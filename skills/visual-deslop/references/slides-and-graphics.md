# Slides, diagrams and non-data graphics

Visual and layout suggestions for presentations, slide decks, architecture diagrams and concept figures. Pair with `tufte-data-viz` (if installed) for quantitative charts, and `writing-for-readers` (if installed) for slide message order and heading style.

## Presentations and slide decks

- **Repeated 3-column card slides:** putting three identical rounded boxes (colored top bar, stock icon, short paragraph) on slide after slide so every point gets equal weight. **Prefer:** varying layout to fit the argument, with one dominant visual, number or comparison and generous open space. **Keep when:** comparing three genuinely parallel options side by side.
- **Wall of bullets instead of visual evidence:** 6 to 8 full sentences in small text. **Prefer:** *Assertion-Evidence* style (Michael Alley): put the proof (chart, diagram, screenshot or concrete example) on the slide and keep the spoken narrative in presenter notes.
- **Topic-only titles on decision decks:** labeling a slide `"Q3 Metrics"` when the audience needs the takeaway. **Prefer:** a short claim on decision decks or a short noun phrase on reference and academic decks (see `writing-for-readers` if installed), clearly larger than body text.
- **Tiny text, pasted notebook charts and unpointed visuals:** raw 8pt screenshots, dense unreadable tables, or clean charts/code blocks dropped onto a slide leaving the audience guessing where to look. **Prefer:** *The Economist* / *Financial Times* talk-chart legibility (typically at least 18 to 20pt body text and 14pt chart labels on a 16:9 slide); dim surrounding context and pre-highlight the single curve, region or code line that proves the title claim, and cut unread columns.
- **Cluttered frames and jumping titles:** heavy borders, decorative swirls, repeated footers and logos eating the canvas, or headers shifting position between slides. **Prefer:** one locked title baseline and margin grid across the deck, minimal framing, and open space around the visual.

## Diagrams and non-data graphics

If a specialized scientific-figure skill is already active in the session, defer to it. Otherwise consider these checks:

- **Box-and-arrow spaghetti:** crossing edges and unlabeled arrows where data flow, control, ownership and time blur together. **Prefer:** one reading direction (left to right for flow or time, top to bottom for layers), clean routing, and labeled arrows.
- **Arbitrary rainbow boxes:** coloring 7 parts in 7 bright hues purely for variety. **Prefer:** *Nature*-style visual logic: neutral structure, color tied to semantic role or group (typically up to 4 or 5 roles), and the strongest accent saved for the main path or new part.
- **Clipped text and colliding labels:** text overflowing boxes, labels crossing arrows, tiny rotated text or zero padding. **Prefer:** comfortable padding, horizontal readable text, and visual inspection of the render. In SVG, `<text>` does not auto-wrap: use explicit `<tspan>` lines (about `0.6em` per character), shorten connectors by arrowhead length so arrows touch borders cleanly, and add a halo (`paint-order: stroke`) behind labels crossing lines.
- **Clipart and fake data curves:** generic icons standing in for real objects, or wavy curves invented without real values. **Prefer:** accurate shapes or clean simple blocks, and arrows or labeled sketches for qualitative trends.

## Bad, better and best examples

**1. Technical or executive slide**
- *Bad:* Title `"Migration Update"`; three identical blue-striped cards with emojis and four sentences each.
- *Better (clean average):* Title `"Edge migration cut tail latency"`; three short bullets beside a clean before/after chart.
- *Best:* *Assertion-Evidence* + *FT* clarity: title states the claim (`"Moving checkout to edge workers cut 99th-percentile latency from 420ms to 68ms"`); one large before/after plot with direct labels and a marked 100ms target line carries the slide; a quiet bottom line states the trade-off (`"+18% compute cost; cold starts handled with warm pools"`).

**2. System architecture or multi-panel concept diagram**
- *Bad:* 10 differently colored boxes with diagonal crossing arrows, clipped labels, a side color legend, and mismatched panel styles.
- *Better (clean average):* Neutral boxes ordered left to right with orthogonal labeled arrows and shared panel styling.
- *Best:* *Nature* / clean engineering architecture clarity: left-to-right flow across faint dashed trust or subsystem regions (`Public Edge`, `Core Services`, `Storage`), consistent color and shape per entity across panels, one accent tracing the focal path, and solid vs dashed labeled arrows separating synchronous calls from async events.
