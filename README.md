# DSkills

Skills for Claude Code, Codex and other agents that read the [Agent Skills](https://agentskills.io) format: plain writing, paper checks, inventive thinking, and running Codex from Claude Code. By Dan Ofer.

| Skill | What it does | Starts |
|---|---|---|
| `writing-for-readers` | Clear writing for a reader who wasn't there: one message, the finding first, words before numbers, plain sentences with no filler, hedges or invented labels. Includes an editing-pass guide, paper rules, and short rules for READMEs, reports, reviews and status messages | On a final report or artifact a person will read, or when you ask |
| `deslop` | Removes AI tells and jargon inflation from prose that is already clear | When you ask for it, or `/deslop <file or text>` |
| `visual-deslop` | Removes visual and UI AI slop from web UIs, dashboards, HTML pages, slide decks, diagrams and non-data graphics, with Bad/Good/Best craft calibration | When building, reviewing or cleaning up a UI, page, deck or graphic, or `/visual-deslop <target>` |
| `tufte-data-viz` | Clear, honest quantitative charts, plots, statistical figures and report tables: low clutter, direct labels, small multiples and colorblind-safe color | When designing, scripting or reviewing charts, plots or data tables, or `/tufte-data-viz <target>` |
| `academic-rebuttal` | Triages peer reviews, says whether to rebut or resubmit, ranks the experiments, then drafts or checks the rebuttal | When you share reviews |
| `sit` | Systematic Inventive Thinking: change the structure of what you have first, then ask what the change is good for | When you ask to brainstorm or invent, or `/sit <goal or trade-off>` |
| `idea-audit` | The doubt that decides whether an idea is worth pursuing, and the cheapest check that settles it | When you ask to vet an idea, or `/idea-audit <idea>` |
| `skim-review` | Finds strong findings that fell out of your paper, or that a skimming reviewer would miss. Ends with a ready-or-not verdict | When you ask for it, or `/skim-review <paper> [--full]` |
| `paper-reality-check` | Reads a paper from above: the real claim, why it matters, what someone would already try, and the one point that makes or breaks it | When you ask for a reality check of a paper |
| `review-final-pass` | Final pass on a peer review you write as reviewer or AC: rechecks the claims, cuts waffle and nitpicks, fits the form (ICLR 2027 map included) | When you ask to draft or finalize a review |
| `results-page` | One self-contained results page from finished analyses | `/results-page` |
| `codex-workers` | Claude plans and integrates; Codex reads, debugs and edits | When you ask for Codex to do the work, or `/codex-workers [--write] <task>` |
| `council` | A Codex view next to Claude's: a second opinion, a focused adversarial review, two independent attempts, or a judge | When you ask for Codex, a second model or an adversarial review, or `/council <question>` |
| `hybrid` | A run of Claude Code's Workflow tool in which some stages are Codex agents | When you name it: `/hybrid <task>` |

`results-page` runs only when you type it. The others also start when asked in words, by you or by an agent working for you, such as an advisor. The heavy ones (`skim-review`, `idea-audit`, `paper-reality-check`, `council`) never start on the agent's own initiative. Ask for one as a check at the end of a task ("when done, run skim-review and a Codex adversarial review"), and the agent runs it in a fresh subagent. In Codex, type `$name`.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/ddofer/DSkills/main/install.sh | bash
```

This clones the repo to `~/DSkills` (or pulls it) and links each skill into `~/.claude/skills` and `~/.agents/skills`. Run it again to update. Start a new agent session afterwards.

The link step is `link.sh`. It skips a real folder with a skill's name and replaces a symlink with that name. To install one skill, copy its folder instead; `results-page` pairs with `writing-for-readers`, `tufte-data-viz` and `visual-deslop`, and `council` or `hybrid` need `codex-workers`.

## Codex skills

`codex-workers`, `council` and `hybrid` run Codex from inside Claude Code, so they are linked only for Claude Code. They need the Codex plugin and a logged-in Codex CLI: in Claude Code, `/plugin marketplace add openai/codex-plugin-cc`, `/plugin install codex@openai-codex`, then `/codex:setup`.

- `hybrid` needs Claude Code's Workflow tool. Without it, use `/codex-workers`.
- A Codex turn costs about 30k Codex tokens before the task starts, so give each worker one real task.
- Codex agents in a workflow can edit files by default. Say "read-only" in the prompt unless the stage should edit.

```
/codex-workers find why tests/test_parser.py fails and fix it with the smallest patch
/council is the speedup claimed in the README supported by the benchmark script?
/council adversarial review of src/cache.py lines 40-120 and the plan in PLAN.md: can a crash lose data?
/hybrid audit src/ for unchecked file reads and propose a fix for each
```

## Prose lint hook (Claude Code)

`writing-for-readers/scripts/prose_lint.py` reads the text an agent just wrote to a `.md`, `.tex`, `.rst` or `.txt` file and tells the agent about em dashes, hedges, buzzwords, verdicts and sales talk, trailing "-ing" comments, vague sources and sentences over 40 words. It never blocks. It skips agent instruction files (`CLAUDE.md`, `AGENTS.md`, `SKILL.md`, `MEMORY.md`) and folders named `.claude`, `memory`, `skills`, `.git`, `.venv` or `node_modules`.

Per project: banned words go in `.claude/rejected-words.txt`, one per line, optionally `phrase -> use instead`; an empty `.claude/prose-lint-off` turns the hook off.

To turn it on, merge this into the `hooks` key of `~/.claude/settings.json`:

```json
"hooks": {"PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command",
  "command": "python3 -I \"$HOME/.claude/skills/writing-for-readers/scripts/prose_lint.py\" 2>/dev/null || true", "timeout": 10}]}]}
```

`writing-for-readers/scripts/check_edit.py OLD NEW [--reject words.txt]` compares a document before and after an edit: lost and new numbers, long sentences, doubled words, broken `??` references.
