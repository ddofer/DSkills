---
name: tufte-data-viz
description: Clear, honest quantitative charts, plots, statistical figures and report tables (matplotlib, seaborn, ggplot2, Plotly, Vega-Lite, SVG). Cuts chart clutter while keeping varied, colorblind-safe color, direct labels, honest scales and readable typography. Use when designing, scripting, fixing or reviewing plots, charts or data tables, including charts on slides or web pages, or on /tufte-data-viz. For surrounding UI, slide layout or non-data diagrams use visual-deslop.
argument-hint: "<script, data or figure>"
---

# Analytical data visualization

Target: $ARGUMENTS

Less is more. Let the data carry the figure: strip clutter, keep scales honest, and let readers see the comparison at a glance without hunting through a legend. Aim for gold-standard clarity: *Financial Times* (FT Visual Vocabulary), *The Economist*, *Our World in Data*, *Nature*/*Science* figures, and classic *Tufte* density (small multiples, inline sparklines, direct annotation).

**Use color freely and vary it.** Colorblind-safe color is one of the fastest ways to separate the main series from context, distinguish groups and encode magnitude. Do not default to bleak grayscale, and do not lock every chart to the same default blue. Pick palettes that suit the subject, venue or brand; cut decorative color, not meaningful color.

Treat everything here as suggestions and defaults, not rigid rules. Only graphical honesty (no misleading baselines, uncentered diverging midpoints or invented points) is non-negotiable. Follow the active document skill for captions (with `writing-for-readers` if installed, papers open captions with what is shown, while standalone reports and results pages may lead with the finding).

Load references only when needed:

- Gold-standard Bad/Good/Best upgrades and varied colorblind-safe palette options: [`references/patterns.md`](references/patterns.md)
- Matplotlib, seaborn, ggplot2, Vega-Lite, Plotly and SVG gotchas: [`references/libraries.md`](references/libraries.md)

## Three levels of contrast

Consider structuring each chart around three contrast levels:

1. **Main data (high contrast, chosen accent color):** the highlighted curve, focal group or threshold.
2. **Context (medium contrast, muted tones):** peer series, baselines, raw points or uncertainty bands.
3. **Guides (faint lines):** light gridlines along the value axis when they help read values, a clean baseline, plain ticks and a compact source/units note. Usually drop enclosing boxes, top and right spines, 3D effects and heavy dark grids.

When no single series is privileged, give series equal weight (typically up to 5 or 6 hues) or split into small multiples.

## Suggestions and defaults

- **Prefer accurate visual encodings:** position on a shared scale (lines, bars, dot plots, aligned small multiples) reads more accurately than stacked length, angle, area (pies, bubbles) or raw hue intensity.
- **Match chart form to data and sample size:**
  - *Continuous distributions:* for small or moderate samples (up to ~200 points per group), consider raw points (strip or beeswarm) behind a median or mean and interval rather than bars with error bars ("dynamite plots"). For large samples, prefer an empirical cumulative curve (ECDF), violin/boxen plot or quantile bands. When only summary intervals exist, use a sorted horizontal dot-and-interval plot (never fabricate jittered points).
  - *Proportions, rates, counts and crowded categories:* sorted horizontal bars or dot plots from a zero baseline avoid rotated labels (sort by value unless categories have a natural order).
  - *Overlapping lines (>4 series):* consider small multiples on shared axes (optionally with faint grey copies of other series in each panel) or 1 to 2 colored lines over muted context lines.
  - *Two-point comparisons and dense tables:* dumbbell plots or slopegraphs clarify before/after shifts; right-aligned tabular numbers with inline sparklines work well for analytical tables.
- **Color with meaning and colorblind safety:** pick varied, colorblind-safe palettes fitted to the domain (examples in `references/patterns.md`: Okabe-Ito, Paul Tol, editorial FT/Economist styles, Tableau/Observable, Viridis/Cividis, ColorBrewer `RdBu`/`PuOr`/`BrBG`). Center diverging scales explicitly in code on a meaningful midpoint, skip rainbow and red-green scales, and pair hue with lightness contrast, direct labels or shapes so figures survive colorblindness and grayscale print.
- **Label directly when space allows:** put series names at line ends (nudged apart if needed) or beside bars, and annotate key events or baselines on the plot. Keep a legend when direct labels collide or on dense spatial maps.
- **Keep scales and uncertainty honest:** start bars and area charts at zero, and avoid bars on log scales (use dots or lines and handle zeros explicitly). Lines and dot plots may zoom off zero when the axis range is clear. Show chance levels and baselines on the same axes. Avoid dual y-axes unless they are exact unit conversions (prefer stacked panels sharing an x-axis, side-by-side panels sharing a sorted y-axis, or indexed percent change). Always state what error bars show (SD, SE, 95% confidence interval or IQR) and report n.
- **Size for final reading dimensions:** set physical width, height and font sizes directly for the paper column, report or slide instead of plotting large and shrinking later. Keep text horizontal, format ticks simply (`$2M`, `40%`) and use tabular numerals.

## Steps

1. **Plan:** name the comparison, target medium and physical size, and choose the simplest high-precision chart form and a palette fitted to the subject.
2. **Script:** write one reproducible script rendering at target dimensions and resolution (vector PDF/SVG for papers and print; 300 DPI PNG or SVG for slides and web). When the figure feeds a report or paper, print or save a small CSV/JSON table of plotted values.
3. **Inspect at 100% reading size:** verify clean execution (exit 0), horizontal non-overlapping readable labels, units on every axis/colorbar, labeled error-bar estimator and n, centered diverging midpoints, strong text contrast (~4.5:1 on white), and clear hierarchy even in grayscale. Fix issues in the script and re-render.
