"""Zero-dependency tests for DSkills frontmatter, links, and Python helper scripts."""
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(rel_path, mod_name):
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


prose_lint = load_module('skills/writing-for-readers/scripts/prose_lint.py', 'prose_lint')
skim_view = load_module('skills/skim-review/scripts/skim_view.py', 'skim_view')
check_edit = load_module('skills/writing-for-readers/scripts/check_edit.py', 'check_edit')


class TestSkillMetadata(unittest.TestCase):
    def test_frontmatter_and_relative_links(self):
        skill_files = sorted((ROOT / 'skills').glob('*/SKILL.md')) + sorted((ROOT / 'experimental').glob('*/SKILL.md'))
        self.assertGreaterEqual(len(skill_files), 13)
        for sf in skill_files:
            txt = sf.read_text(encoding='utf-8')
            m = re.match(r'^---\r?\n(.*?)\r?\n---', txt, re.S)
            self.assertIsNotNone(m, f'{sf}: missing YAML frontmatter')
            fm = m.group(1)
            nm = re.search(r'^name:\s*(.+)$', fm, re.M)
            dm = re.search(r'^description:\s*(.+)$', fm, re.M)
            self.assertIsNotNone(nm, f'{sf}: missing name')
            self.assertIsNotNone(dm, f'{sf}: missing description')
            self.assertEqual(nm.group(1).strip(), sf.parent.name, f'{sf}: name does not match directory')
            desc = dm.group(1).strip()
            self.assertNotIn(':', desc, f'{sf}: colon inside unquoted description: {desc}')
            self.assertNotIn('$ARGUMENTS', txt, f'{sf}: unexpanded Claude-only $ARGUMENTS left in body')
            for lm in re.finditer(r'\[[^\]]+\]\(([^)]+)\)', txt):
                target = lm.group(1)
                if not target.startswith(('http://', 'https://', '#')):
                    resolved = (sf.parent / target).resolve()
                    self.assertTrue(resolved.exists(), f'{sf}: broken link {target}')

    def test_heavy_skills_guard_implicit_invocation(self):
        for name in ('idea-audit', 'skim-review', 'paper-reality-check', 'council'):
            txt = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
            fm = re.match(r'^---\r?\n(.*?)\r?\n---', txt, re.S).group(1)
            self.assertIn('Not on your own initiative', fm, f'{name}: missing frontmatter guard')
        yaml_txt = (ROOT / 'skills/paper-reality-check/agents/openai.yaml').read_text(encoding='utf-8')
        self.assertIn('allow_implicit_invocation: false', yaml_txt)


class TestProseLint(unittest.TestCase):
    def test_preserves_math_comparisons_and_ampersands_in_markdown(self):
        raw = 'When p < 0.05 and n > 100, R & D teams leverage new methods.'
        hits = prose_lint.check_text(raw, Path('/tmp/report.md'))
        self.assertTrue(any('leverage' in h for h in hits), f'expected leverage hit, got {hits}')

    def test_ignores_code_em_dashes_and_skips_divisive_defaults(self):
        raw = 'To check that X holds, this is expected to work. To our knowledge, no content warning is needed.\n```py\n# foo — bar\n```\n'
        hits = prose_lint.check_text(raw, Path('/tmp/report.md'), check_em_dash=True)
        self.assertEqual(hits, [])

    def test_flags_prose_em_dash_only_when_enabled(self):
        raw = 'One clause — another clause.'
        self.assertEqual(prose_lint.check_text(raw, Path('/tmp/report.md'), check_em_dash=False), [])
        hits = prose_lint.check_text(raw, Path('/tmp/report.md'), check_em_dash=True)
        self.assertTrue(any('em dash' in h for h in hits))

    def test_does_not_skip_user_memory_or_skills_dirs(self):
        self.assertFalse(prose_lint.should_skip(Path('/home/u/research/memory/paper.tex')))
        self.assertFalse(prose_lint.should_skip(Path('/home/u/docs/skills/guide.md')))
        self.assertTrue(prose_lint.should_skip(Path('/home/u/.claude/memory/notes.md')))
        self.assertTrue(prose_lint.should_skip(Path('/home/u/.agents/skills/demo/notes.md')))

    def test_multiedit_chunks_do_not_merge_into_long_sentence(self):
        inp = {
            'tool_input': {
                'edits': [
                    {'new_string': ' '.join(['word'] * 25)},
                    {'new_string': ' '.join(['word'] * 25)},
                ]
            }
        }
        joined = prose_lint.new_text(inp)
        hits = prose_lint.check_text(joined, Path('/tmp/report.md'))
        self.assertEqual(hits, [])

    def test_cli_mode(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'draft.md'
            p.write_text('We delve into the results.\n', encoding='utf-8')
            rc = prose_lint.run_cli([str(p)])
            self.assertEqual(rc, 1)
            p.write_text('Accuracy rose from 71% to 74%.\n', encoding='utf-8')
            rc = prose_lint.run_cli([str(p)])
            self.assertEqual(rc, 0)


class TestSkimView(unittest.TestCase):
    def test_markdown_bold_captions_frontmatter_and_fences(self):
        md = (
            '---\ntitle: Demo\n---\n\n'
            '## Introduction\n\n'
            'Our method cuts error by 12%.\n\n'
            '```python\n# Not a heading\nx = 1\n```\n\n'
            '**Figure 1:** Accuracy across five datasets.\n\n'
            '## Conclusion\n\n'
            'The simpler design wins on every split.\n'
        )
        items = list(skim_view.skim_md(md))
        kinds = [k for k, _ in items]
        heads = [v for k, v in items if k == 'HEADING']
        caps = [v for k, v in items if k == 'CAPTION']
        self.assertNotIn('Not a heading', heads)
        self.assertEqual(heads, ['Introduction', 'Conclusion'])
        self.assertEqual(len(caps), 1)
        self.assertIn('Figure 1', caps[0])
        self.assertIn('FIRST', kinds)
        self.assertIn('PARA', kinds)

    def test_latex_nested_braces_optional_args_and_root_input(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'sub').mkdir()
            (root / 'sub' / 'sec.tex').write_text(
                r'\section[Short]{Results on $L_2$}' + '\n'
                + r'\label{sec:res}' + '\n'
                + r'\citet{smith2025} show accuracy improves from 70\% to 84\% on held-out folds.' + '\n\n'
                + r'\input{sub/end}' + '\n',
                encoding='utf-8',
            )
            (root / 'sub' / 'end.tex').write_text(
                r'\section{CONCLUSION}' + '\n\n'
                + 'Simple calibration beats larger ensembles on every metric.\n',
                encoding='utf-8',
            )
            main = root / 'main.tex'
            main.write_text(
                r'\title[Short]{Main \textsc{Title}}' + '\n'
                + r'\begin{abstract}We cut latency by 4x.\end{abstract}' + '\n'
                + r'\caption[Short]{Full caption with \textbf{nested} text.}' + '\n'
                + r'\input{sub/sec}' + '\n',
                encoding='utf-8',
            )
            items = list(skim_view.skim_tex(skim_view.tex_text(main)))
            by_kind = {}
            for k, v in items:
                by_kind.setdefault(k, []).append(v)
            self.assertEqual(by_kind['TITLE'], [r'Main \textsc{Title}'])
            self.assertEqual(by_kind['CAPTION'], [r'Full caption with \textbf{nested} text.'])
            self.assertEqual(by_kind['HEADING'], [r'Results on $L_2$', 'CONCLUSION'])
            self.assertEqual(len(by_kind['FIRST']), 1)
            self.assertIn(r'70\% to 84\%', by_kind['FIRST'][0])
            self.assertEqual(len(by_kind['PARA']), 1)

    def test_plain_pdf_text_headings_and_captions(self):
        plain = (
            'Abstract\n\nOur calibration method raises precision by 6.4 points on held-out tests.\n\n'
            '1 Introduction\n\nExisting models miscalibrate under domain shift across hospitals.\n\n'
            'Figure 1: Accuracy and latency across eight benchmark models.\n\n'
            'Conclusion\n\nSimple recalibration matches larger ensembles at one-fifth the latency.\n'
        )
        items = list(skim_view.skim_plain(plain))
        heads = [v for k, v in items if k == 'HEADING']
        caps = [v for k, v in items if k == 'CAPTION']
        self.assertEqual(heads, ['Abstract', '1 Introduction', 'Conclusion'])
        self.assertEqual(len(caps), 1)


class TestCheckEdit(unittest.TestCase):
    def test_nums_and_undefined_cites(self):
        c = check_edit.nums('Change was –3.5% vs +4.2% (n = 1,200).')
        self.assertEqual(c['-3.5%'], 1)
        self.assertEqual(c['4.2%'], 1)
        self.assertEqual(c['1200'], 1)


if __name__ == '__main__':
    unittest.main()
