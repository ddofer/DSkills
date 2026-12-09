"""Print the skim view of a paper: python3 skim_view.py main.tex|report.md|paper.pdf [more files]

What an experienced reader sees first: title, abstract, headings, figure and table captions, the
first and last paragraph of each section, and the whole conclusion. LaTeX \\input and \\include
files are followed from the root document directory. PDFs are extracted via pdftotext if installed.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_TEX_ENVS = (
    'figure', 'table', 'tabular', 'align', 'equation', 'algorithm',
    'subfigure', 'sidewaystable', 'longtable', 'lstlisting', 'minted',
    'gather', 'multline', 'wrapfigure',
)
MIN_PARA_WORDS = 6


def tex_text(path, root_dir=None, seen=None):
    seen = seen if seen is not None else set()
    root_dir = root_dir or path.parent
    resolved = path.resolve()
    if resolved in seen or not path.exists():
        return ''
    seen.add(resolved)
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        line = re.sub(r'(?<!\\)%.*', '', line)

        def repl(m):
            target = m.group(1).strip()
            sub = root_dir / target
            if not sub.suffix:
                sub = sub.with_suffix('.tex')
            if not sub.exists():
                alt = path.parent / target
                sub = alt if alt.suffix else alt.with_suffix('.tex')
            return tex_text(sub, root_dir, seen)

        line = re.sub(r'\\(?:input|include|subfile)\{([^}]+)\}', repl, line)
        out.append(line)
    return '\n'.join(out)


def read_balanced(text, idx, open_ch='{', close_ch='}'):
    if idx >= len(text) or text[idx] != open_ch:
        return None, idx
    depth = 0
    start = idx + 1
    i = idx
    while i < len(text):
        ch = text[i]
        if ch == '\\' and i + 1 < len(text):
            i += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None, idx


def find_tex_cmds(text, names):
    pat = re.compile(r'\\(?:' + '|'.join(names) + r')\*?')
    results = []
    pos = 0
    while True:
        m = pat.search(text, pos)
        if not m:
            break
        i = m.end()
        while i < len(text) and text[i].isspace():
            i += 1
        if i < len(text) and text[i] == '[':
            _, i = read_balanced(text, i, '[', ']')
            while i < len(text) and text[i].isspace():
                i += 1
        arg, end = read_balanced(text, i, '{', '}')
        if arg is not None:
            results.append((m.start(), end, arg))
            pos = end
        else:
            pos = m.end()
    return results


def paragraphs(block):
    return [' '.join(p.split()) for p in re.split(r'\n\s*\n', block) if p.strip()]


def skim_tex(text):
    titles = [arg for _, _, arg in find_tex_cmds(text, ['title'])]
    if titles:
        yield 'TITLE', ' '.join(' '.join(titles).split())
    m = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', text, re.S)
    if m:
        yield 'ABSTRACT', ' '.join(m.group(1).split())
    for _, _, cap in find_tex_cmds(text, ['caption']):
        yield 'CAPTION', ' '.join(cap.split())
    secs = find_tex_cmds(text, ['section', 'subsection', 'subsubsection'])
    env_pat = re.compile(r'\\begin\{(' + '|'.join(SKIP_TEX_ENVS) + r')\*?\}.*?\\end\{\1\*?\}', re.S)
    meta_pat = re.compile(r'\\(?:label|index|vspace\*?|hspace\*?)\{[^}]*\}|\\(?:noindent|centering|clearpage|newpage|bigskip|medskip|smallskip)\b')
    for idx, (start, end, head) in enumerate(secs):
        body_end = secs[idx + 1][0] if idx + 1 < len(secs) else len(text)
        body = env_pat.sub('', text[end:body_end])
        body = meta_pat.sub('', body)
        clean_head = ' '.join(head.split())
        yield 'HEADING', clean_head
        ps = []
        for p in paragraphs(body):
            plain_p = re.sub(r'\\[a-zA-Z]+\*?(?:\[[^]]*\])?', ' ', p)
            plain_p = re.sub(r'[{}]', ' ', plain_p)
            if len(plain_p.split()) >= MIN_PARA_WORDS:
                ps.append(p)
        if re.search(r'\b(?:conclusions?|concluding remarks)\b|^(?:\d+(?:\.\d+)*\.?\s+)?(?:abstract|summary)\s*$', clean_head, re.I):
            for p in ps:
                yield 'PARA', p
        elif ps:
            yield 'FIRST', ps[0]
            if len(ps) > 1:
                yield 'LAST', ps[-1]


def skim_md(text):
    text = re.sub(r'^---\s*\n.*?\n---\s*\n', '', text, count=1, flags=re.S)
    fences = []

    def hide_fence(m):
        fences.append(m.group(0))
        return f'\n__FENCE_{len(fences) - 1}__\n'

    masked = re.sub(r'^```.*?^```[ \t]*$', hide_fence, text, flags=re.M | re.S)
    parts = re.split(r'^(#{1,4} .+)$', masked, flags=re.M)
    lead = [p for p in paragraphs(parts[0]) if not p.startswith(('__FENCE_', '|', '!')) and len(p.split()) >= MIN_PARA_WORDS]
    if lead:
        yield 'FIRST', lead[0]
    for i in range(1, len(parts), 2):
        head, body = parts[i], parts[i + 1]
        clean_head = head.lstrip('# ').strip()
        yield 'HEADING', clean_head
        ps = paragraphs(body)
        caps = [p for p in ps if re.match(r'^(\*\*|\*|__|_)?(Figure|Table|Fig\.|Tab\.)\s*\d', p)]
        for c in caps:
            yield 'CAPTION', c
        ps = [
            p for p in ps
            if p not in caps
            and not p.startswith(('|', '!', '__FENCE_', '---', '***'))
            and len(p.split()) >= MIN_PARA_WORDS
        ]
        if re.search(r'\b(?:conclusions?|concluding remarks|tl;dr)\b|^(?:\d+(?:\.\d+)*\.?\s+)?(?:abstract|executive summary|summary)\s*$', clean_head, re.I):
            for p in ps:
                yield 'PARA', p
        elif ps:
            yield 'FIRST', ps[0]
            if len(ps) > 1:
                yield 'LAST', ps[-1]


def skim_plain(text):
    """Promote standalone plain-text paper headings (from pdftotext) to Markdown before skimming."""
    out = []
    known_re = re.compile(
        r'^(?:Abstract|Introduction|Background|Related Work|Methods?|Methodology|Experiments?|'
        r'Results?|Evaluation|Discussion|Limitations?|Conclusions?|Concluding Remarks|Summary|'
        r'References|Bibliography|Acknowledgements?|Appendix(?:\s+[A-Z0-9][^\n]{0,60})?)$',
        re.I,
    )
    numbered_re = re.compile(r'^\d+(?:\.\d+)*\.?\s+[A-Z][^\n]{2,80}$')
    allcaps_re = re.compile(r'^(?:\d+(?:\.\d+)*\.?\s+)?[A-Z][A-Z0-9 /,&:-]{3,60}$')
    for ln in text.replace('\f', '\n\n').splitlines():
        s = ln.strip()
        is_known = bool(known_re.match(s)) and (s[0].isupper() or s[0].isdigit())
        is_numbered = bool(numbered_re.match(s))
        is_allcaps = (
            bool(allcaps_re.match(s))
            and any(c.isalpha() for c in s)
            and len(s.split()) <= 8
            and not re.match(r'^(?:TABLE|FIGURE|FIG\.|TAB\.)\b', s)
        )
        if (is_known or is_numbered or is_allcaps) and not s.endswith('.'):
            out.append(f'\n## {s}\n')
        else:
            out.append(ln)
    return skim_md('\n'.join(out))


def extract_pdf(path):
    exe = shutil.which('pdftotext')
    if not exe:
        print(f'{path}: PDF input requires pdftotext (install poppler) or pass .tex/.md source', file=sys.stderr)
        sys.exit(1)
    res = subprocess.run([exe, str(path), '-'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if res.returncode != 0:
        print(f'{path}: pdftotext failed: {res.stderr.strip()}', file=sys.stderr)
        sys.exit(1)
    return res.stdout


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Extract the skim view (title, abstract, headings, captions, first/last paragraphs, conclusion) from .tex, .md or .pdf files.'
    )
    ap.add_argument('files', nargs='+', help='paper or report files (.tex, .md, .pdf)')
    a = ap.parse_args(argv)
    for arg in a.files:
        path = Path(arg)
        if not path.is_file():
            msg = 'not a regular file' if path.exists() else 'file not found'
            print(f'{arg}: {msg}', file=sys.stderr)
            sys.exit(2)
        if len(a.files) > 1:
            print(f'=== {arg} ===\n')
        suf = path.suffix.lower()
        if suf == '.tex':
            items = skim_tex(tex_text(path))
        elif suf == '.pdf':
            items = skim_plain(extract_pdf(path))
        else:
            items = skim_md(path.read_text(encoding='utf-8', errors='replace'))
        for kind, s in items:
            if s:
                print(f'[{kind}] {s}\n')


if __name__ == '__main__':
    main()
