"""Mechanical checks for an editing pass: python3 check_edit.py OLD NEW [--reject WORDS.txt]

Run on built plain text (pdftotext main.pdf, or the rendered page), not on LaTeX or Markdown source:
undefined references show as ?? or [?] only after a build. Every line it prints is a candidate to
review, not an automatic error: a lost number may be a deliberate cut or renamed label, a doubled
word may be right ("had had"). It checks tokens, not meaning: a swapped or misattributed number
still needs a source check.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

NUM = re.compile(r'(?<![\w.])[-+−–]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?%?')
RANGE_DASH = re.compile(r'(\d%?)[ \t]*[–-][ \t]*(?=\d|\.\d)')


def nums(text):
    normalized = RANGE_DASH.sub(r'\1 to ', text)
    return Counter(
        re.sub(r'^(-?)\.', r'\g<1>0.', n.replace('−', '-').replace('–', '-').replace(',', '').lstrip('+'))
        for n in NUM.findall(normalized)
    )


def sentences(text):
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'\b(e\.g|i\.e|cf|vs|Fig|Eq|Tab|al|Dr|Mr|Ms|Prof)\.\s', r'\1 ', text)  # abbreviations do not end a sentence
    text = re.sub(r'^[ \t]*#{1,6}[ \t]+(.+?)[.!?]?$', r'\1.', text, flags=re.M)  # headings end a sentence
    text = re.sub(r'(?<![.!?])\n[ \t]*(?:[-*•]|\d+\.)[ \t]+', '. ', text)  # list items end a sentence
    text = re.sub(r'(?<=[.!?])\n[ \t]*(?:[-*•]|\d+\.)[ \t]+', ' ', text)
    text = re.sub(r'\n{2,}', '. ', text)
    return [s for s in re.split(r'(?<=[.!?])\s+', ' '.join(text.split())) if s]


def read_regular_file(path_str):
    p = Path(path_str)
    if not p.is_file():
        msg = 'not a regular file' if p.exists() else 'file not found'
        print(f'{path_str}: {msg}', file=sys.stderr)
        sys.exit(2)
    return p.read_text(encoding='utf-8', errors='replace')


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=(
            'Compare built plain text (e.g. pdftotext main.pdf) before and after an edit for '
            'lost/new numbers, long sentences, doubled words, undefined refs (??, [?]) and rejected terms.'
        )
    )
    ap.add_argument('old', help='plain-text snapshot before the edit')
    ap.add_argument('new', help='plain-text snapshot after the edit')
    ap.add_argument('--reject', help='rejected-words file (one per line, optionally "phrase -> replacement")')
    ap.add_argument('--max-words', type=int, default=40, help='sentence length threshold (default: 40)')
    a = ap.parse_args(argv)
    old = read_regular_file(a.old)
    new = read_regular_file(a.new)
    print('lost numbers:', sorted((nums(old) - nums(new)).elements()))
    print('new numbers:', sorted((nums(new) - nums(old)).elements()))
    for s in sentences(new):
        if len(s.split()) > a.max_words:
            print(f'long sentence ({len(s.split())} words):', s[:100], '...')
    for m in re.finditer(r'\b([A-Za-z]+)\s+\1\b', new, re.I):
        print('doubled word:', m.group())
    print('undefined refs (??):', new.count('??'))
    print('undefined cites ([?]):', new.count('[?]'))
    if a.reject:
        joined = re.sub(r'(\w)-\n(\w)', r'\1\2', new)  # undo line-end hyphenation
        for line in read_regular_file(a.reject).splitlines():
            w = line.partition('->')[0].strip()
            if not w or w.startswith('#'):
                continue
            for m in re.finditer(r'(?<!\w)' + r'\s+'.join(map(re.escape, w.split())) + r'(?!\w)', joined, re.I):
                print(f'rejected word "{w}":', joined[max(0, m.start() - 40):m.end() + 40].replace('\n', ' '))


if __name__ == '__main__':
    main()
