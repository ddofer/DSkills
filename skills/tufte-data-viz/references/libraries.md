# Plotting library gotchas

Non-obvious library defaults that cause cluttered charts, clipped exports or unreadable text. Override these in the figure script instead of patching exported images by hand.

## Matplotlib and Seaborn

- **Vector fonts and resolution:** set `plt.rcParams["pdf.fonttype"] = 42` and `plt.rcParams["ps.fonttype"] = 42` so PDF exports keep editable text instead of Type 3 bitmaps. For SVG, default `svg.fonttype = "path"` preserves exact glyph layout across machines, while `"none"` makes smaller editable SVGs when the font is installed. For PNG or slide exports, always pass `dpi=300` (default is 100). For >2,000-point scatter layers inside vector PDF/SVG, pass `rasterized=True` so files stay small.
- **Remove default clutter:** hide top and right spines (`ax.spines[["top", "right"]].set_visible(False)` or `sns.despine()`), drop legend frames (`frameon=False`), and call `ax.set_axisbelow(True)` so gridlines sit behind data marks.
- **Constrained layout, right-edge labels and subtitles:** prefer `layout="constrained"` over `bbox_inches="tight"` for matched journal figure sets (`bbox_inches="tight"` silently alters physical widths and causes mismatched LaTeX font sizes). Because `layout="constrained"` ignores `clip_on=False` text past `xlim`, expand `xlim` by ~15 to 25% on the right (or set explicit `fig.subplots_adjust(right=...)`) for direct endpoint labels, and expand `ylim` (`ax.margins(y=0.15)`) for bar labels. When adding a `fig.text()` subtitle or footer under `layout="constrained"`, reserve top/bottom room with `fig.get_layout_engine().set(rect=(left, bottom, width, height))` (the 4th argument is `height`, not `y_top`). Standard `ax.set_title()` supports one color only; skip multi-color subtitle hacks in Matplotlib unless using a dedicated library.
- **Diverging colorbars and small multiples:** `cmap="RdBu_r"` puts white at the data midpoint, not zero; when data span both sides of zero (`vmin < 0 < vmax`), center it explicitly with `matplotlib.colors.TwoSlopeNorm(vcenter=0)` or symmetric `vmin=-M, vmax=M` (for one-sided data, use a sequential scale or clamp the symmetric range so `TwoSlopeNorm` does not raise `ValueError`). For small multiples, pass `sharex=True, sharey=True` and use `fig.supxlabel`/`fig.supylabel` instead of repeating axis labels.
- **Physical size, tabular numerals and intervals:** compute `figsize` directly in inches from the real target width (~3.4 in single column, ~7.0 in double column, ~10 to 12 in 16:9 slide), pick a font with default tabular lining figures (DejaVu Sans, Liberation Sans, IBM Plex Sans or Arial; note Lato defaults to proportional figures), nudge colliding scatter labels explicitly (or with third-party `adjustText`), and pass explicit `errorbar=("ci", 95)` or `errorbar="sd"` in Seaborn.

## ggplot2 (R)

- **Quiet theme and alignment:** start from `theme_minimal(base_size = ...)` or `theme_classic()` with `panel.grid.minor = element_blank()`, light major gridlines on the value axis only, `plot.title.position = "plot"`, and `scale_y_continuous(expand = expansion(mult = c(0, 0.12)))` for bar-label headroom.
- **Direct labels and scales:** use `ggrepel::geom_text_repel()` for scatter points, or `geom_text()` at `max(x)` with `coord_cartesian(clip = "off")` and extra right `plot.margin` for line ends (use `ggtext` for inline colored subtitles). Use `scale_color_viridis_c(option = "cividis")`, `scale_fill_gradient2(midpoint = 0)` for centered diverging scales, or explicit Okabe-Ito vectors in `scale_color_manual()`.
- **Physical export:** `ggsave("fig.pdf", width = 180, height = 100, units = "mm", device = cairo_pdf)` for clean text and Unicode symbols (`−`, `±`, `μ`).

## Web SVG, Vega-Lite and Plotly

- **SVG and CSS:** reserve explicit viewBox margins for direct labels and ticks, apply `font-variant-numeric: tabular-nums` to ticks, callouts and tables, and estimate label widths conservatively (~`0.6em`/char) or measure in a headless browser.
- **Vega-Lite:** set `"config": {"view": {"stroke": null}}` to drop the default outer frame, pass `actions: false` in `vega-embed` for clean embedded reports, and supply explicit Okabe-Ito hex ranges on categorical color scales.
- **Plotly:** set `displayModeBar: "hover"` (or `false`) to hide toolbar clutter, clear grey plot backgrounds (`plot_bgcolor: "rgba(0,0,0,0)"`), and customize `hovertemplate` with plain domain labels and rounded units instead of raw variable keys.

## Analytical tables (LaTeX, HTML and Pandas)

- **Rules and alignment:** drop vertical gridlines and heavy boxes (`booktabs` `\toprule`/`\midrule`/`\bottomrule` in LaTeX; hairline row rules and a heavier rule above totals in HTML); left-align text, right-align numbers with `tabular-nums` (or LaTeX `siunitx` `S` columns), and put shared units once in column headers.
- **Precision and hierarchy:** keep consistent decimal places per column (typically 2 to 3 significant digits), sort rows by the main metric unless categories have a natural order, and mute secondary indices or row actions.
