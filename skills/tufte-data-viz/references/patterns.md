# Chart upgrades and varied colorblind-safe palettes

Gold-standard Bad, better and best chart upgrades plus varied palette starting points. Treat palettes as options to fit the subject and venue, not one fixed house look.

## Bad, better and best chart upgrades

**1. Continuous group summaries with uncertainty**
- *Bad:* Vertical bars with unlabeled T-shaped error bars ("dynamite plot") hiding distribution shape and sample size, plus a legend repeating the x-axis.
- *Better (clean average):* Sorted horizontal dot-and-interval plot with direct labels and interval type in the subtitle (`mean ± 95% CI, n = 48`).
- *Best (Nature / Science):* Light jittered or beeswarm raw points (moderate n) or violin/boxen/ECDF layers (large n) behind a bold median/mean marker and 95% CI bar, sorted by value, with the baseline or chance line drawn across the panel and both the estimator and unit of replication stated (`95% CI across 12 sites, n = 48`).

**2. Multi-series trends over time**
- *Bad:* 9 bright rainbow lines inside a dark border box with a side legend, rotated dates and generic title `"Monthly Metrics Over Time"`.
- *Better (clean average):* Muted palette, light horizontal gridlines, horizontal top legend, clean date ticks and descriptive title.
- *Best (Financial Times / The Economist / Our World in Data):* Either **highlight over muted context** (background series in light neutral grey, 1 or 2 focal series in a strong venue-appropriate accent color with direct right-end labels and a takeaway headline + unit subtitle) or **small multiples** on shared axes with faint copies of peer series in each panel and one annotation marking the event where the trend shifts.

**3. Before-after or two-group comparison**
- *Bad:* Clustered grouped bars across 10 categories forcing pair-by-pair height comparisons.
- *Better (clean average):* Sorted horizontal paired bars or a difference bar chart (`After − Before`).
- *Best (FT Visual Vocabulary):* **Dumbbell chart** (connected dots per category sorted by size or change) or **slopegraph** when rank reversals matter, coloring gains and drops distinctly with direct endpoint values.

**4. Part-to-whole composition**
- *Bad:* 8-slice pie or donut chart with tangled leader lines to tiny percentages.
- *Better (clean average):* Sorted horizontal bar chart from a zero baseline with direct percentages.
- *Best:* Sorted horizontal bar chart with top categories highlighted and small categories folded into muted `"Other (4 items)"`, or a clean 2- to 3-slice pie or stacked bar only when one dominant share (`74%`) is the story.

**5. Two metrics with different units or competing objectives**
- *Bad:* Dual y-axes whose crossing points shift whenever either axis rescales, or separate bar charts hiding the trade-off.
- *Better (clean average):* Two separate side-by-side charts with clear units.
- *Best:* For time or ordered x-axes, **vertically stacked aligned panels** sharing one x-axis (or an **indexed chart**, `Base = 100`, for relative growth). For categories (such as models across accuracy and latency), **side-by-side aligned panels sharing one sorted horizontal y-axis**, or a **2D Pareto trade-off scatter** marking the better corner and muting dominated options.

**6. Actual-vs-target KPIs and dense analytical tables**
- *Bad:* Speedometer gauges, oversized KPI tiles with bare numbers, or heavy grid-boxed spreadsheet pastes with ragged decimals and red/green cell fills.
- *Better (clean average):* Plain horizontal bars with a target line; tables with light horizontal rules, shared units in headers and right-aligned numbers.
- *Best (Stephen Few / Tufte):* Compact **bullet graphs** (actual bar against a target tick over subtle poor/ok/good bands) for KPIs; analytical tables with right-aligned `tabular-nums`, sorted rows, a heavier rule above totals, and a small inline **sparkline** (shared time span, end value labeled, faint target band) beside each metric.

## Example colorblind-safe palettes (vary by project)

Choose colors that fit the topic, venue or brand rather than repeating one default accent everywhere. **Contrast note for small text on white:** lighter hues below (such as orange `#E69F00`, sky blue `#56B4E9`, sand `#DDCC77`, cyan `#88CCEE`) read cleanly as filled bars or thick marks, yet fall below 4.5:1 for small text on white. Use dark ink `#111827` (or darkened >= 4.5:1 shades) for small labels and colored subtitles on light canvases.

- **Okabe-Ito (crisp technical/scientific, up to 7):** Blue `#0072B2`, Vermilion `#D55E00`, Bluish green `#009E73`, Orange `#E69F00`, Sky blue `#56B4E9`, Reddish purple `#CC79A7`, Charcoal `#222222`.
- **Paul Tol Muted (softer editorial/multi-group, up to 8 + missing grey):** Indigo `#332288`, Cyan `#88CCEE`, Teal `#44AA99`, Green `#117733`, Sand `#DDCC77`, Rose `#CC6677`, Wine `#882255`, Purple `#AA4499`; Pale grey `#DDDDDD` for missing or "Other".
- **Editorial highlight styles (vary by venue):** *FT-inspired* deep teal `#0D7680` or claret `#990F3D` + oxford `#0F5499` on light neutral or soft paper; *Economist-inspired* bold crimson `#E3120B` + slate/teal peers; *Observable / Tableau 10* for rich multi-category dashboards; or domain-native colors (brand accents, biological/physical conventions) checked for colorblind safety.
- **Context and guides (light canvas):** keep peer series (`#8494A7` to `#CBD5E1`) clearly lighter than your main accent plus thinner/smaller so grayscale print preserves hierarchy; use `#E5E7EB` (or ~10% black alpha, not both) for faint gridlines, `#4B5563` for secondary ticks and `#111827` for primary ink.
- **Sequential and diverging:** `viridis`, `cividis` (strongest colorblind safety), `magma`/`plasma` (trim pale ends on white), ColorBrewer `Blues`/`YlGnBu`/`PuBuGn`; diverging `RdBu`, `PuOr`, `BrBG`, `PiYG` centered explicitly on 0 or a target (avoid rainbow, `jet` and red-green `RdYlGn`).
