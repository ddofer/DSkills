# UI and dashboard smells

Common machine-generated interface patterns, suggested fixes, and when to keep them. Treat as judgment cues, not rigid rules.

## Strong smells (usually worth fixing)

- **Developer copy and wrong-layer jargon in the UI:** exposing prompt instructions, tech stack or internal schema to end users ("All files processed locally in your browser", "Built with React", "Save record_type: primary"). **Prefer:** the user's own domain terms (*GOV.UK* plainness). **Keep when:** target users are specialists who rely on exact domain vocabulary (such as `MRN`, `HTTP 429`, `p-value`), or local-only processing answers a real privacy worry right beside a sensitive file upload (medical, tax, credentials).
- **Fake section tags above headings:** tiny all-caps spaced tags above every heading (`01 // OVERVIEW`). **Prefer:** a clear heading and spacing. **Keep when:** indices, serial IDs, timestamps or code views need a fixed-width label.
- **Fake live badges and pulsing dots:** pulsing dots or permanent pills (`LIVE`, `ACTIVE`, `OPTIMAL`) on static or normal states. **Prefer:** motion for work in progress and high-contrast badges for non-default or warning states (`OFFLINE`, `3 FAILED`). **Keep when:** an ops or clinical tool needs a quiet, non-pulsing environment tag (`PROD`) to prevent mode errors.
- **Nested cards and colored top stripes:** bordered cards inside bordered cards, or decorative colored top bars. **Prefer:** grouping by spacing, alignment, type size and light rules. **Keep when:** each card is a separate clickable, draggable or browsable catalog item.
- **Row of identical metric boxes:** 4 to 6 oversized summary cards with bare numbers, decorative mini-waves, or totals that disagree with the table below, pushing the workspace off screen. **Prefer:** a compact comparative strip (value vs target or prior period, bound to real data) above or beside the workspace. **Keep when:** a wall display exists only to show 3 or 4 headline numbers from across the room.
- **Emoji on every heading or link:** stamping an emoji before each nav item, heading or bullet. **Prefer:** plain labels, or one consistent icon set where icons speed scanning. **Keep when:** users choose emojis as markers (notebooks, folders, reactions).
- **Redundant button help and unexplained disabled buttons:** help text repeating the button, or a disabled button that hides why it is off. **Prefer:** a clear action verb on the button (`Sign off selected`), with the missing requirement noted beside it and reachable on screen.
- **Demo-data-only screens:** layouts that break on 0 items, 10,000 items, 45-character names, slow loads or errors. **Prefer:** real empty, loading, error and overflow states, keeping test triggers out of visible UI (use natural filters or hidden URL parameters rather than "Demo: Simulate Offline" buttons).
- **Unclear controls, alert-color bleed and backwards confirmation:** static tags styled like clickable filters, clickable text hidden as body copy, missing `:focus-visible` rings, bright red delete links on every row of a view where red means critical status, or unguarded 1-click deletes beside routine edits buried in modals. **Prefer:** clear interactive cues, muted resting row-delete links when red signals status, and confirmation matched to mistake cost (inline save for drafts, explicit Save/Apply for external or production side effects, undo for reversible deletes, typed confirmation only for irreversible high-impact deletes).

## Weak smells (consider fixing when several stack up)

- **One-size AI themes:** default dark neon-purple blurs, or the reverse cliché of warm cream, oversized serifs, terracotta and `//` tags. **Prefer:** palette, surfaces and typography drawn from the product's world; dark themes, bold color and purple all work when they fit the domain or brand.
- **Dark-mode halation and flat layers:** pure `#000`/`#FFF` contrast or invisible dark shadows. **Prefer:** stepped surface lightness with light 1px borders and softer accents on dark backgrounds.
- **Sloppy tables, typography and viewport clipping:** left-aligned ragged numbers, faint grey copy, 120-character prose lines, cramped line-height, running prose under 15px, bold+italic stacking, more than two font families, or `100vh; overflow: hidden` clipping on laptop (`1280x720`) and mobile screens. **Prefer:** right-aligned `tabular-nums`, shared units once in column headers (or a separate quiet Unit column when rows mix units, as in clinical assays), running web prose around 15 to 25px with 120 to 145% line-height and 45 to 75 characters per line (13 to 14px `tabular-nums` is fine in dense tables and secondary metadata; +5 to 12% letter-spacing on short all-caps), and clean desktop and narrow-width reflow.
- **Marketing hype and slogans:** startup buzzwords on utilities or login screens. For prose cleanup, use `writing-for-readers` and `deslop` if installed.

## Bad, better and best examples

**1. Status indicator (ops or clinical tool)**
- *Bad:* Pulsing green dot and hardcoded `OPTIMAL / LIVE` pill in the header.
- *Better (clean average):* Remove fake telemetry; show a badge only on errors.
- *Best:* Quiet, non-animated environment bar (`PROD · us-east-1 · synced 14s ago`, instrument-panel restraint) that switches to high-contrast warning state with elapsed downtime and a retry button only when sync drops.

**2. Dense data table**
- *Bad:* Rounded cards in a grid, or a heavy boxed table with left-aligned ragged decimals, repeated `USD` in every cell and rainbow pills.
- *Better (clean average):* Hairline row dividers, `(USD)` once in the header, consistent decimals, muted normal status.
- *Best:* High-density clarity (*McMaster-Carr* / *Swiss rail timetable* discipline): right-aligned `tabular-nums`, sortable headers with units, heavier rule above totals, muted resting row actions, and inline detail expansion that keeps scroll and focus.

**3. Empty state and forms**
- *Bad:* Marketing tagline, disabled `[Select pipeline]` with no picker, three generic feature cards, and a modal to rename one field beside an instant trash icon.
- *Better (clean average):* `"No pipelines yet."` + `[Create pipeline]`; inline rename with Save/Cancel; confirmation modal on delete.
- *Best:* *GOV.UK*-plain clarity: one plain sentence on what lives here, primary `[Create pipeline]` + secondary `[Load sample]` or CLI snippet; low-risk edits inline (explicit Save for production config), reversible delete with an undo banner, and typed confirmation only when deletion breaks live dependencies (listed plainly).
