# DSkills

Modular skills for Claude Code, Codex and other agents that read the [Agent Skills](https://agentskills.io) format: plain writing, visual and data-viz craft, structured thinking, academic paper checks, and running Codex from Claude Code. By Dan Ofer.

## Skills

### Writing, visual and data-viz craft (universal)

| Skill | What it does | Starts |
|---|---|---|
| `writing-for-readers` | Clear writing for a reader who wasn't there: finding first, plain sentences, contextual de-jargoning and no filler or hedges. Includes an editing-pass guide, paper rules, and form notes for READMEs, reports, reviews, status messages and slides | Once on a finished piece a person will read, or when you ask |
| `deslop` | Removes AI tells and stiff jargon inflation from prose | When you ask, or `/deslop` |
| `visual-deslop` | Removes visual and UI AI slop from web UIs, dashboards, HTML pages, slide decks, diagrams and non-data graphics, with Bad/Better/Best craft anchors | When building, reviewing or cleaning up a UI, page, deck or graphic, or `/visual-deslop` |
| `tufte-data-viz` | Analytical data visualization: clear, honest charts, plots, statistical figures and tables with low clutter, direct labels, small multiples and varied colorblind-safe color | When designing, scripting or reviewing charts, plots or tables, or `/tufte-data-viz` |

### Thinking and vetting (universal)

| Skill | What it does | Starts |
|---|---|---|
| `sit` | Systematic Inventive Thinking: change existing structure first, then check what the change enables | When you ask to brainstorm, invent or break a trade-off, or `/sit` |
| `idea-audit` | Finds the doubt that decides whether an idea or design is worth pursuing, and the cheapest check that settles it | When asked, `/idea-audit`, or before major commitments |

### Academic papers and peer review (optional)

| Skill | What it does | Starts |
|---|---|---|
| `academic-rebuttal` | Triages academic peer reviews, ranks rebuttal experiments, and drafts or checks author responses | When you share peer reviews |
| `skim-review` | Finds strong findings that fell out of your paper, or that a skimming reviewer would miss, and ends with a ready-or-not verdict | When asked, `/skim-review`, or Quick mode after major paper/report revisions |
| `paper-reality-check` | Reads a paper from above: the real claim, why it matters, obvious baselines, and the point that makes or breaks it | When asked, or during substantive paper reviews and pre-submission audits |
| `review-final-pass` | Final factual, editorial and format pass on an academic peer review written as reviewer or Area Chair (ICLR 2027 map included) | When asked to revise or finalize a peer review |
| `results-page` | One self-contained results page (HTML or Markdown) from finished analyses, with verified numbers and cold-reader check | Manual only: `/results-page` |

### Claude Code + Codex (Claude Code only)

| Skill | What it does | Starts |
|---|---|---|
| `codex-workers` | Claude plans and integrates; Codex workers handle long reading, debugging and bounded edits | When you ask for Codex to do the work, or `/codex-workers` |
| `council` | A Codex view next to Claude's: second opinion, focused adversarial review, independent attempts or judge | When asked, `/council`, or pre-authorized review steps (offered on high-stakes calls) |

An experimental Claude Code Workflow skill mixing Claude and Codex stages lives in [`experimental/hybrid`](experimental/hybrid/SKILL.md) (requires Claude Code's native Workflow tool and its `workflow-authoring` skill; linked into `~/.claude/skills` by default with `./link.sh` and `--pack codex`).

`results-page` is manual-only (`/results-page`). Heavy skills are calibrated, not hard-blocked:

- `paper-reality-check` may run during substantive paper reviews, in a fresh subagent.
- `skim-review` in Quick mode may run at the close of major multi-round revisions. `--full` (3 subagents) runs only when asked.
- `idea-audit` may run before major commitments. Routine edits skip it.
- `council` runs only when asked or pre-authorized. Otherwise it is offered in one line on contested, high-stakes calls.

In Codex, type `$name`.

## Install

If you already have a clone (for example in shared storage), update and link from it. Skip the `curl` line below, which makes a second copy.

```bash
git pull --ff-only && ./link.sh
```

Otherwise, pick one:

- Install individual skills across any Agent Skills host:

  ```bash
  npx skills add ddofer/DSkills --skill writing-for-readers visual-deslop tufte-data-viz
  ```

- Clone to `~/DSkills` and link all skills into `~/.claude/skills` and `~/.agents/skills`:

  ```bash
  curl -fsSL https://raw.githubusercontent.com/ddofer/DSkills/main/install.sh | bash
  ```

Start a new agent session after installing or updating, so the agent reloads the skill list.

`link.sh` supports selective packs and cleanup (safe to rerun; skips any non-symlink folder and prunes stale symlinks pointing into this repo):

```bash
./link.sh --pack craft                 # writing-for-readers, deslop, visual-deslop, tufte-data-viz
./link.sh --pack craft thinking        # add sit, idea-audit
./link.sh --pack research              # academic paper and peer-review skills
./link.sh --pack codex                 # codex-workers, council, hybrid (Claude Code only)
./link.sh writing-for-readers deslop   # specific skills by name
./link.sh --uninstall                  # remove symlinks managed by this repo
```

To copy a single skill manually, copy `skills/<name>/` into your agent's skills directory. `council` needs `codex-workers`; `results-page` pairs well with `writing-for-readers`, `tufte-data-viz` and `visual-deslop`.

## Codex skills

`codex-workers`, `council` and `experimental/hybrid` run Codex from inside Claude Code, so `link.sh` links them only into `~/.claude/skills`. They need the official Codex plugin and a logged-in Codex CLI: in Claude Code, `/plugin marketplace add openai/codex-plugin-cc`, `/plugin install codex@openai-codex`, then `/codex:setup`.

- A Codex turn has ~30k tokens of startup context, so give each worker one substantive task.
- Parallel writers must touch disjoint files or use a worktree.

```text
/codex-workers find why tests/test_parser.py fails and fix it with the smallest patch
/council is the speedup claimed in the README supported by the benchmark script?
/council adversarial review of src/cache.py lines 40-120 and the plan in PLAN.md: can a crash lose data?
```

## Prose lint CLI and hook

`skills/writing-for-readers/scripts/prose_lint.py` flags AI slop (hedges, buzzwords, sales talk, trailing "-ing" comments, vague sources, chat leftovers) and sentences over 40 words in `.md`, `.tex`, `.rst` and `.txt` files.

Run it directly on files from any environment:

```bash
python3 skills/writing-for-readers/scripts/prose_lint.py draft.md [--em-dash]
```

Per project, custom rejected terms go in `.prose-lint-words.txt` (or `.claude/rejected-words.txt`), one per line (`phrase -> use instead`). An empty `.prose-lint-off` (or `.claude/prose-lint-off`) disables the hook for that project.

To also run it as a non-blocking Claude Code `PostToolUse` hook, merge into `~/.claude/settings.json`:

```json
"hooks": {"PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command",
  "command": "python3 -I \"$HOME/.claude/skills/writing-for-readers/scripts/prose_lint.py\" 2>/dev/null || true", "timeout": 10}]}]}
```

`skills/writing-for-readers/scripts/check_edit.py OLD NEW [--reject words.txt]` compares built plain text (`pdftotext main.pdf` or rendered output, not raw LaTeX/Markdown source) before and after an edit for lost/new numbers, long sentences, doubled words, and broken `??` or `[?]` references.
