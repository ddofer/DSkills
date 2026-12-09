# Calling Codex from Claude Code

Shared by `codex-workers`, `council` and `experimental/hybrid`. Checked against Codex plugin 1.0.6 and Codex CLI 0.165 (2026-10-28); `task`, `--resume-last` and follow-ups rechecked on CLI 0.172.0 (2026-12-01). If a flag below is rejected, run `node "$CODEX" --help` and `codex exec --help` once to check current flags (do not edit the installed skill in place, which dirties the repo).

## The runtime

The official plugin ships a job runner, `codex-companion.mjs`. It starts Codex through the shared app-server, records the job so `/codex:status`, `/codex:result` and `/codex:cancel` see it, and cleans up at session end. Prefer it over bare `codex exec` except for the one case noted under Follow-ups.

Resolve its path once per session (`${CLAUDE_PLUGIN_ROOT}` is only set inside the plugin's own commands):

```bash
CODEX=$(node -e '
const fs = require("fs"), path = require("path"), os = require("os");
const base = path.join(os.homedir(), ".claude/plugins/cache/openai-codex/codex");
if (!fs.existsSync(base)) process.exit(0);
const versions = fs.readdirSync(base).filter(v => fs.existsSync(path.join(base, v, "scripts/codex-companion.mjs")))
  .sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
if (versions.length) console.log(path.join(base, versions.at(-1), "scripts/codex-companion.mjs"));
')
```

If `CODEX` is empty, Codex is not installed as a plugin: tell the user to run `/codex:setup` (in `council`, stop or offer a clearly labeled same-family Claude pass; in `codex-workers`, fall back to Claude and say so).

## One task

```bash
PROMPT=$(mktemp "${TMPDIR:-/tmp}/codex-prompt.XXXXXX")
trap 'rm -f "$PROMPT"' EXIT
# write prompt to "$PROMPT", then:
cd <repo root> && node "$CODEX" task --json --prompt-file "$PROMPT"
```

- **Run from the repo root.** Jobs are keyed on the git root of the current directory.
- **Prompt in a temp file** (`mktemp` in `$TMPDIR`, never inside the user's git repo); delete it when the worker is done. Never pass the prompt as one quoted argument: the runner re-splits a single argument into flags, so any `--word` inside the prompt becomes an option.
- **`--json`** returns `{status, threadId, rawOutput, touchedFiles}`; `rawOutput` is Codex's final message. Without it you get the rendered message only.
- **`--write`** gives Codex a workspace-write sandbox. Leave it off for reading, diagnosis, research and review.
- **`--model` / `--effort`**: leave unset. The user's Codex config is the default and is the stronger choice.
- Run the call **foreground inside a Claude Bash with `run_in_background: true`**. Claude is then notified when it ends. Do not use the runner's own `--background`: it detaches and nothing tells Claude when it finishes.
- A Codex turn costs about 30k Codex tokens before the task starts, so give each worker one substantive task, not a series of trivial ones.

## Parallel workers

Launch each task as its own background Bash in the same message. They run concurrently; each completion arrives as a notification. Rules:

- Parallel workers are read-only, or edit disjoint files. Two writers on one tree conflict.
- For parallel edits of overlapping files use `codex exec --worktree` (raw CLI) or, inside a Workflow, `isolation: 'worktree'`, and let one owner merge.
- Three or four at once is plenty: each result still has to be read and integrated.

## Follow-ups

`node "$CODEX" task --resume-last` continues the newest task thread of this repo, so it cannot target one of several workers. `codex exec resume` does not work on a thread the runner started: it fails with `already has an active writer`. If a worker may need its own follow-up, start it without the runner and take `thread_id` from the `thread.started` line of its output (`/codex:status` does not list such a worker):

```bash
# run from repo root in a background Bash
PROMPT=$(mktemp "${TMPDIR:-/tmp}/codex-prompt.XXXXXX")
DELTA=$(mktemp "${TMPDIR:-/tmp}/codex-delta.XXXXXX")
OUT=$(mktemp "${TMPDIR:-/tmp}/codex-out.XXXXXX")
trap 'rm -f "$PROMPT" "$DELTA" "$OUT"' EXIT
cd <repo root> && codex exec --json -s read-only - < "$PROMPT"
cd <repo root> && codex exec resume <thread_id> -c 'sandbox_mode="read-only"' -o "$OUT" - < "$DELTA"
```

Send only what changed; the thread already holds the context. Keep `$OUT` separate from `$PROMPT` / `$DELTA` so `-o` never overwrites the prompt file, and pipe the delta on stdin (`-`) to avoid shell quoting issues. Outside a git repo add `--skip-git-repo-check`, or `resume` exits with "Not inside a trusted directory". `resume` has no `-s` flag and defaults to workspace-write, so the `-c` override is what keeps a read-only worker read-only; drop it only for a worker that is meant to edit. `-o` writes the final message to a file; `resume` does not accept `--color`.

## Prompt contract

Codex works best as an operator: a compact, block-structured prompt that states the job, what done looks like, and how to answer. Template (drop blocks you do not need):

```
<task>What to do, where, and the relevant failure or context. One task per run.</task>
<done>What must be true at the end (tests named, files touched, question answered).</done>
<output_contract>At most N lines. Facts first, then inferences marked as such. Cite file:line. No restating of the task.</output_contract>
<follow_through>Proceed without asking unless a step is destructive or needs a secret.</follow_through>
<scope>Only edit <files>. No unrelated refactors. Do not commit.</scope>
<verify>Run <targeted test>; report the exact command and result.</verify>
```

Codex reads `AGENTS.md`, not `CLAUDE.md`. In a repo with only `CLAUDE.md`, say in `<task>` to read it first.

## Reviews

Review exactly what was asked: named files or line ranges, the diff of some paths or one commit, a plan, a draft or numbers. All reviews are read-only.

**When no target is named,** take the first that is not empty and say it in one line:
1. The files this task changed.
2. Tracked changes: `git diff --stat HEAD`, plus files with merge conflicts (`git diff --name-only --diff-filter=U`).
3. Unpushed commits: `git diff --stat @{upstream}...HEAD`.
4. The latest batch of related commits (`git log --oneline -10`; stop at a change of topic or day).

Untracked files join only when named or created by this task. In a research repo most of them are logs, results and downloads. If the target is still over about 15 files or 1,500 changed lines, drop logs, data, generated files and results, then split the rest by area into at most three workers, and list what was left out. Do not ask whether to wait: run the worker in a background Bash and keep working.

**Claude's own pass.** While Codex runs, review the same target yourself with the same stance, or in a fresh subagent if your context is anchored on the change. Then merge: findings both found, then findings only one found, each checked against the source.

- **Targeted adversarial review (the default):** a read-only `task`. Text that is not in a file (a plan, a claim, a paragraph) goes into the prompt file itself.
  ```
  <task>Adversarial review: find the strongest reasons <target> is wrong or should not ship. Target: <files and line ranges | `git diff <ref> -- <paths>` | the plan below>. Focus: <concern, or "any material problem">. Read surrounding code only to judge the target; review nothing else.</task>
  <stance>Skeptical: no credit for intent or likely follow-ups; working only on the happy path is a weakness. One strong finding beats several weak ones. No style or naming comments.</stance>
  <output_contract>Each finding: location, what goes wrong, evidence, impact, fix, confidence 0-1. Mark inference as inference. "No finding" is a valid answer.</output_contract>
  ```
  Several separate concerns: one worker per concern, in parallel.
- **The whole diff, only when asked in those words:** `node "$CODEX" adversarial-review --scope working-tree <focus>` (or `--scope branch`, `--base <ref>`). It has no path filter: it takes every uncommitted change, or the whole branch, and pastes every untracked text file under 24 KB into the prompt (in one research repo, 94 log files and a 380 KB prompt). Keep a flag before the focus: a lone argument is re-split into flags. `review --scope ...` is the plain review, with no focus. The plugin's `/codex:review` and `/codex:adversarial-review` commands may be user-only, depending on the plugin version; the runner works from Claude, subagents and workflow stages alike.

Check each finding against the source before passing it on: a reviewer told to find problems reports some.

## Failures

- Runner missing or Codex unauthenticated: send the user to `/codex:setup`; do not improvise another auth path (in `codex-workers`, fall back to Claude and say so; in `council`, stop unless the user wants a same-family fallback).
- A task that returns nothing or fails: read its log under `/codex:status <job-id>`, retry once with a tighter prompt, then do the work in Claude and say that Codex did not deliver it.
