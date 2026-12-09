"""Dual-mode prose linter: Claude Code PostToolUse hook OR standalone CLI.

CLI:  python3 prose_lint.py file1.md [file2.tex ...] [--em-dash] [--max-words 40]
Hook: reads Claude Code PostToolUse JSON on stdin and checks new text on Edit/Write/MultiEdit.

Checks .md .tex .rst .txt, skipping agent instruction files (CLAUDE.md, AGENTS.md, SKILL.md,
MEMORY.md) and agent/build folders (.claude/, .agents/skills/, .gemini/config/skills/, .git/,
.venv/, node_modules/). Project word list: nearest .prose-lint-words.txt or
.claude/rejected-words.txt above the file, one phrase per line, optionally "phrase -> use instead".
A .prose-lint-off or .claude/prose-lint-off file disables the hook for that project.
"""
import argparse
import json
import re
import sys
from pathlib import Path

EXTS = {'.md', '.tex', '.rst', '.txt'}
SKIP_NAMES = {'CLAUDE.md', 'AGENTS.md', 'SKILL.md', 'MEMORY.md'}
SKIP_PARTS = {'.claude', 'node_modules', '.venv', '.git'}
SKIP_SUBPATHS = (('.agents', 'skills'), ('.gemini', 'config', 'skills'))
SLOP = [
    (r'\b(?:it seems(?: possible)?|arguably|it is worth noting|interestingly|notably|importantly|crucially)\b', 'hedge or filler'),
    (r'\b(?:slightly|somewhat)\b', 'hedge: give the number instead'),
    (r'\b(?:delv\w*|leverag\w*|showcas\w*|nuanced)\b', 'buzzword: use the ordinary word or measured quantity'),
    (r'(?:\A\s*|\n[ \t]*\n[ \t]*)(?:Moreover|Furthermore|Additionally|Overall|In conclusion),', 'transition standing in for content: drop it'),
    (r',\s+(?:highlighting|underscoring|emphasi[sz]ing|showcasing|reinforcing|cementing|solidifying|paving the way)\b', 'trailing -ing comment: cut wrapper or give real consequence its own sentence'),
    (r'\b(?:testament to|turning point|setting the stage|pav(?:e|es|ed) the way|(?:ever-)?evolving landscape|plays? an? (?:crucial|key|vital|pivotal) role)\b', 'verdict without content: say what changed and by how much'),
    (r'\b(?:groundbreaking|cutting-edge|game-chang\w+|revolutioni[sz]\w+|seamless(?:ly)?|unparalleled|transformative|world-class|unlock\w* the (?:full )?potential|harness\w* the power)\b', 'sales talk: say what it does'),
    (r'\b(?:experts|observers|critics|analysts) (?:say|argue|believe|suggest|note|agree)\b|\bit is (?:widely|generally|commonly) (?:known|accepted|believed|recognized)\b', 'vague source: name it or cut the claim'),
    (r"\blet(?:'s| us) (?:dive|break (?:this|it) down|explore|unpack)\b|\bhere(?:'s| is) the (?:thing|kicker)\b|\bthis (?:section|document|report) will (?:explore|discuss|cover|outline)\b", 'signpost: say the point'),
    (r"\b(?:I hope this helps|let me know if you(?:'d| would)? (?:like|want|need)|would you like me to)\b", 'chat leftover: delete'),
]
MAX_WORDS = 40
ABBREV = re.compile(r'\b(e\.g|i\.e|cf|vs|Fig|Eq|Tab|al|Dr|Mr|Ms|Prof)\.\s')


def new_text(inp):
    ti = inp.get('tool_input') or {}
    if 'edits' in ti:
        return '\n\n'.join(e.get('new_string', '') for e in ti['edits'] if e.get('new_string'))
    return ti.get('new_string') or ti.get('content') or ''


def should_skip(path):
    if path.suffix.lower() not in EXTS or path.name in SKIP_NAMES:
        return True
    parts = path.parts
    if SKIP_PARTS & set(parts):
        return True
    for seq in SKIP_SUBPATHS:
        n = len(seq)
        if any(parts[i:i + n] == seq for i in range(len(parts) - n + 1)):
            return True
    return False


def project_file(path, names):
    for d in path.parents:
        for rel in names:
            f = d / rel
            if f.exists():
                return f
    return None


def strip_tex_noise(text):
    text = re.sub(r'\\begin\{(verbatim\*?|lstlisting|minted)\}.*?\\end\{\1\}', ' ', text, flags=re.S)
    text = re.sub(r'\\verb(.)(.*?)\1', ' ', text)
    text = re.sub(r'(?<!\\)%.*', '', text)
    return text


def plain(text, tex):
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`\n]+`', ' ', text)
    if tex:
        text = re.sub(
            r'\\begin\{(tabular\w*|align\*?|equation\*?|verbatim\*?|lstlisting|minted)\}.*?\\end\{\1\}',
            ' ', text, flags=re.S,
        )
        text = re.sub(r'\\verb(.)(.*?)\1', ' ', text)
        text = re.sub(r'(?<!\\)%.*', '', text)
        text = re.sub(r'\\(?:texttt|url|path|href|begin|end|label|ref|cite\w*|input|includegraphics|usepackage)\*?(?:\[[^]]*\])?\{[^}]*\}', ' ', text)
        text = '\n'.join(
            ln for ln in text.splitlines()
            if not (' & ' in ln or ln.rstrip().endswith('\\\\'))
        )
        text = re.sub(r'\\[a-zA-Z]+\*?', ' ', text)
        text = re.sub(r'[{}$]', ' ', text)
    else:
        text = re.sub(r'^---\s*\n.*?\n---\s*\n', ' ', text, count=1, flags=re.S)
        text = re.sub(r'^[ \t]*#{1,6}[ \t]+(.+)$', r'\n\n\1\n\n', text, flags=re.M)
        text = '\n'.join(
            ln for ln in text.splitlines()
            if not ln.lstrip().startswith('|')
        )
    text = re.sub(r'</?[a-zA-Z][^>]*>', ' ', text)
    return text


def check_text(raw, path, max_words=MAX_WORDS, check_em_dash=False):
    tex = path.suffix.lower() == '.tex'
    text = plain(raw, tex)
    hits = []
    if tex and re.search(r'\\paragraph\{|^\s*(?:\\item\s*)?\\textbf\{[^}]*\.\}', strip_tex_noise(raw), re.M):
        hits.append('run-in bold head in a paper: use a heading or a topic sentence')
    if len(re.findall(r'\bnot only\b', text, re.I)) > 1:
        hits.append('repeated "not only": state the contrast once')
    if check_em_dash and ('\u2014' in text or (tex and re.search(r'(?<!-)---(?!-)', text))):
        hits.append('em dash in prose: use a comma or a new sentence')
    for pat, why in SLOP:
        for m in re.finditer(pat, text, re.I | re.M):
            hits.append(f'"{m.group().strip()}": {why}')
    words = project_file(path, ('.prose-lint-words.txt', Path('.claude') / 'rejected-words.txt'))
    if words:
        for line in words.read_text(encoding='utf-8', errors='replace').splitlines():
            phrase, _, instead = (s.strip() for s in line.partition('->'))
            if phrase and not phrase.startswith('#'):
                pat = r'(?<!\w)' + r'\s+'.join(map(re.escape, phrase.split())) + r'(?!\w)'
                for m in re.finditer(pat, text, re.I):
                    hits.append(f'"{m.group()}": rejected in this project' + (f'; use {instead}' if instead else ''))
    norm = ABBREV.sub(r'\1 ', text)
    for s in re.split(r'(?<=[.!?])\s+|\n\s*\n|\n\s*(?:[-*]|\d+\.)\s+', norm):
        n = len(s.split())
        if n > max_words:
            hits.append(f'{n}-word sentence: "{" ".join(s.split()[:8])} ..."')
    return list(dict.fromkeys(hits))


def run_hook():
    try:
        inp = json.load(sys.stdin)
    except ValueError:
        return
    fp = (inp.get('tool_input') or {}).get('file_path', '')
    if not fp:
        return
    path = Path(fp).resolve()
    if should_skip(path):
        return
    if project_file(path, ('.prose-lint-off', Path('.claude') / 'prose-lint-off')):
        return
    raw = new_text(inp)
    if not raw.strip():
        return
    hits = check_text(raw, path)
    if hits:
        msg = (
            f'prose-lint on {path.name} (writing-for-readers): ' + '; '.join(hits[:10])
            + (f'; and {len(hits) - 10} more' if len(hits) > 10 else '')
            + '. Fix the ones that are real; quoted text and defined terms may stand.'
        )
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': msg}}))


def run_cli(argv):
    ap = argparse.ArgumentParser(description='Lint prose files for AI slop and long sentences.')
    ap.add_argument('files', nargs='+', help='files to lint (.md, .tex, .rst, .txt)')
    ap.add_argument('--em-dash', action='store_true', help='also flag em dashes in prose')
    ap.add_argument('--max-words', type=int, default=MAX_WORDS)
    a = ap.parse_args(argv)
    found = 0
    errors = 0
    for f in a.files:
        path = Path(f).resolve()
        if not path.is_file():
            msg = 'not a regular file' if path.exists() else 'file not found'
            print(f'{f}: {msg}', file=sys.stderr)
            errors += 1
            continue
        raw = path.read_text(encoding='utf-8', errors='replace')
        hits = check_text(raw, path, max_words=a.max_words, check_em_dash=a.em_dash)
        for h in hits:
            print(f'{path.name}: {h}')
        found += len(hits)
    if errors:
        return 2
    return 1 if found else 0


def main():
    if len(sys.argv) > 1:
        sys.exit(run_cli(sys.argv[1:]))
    run_hook()


if __name__ == '__main__':
    main()
