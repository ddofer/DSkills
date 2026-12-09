"""Zero-dependency tests for DSkills frontmatter, links, and Python helper scripts."""
import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for sf in skill_files:
            txt = sf.read_text(encoding='utf-8')
            m = re.match(r'^---\r?\n(.*?)\r?\n---', txt, re.S)
            self.assertIsNotNone(m, f'{sf}: missing YAML frontmatter')
            fm = m.group(1)
            nm = re.search(r'^name:\s*(.+)$', fm, re.M)
            dm = re.search(r'^description:\s*(.+)$', fm, re.M)
            self.assertIsNotNone(nm, f'{sf}: missing name')
            self.assertIsNotNone(dm, f'{sf}: missing description')
            name = nm.group(1).strip()
            self.assertEqual(name, sf.parent.name, f'{sf}: name does not match directory')
            self.assertRegex(name, r'^[a-z0-9]+(?:-[a-z0-9]+)*$', f'{sf}: invalid skill name')
            self.assertLessEqual(len(name), 64, f'{sf}: name exceeds 64 chars')
            desc = dm.group(1).strip()
            self.assertGreater(len(desc), 0, f'{sf}: empty description')
            self.assertLessEqual(len(desc), 1024, f'{sf}: description exceeds 1024 chars')
            self.assertNotIn(':', desc, f'{sf}: colon inside unquoted description: {desc}')
            self.assertNotIn('$ARGUMENTS', txt, f'{sf}: unexpanded Claude-only $ARGUMENTS left in body')
            self.assertNotIn('\u2014', txt, f'{sf}: em dash left in SKILL.md')
            if sf.parent.parent.name == 'skills':
                self.assertIn(f'`{name}`', readme, f'{name}: missing from README.md')
            md_files = [sf] + sorted((sf.parent / 'references').glob('*.md'))
            for mf in md_files:
                mtxt = mf.read_text(encoding='utf-8')
                for lm in re.finditer(r'\[[^\]]+\]\(([^)]+)\)', mtxt):
                    target = lm.group(1)
                    if not target.startswith(('http://', 'https://', '#')):
                        resolved = (mf.parent / target).resolve()
                        self.assertTrue(resolved.exists(), f'{mf}: broken link {target}')

    def test_invocation_tiers_and_openai_yaml(self):
        def frontmatter(skill_name):
            txt = (ROOT / 'skills' / skill_name / 'SKILL.md').read_text(encoding='utf-8')
            return re.match(r'^---\r?\n(.*?)\r?\n---', txt, re.S).group(1), txt

        # Tier 1: external Codex council (asked or pre-authorized only)
        council_fm, _ = frontmatter('council')
        self.assertIn('asked', council_fm.lower())
        self.assertIn('pre-authorized', council_fm.lower())
        self.assertIn('skip', council_fm.lower())

        # Tier 2: proportional heavy skills (skip routine turns; --full guarded in skim-review)
        for name in ('idea-audit', 'skim-review', 'paper-reality-check'):
            fm, _ = frontmatter(name)
            self.assertIn('skip', fm.lower(), f'{name}: missing routine-turn skip guard in frontmatter')
        skim_fm, skim_body = frontmatter('skim-review')
        self.assertIn('only when asked', skim_fm.lower())
        self.assertIn('only when asked', skim_body.lower())
        self.assertNotIn('or a paper going to a venue', skim_body.lower())

        # Tier 3: manual-only side-effectful skill
        rp_fm, _ = frontmatter('results-page')
        self.assertIn('disable-model-invocation: true', rp_fm)
        rp_yaml = (ROOT / 'skills/results-page/agents/openai.yaml').read_text(encoding='utf-8')
        self.assertIn('allow_implicit_invocation: false', rp_yaml)

        # OpenAI yaml parity for implicit-allowed academic review skills
        for name in ('paper-reality-check', 'review-final-pass'):
            yaml_txt = (ROOT / 'skills' / name / 'agents/openai.yaml').read_text(encoding='utf-8')
            self.assertIn('allow_implicit_invocation: true', yaml_txt, f'{name}: expected implicit invocation true')

    def test_link_sh_packs_cover_all_skills_and_experimental(self):
        link_sh = (ROOT / 'link.sh').read_text(encoding='utf-8')
        pack_members = set()
        for m in re.finditer(r'selected\+=\(([^)]+)\)', link_sh):
            for tok in m.group(1).split():
                if not tok.startswith('"'):
                    pack_members.add(tok)
        expected = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')} | {
            p.parent.name for p in (ROOT / 'experimental').glob('*/SKILL.md')
        }
        self.assertEqual(pack_members, expected)
        self.assertIn('*/.agents/skills:hybrid', link_sh)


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

    def test_tex_run_in_bold_ignores_comments_and_verbatim(self):
        commented = '% \\paragraph{Ignored.} Normal text.\n\\begin{verbatim}\n\\paragraph{Also ignored.}\n\\end{verbatim}\n'
        self.assertEqual(prose_lint.check_text(commented, Path('/tmp/paper.tex')), [])
        real = '\\paragraph{Real head.} Accuracy rose to 84\\%.\n'
        hits = prose_lint.check_text(real, Path('/tmp/paper.tex'))
        self.assertTrue(any('run-in bold head' in h for h in hits), f'got {hits}')

    def test_transition_opener_only_at_paragraph_start(self):
        wrapped = 'Accuracy rose on five datasets.\nMoreover, latency dropped by half.\n'
        self.assertEqual(prose_lint.check_text(wrapped, Path('/tmp/report.md')), [])
        para_start = 'Accuracy rose on five datasets.\n\nMoreover, latency dropped by half.\n'
        hits = prose_lint.check_text(para_start, Path('/tmp/report.md'))
        self.assertTrue(any('"Moreover,"' in h for h in hits), f'got {hits}')

    def test_markdown_heading_does_not_inflate_sentence_length(self):
        raw = '## Short heading without blank line\n' + ' '.join(['word'] * 38) + '.\n'
        self.assertEqual(prose_lint.check_text(raw, Path('/tmp/report.md')), [])

    def test_cli_mode_and_error_exits(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'draft.md'
            p.write_text('We delve into the results.\n', encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = prose_lint.run_cli([str(p)])
            self.assertEqual(rc, 1)
            p.write_text('Accuracy rose from 71% to 74%.\n', encoding='utf-8')
            with contextlib.redirect_stdout(io.StringIO()):
                rc = prose_lint.run_cli([str(p)])
            self.assertEqual(rc, 0)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc_missing = prose_lint.run_cli([str(Path(td) / 'nope.md')])
                rc_dir = prose_lint.run_cli([td])
            self.assertEqual(rc_missing, 2)
            self.assertEqual(rc_dir, 2)
            self.assertIn('file not found', err.getvalue())
            self.assertIn('not a regular file', err.getvalue())

    def test_project_word_list_and_hook_suppression(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / '.prose-lint-words.txt').write_text('lockbox -> held-out test set\n', encoding='utf-8')
            draft = root / 'report.md'
            draft.write_text('We evaluate on the lockbox split.\n', encoding='utf-8')
            payload = json.dumps({'tool_input': {'file_path': str(draft), 'new_string': 'We evaluate on the lockbox split.'}})
            out = io.StringIO()
            with mock.patch.object(sys, 'stdin', io.StringIO(payload)), contextlib.redirect_stdout(out):
                prose_lint.run_hook()
            data = json.loads(out.getvalue())
            self.assertIn('use held-out test set', data['hookSpecificOutput']['additionalContext'])

            (root / '.prose-lint-off').write_text('', encoding='utf-8')
            out2 = io.StringIO()
            with mock.patch.object(sys, 'stdin', io.StringIO(payload)), contextlib.redirect_stdout(out2):
                prose_lint.run_hook()
            self.assertEqual(out2.getvalue(), '')


class TestSkimView(unittest.TestCase):
    def test_markdown_bold_captions_frontmatter_fences_and_last(self):
        md = (
            '---\ntitle: Demo\n---\n\n'
            '## Introduction\n\n'
            'Our method cuts error by 12% on five benchmarks.\n\n'
            'Middle detail paragraph that should not appear in skim view.\n\n'
            'The closing paragraph explains why the gain generalizes across sites.\n\n'
            '```python\n# Not a heading\nx = 1\n```\n\n'
            '**Figure 1:** Accuracy across five datasets.\n\n'
            '## Summary of Ablations\n\n'
            'First ablation paragraph with enough words to count here.\n\n'
            'Middle ablation detail that should stay hidden from skim view.\n\n'
            'Final ablation takeaway paragraph with enough words to count here.\n\n'
            '## Conclusion\n\n'
            'The simpler design wins on every split.\n'
        )
        items = list(skim_view.skim_md(md))
        kinds = [k for k, _ in items]
        heads = [v for k, v in items if k == 'HEADING']
        caps = [v for k, v in items if k == 'CAPTION']
        joined = '\n'.join(v for _, v in items)
        self.assertNotIn('Not a heading', heads)
        self.assertEqual(heads, ['Introduction', 'Summary of Ablations', 'Conclusion'])
        self.assertEqual(len(caps), 1)
        self.assertIn('Figure 1', caps[0])
        self.assertIn('FIRST', kinds)
        self.assertIn('LAST', kinds)
        self.assertIn('PARA', kinds)
        self.assertNotIn('Middle detail paragraph', joined)
        self.assertNotIn('Middle ablation detail', joined)

    def test_latex_nested_braces_optional_args_tables_and_root_input(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'sub').mkdir()
            (root / 'sub' / 'sec.tex').write_text(
                r'\section[Short]{Results on $L_2$}' + '\n'
                + r'\label{sec:res}' + '\n'
                + r'\begin{table}Table row one two three four five six seven.\end{table}' + '\n\n'
                + r'\citet{smith2025} show accuracy improves from 70\% to 84\% on held-out folds.' + '\n\n'
                + r'\input{sub/end}' + '\n',
                encoding='utf-8',
            )
            (root / 'sub' / 'end.tex').write_text(
                r'\section{Summary of Ablations}' + '\n\n'
                + 'First ablation paragraph with enough words to count cleanly.\n\n'
                + 'Middle ablation paragraph should stay skipped by skim mode.\n\n'
                + 'Final ablation paragraph with enough words to count cleanly.\n\n'
                + r'\section{CONCLUSION}' + '\n\n'
                + 'Simple calibration beats larger ensembles on every metric.\n',
                encoding='utf-8',
            )
            main = root / 'main.tex'
            main.write_text(
                r'\title[Short]{Main \textsc{Title}}' + '\n'
                + r'\section{Abstract}' + '\n\n'
                + 'We cut latency by 4x on every evaluated workload.\n\n'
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
            self.assertEqual(by_kind['HEADING'], ['Abstract', r'Results on $L_2$', 'Summary of Ablations', 'CONCLUSION'])
            self.assertFalse(any('Table row one' in s for _, s in items))
            self.assertFalse(any('Middle ablation paragraph' in s for _, s in items))
            self.assertEqual(len(by_kind['PARA']), 2)

    def test_plain_pdf_allcaps_references_and_numbered_prose(self):
        plain = (
            'ABSTRACT\n\nOur calibration method raises precision by 6.4 points on held-out tests.\n\n'
            '1 Introduction\n\n20 patients received the standard protocol in the pilot cohort.\n\n'
            'TABLE 1\n\nFigure 1: Accuracy and latency across eight benchmark models.\n\n'
            'CONCLUSION\n\nSimple recalibration matches larger ensembles at one-fifth the latency.\n\n'
            'REFERENCES\n\nSmith J. et al. 2024 Calibration under hospital domain shift.\n'
        )
        items = list(skim_view.skim_plain(plain))
        heads = [v for k, v in items if k == 'HEADING']
        self.assertEqual(heads, ['ABSTRACT', '1 Introduction', 'CONCLUSION', 'REFERENCES'])
        paras = [v for k, v in items if k == 'PARA']
        self.assertFalse(any('Smith J.' in p for p in paras), f'References leaked into PARA: {paras}')

    def test_cli_help_and_multifile_headers(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                skim_view.main(['--help'])
            self.assertEqual(cm.exception.code, 0)
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / 'a.md'
            b = Path(td) / 'b.md'
            a.write_text('## Intro\n\nFirst file finding with enough words here.\n', encoding='utf-8')
            b.write_text('## Intro\n\nSecond file finding with enough words here.\n', encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                skim_view.main([str(a), str(b)])
            out = buf.getvalue()
            self.assertIn(f'=== {a} ===', out)
            self.assertIn(f'=== {b} ===', out)
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm2:
                    skim_view.main([str(Path(td) / 'missing.md')])
            self.assertEqual(cm2.exception.code, 2)


class TestCheckEdit(unittest.TestCase):
    def test_nums_ranges_and_signed_values(self):
        c = check_edit.nums('Change was –3.5% vs +4.2% (n = 1,200; range 71 – 74% and 71%–74%, ci -8.7–1.0, eps 1.5e-3).')
        self.assertEqual(c['-3.5%'], 1)
        self.assertEqual(c['4.2%'], 1)
        self.assertEqual(c['1200'], 1)
        self.assertEqual(c['71'], 1)
        self.assertEqual(c['71%'], 1)
        self.assertEqual(c['74%'], 2)
        self.assertEqual(c['-74%'], 0)
        self.assertEqual(c['-8.7'], 1)
        self.assertEqual(c['1.0'], 1)
        self.assertEqual(c['1.5e-3'], 1)

    def test_sentences_abbreviations_headings_and_lists(self):
        txt = '## Results\n- Dr. Smith and Prof. Lee saw Fig. 2 hold.\n- Second bullet stays separate.'
        sents = check_edit.sentences(txt)
        self.assertEqual(len(sents), 3, f'unexpected split: {sents}')
        self.assertIn('Dr Smith', sents[1])

    def test_cli_checks_and_missing_file(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                check_edit.main(['--help'])
            self.assertEqual(cm.exception.code, 0)
        with tempfile.TemporaryDirectory() as td:
            old_p = Path(td) / 'old.txt'
            new_p = Path(td) / 'new.txt'
            rej_p = Path(td) / 'rej.txt'
            old_p.write_text('Accuracy rose from 71% to 74%.\n', encoding='utf-8')
            new_p.write_text('Accuracy rose from 71% to 75% on the the lockbox split (see ?? and [?]).\n', encoding='utf-8')
            rej_p.write_text('lockbox -> held-out test set\n', encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                check_edit.main([str(old_p), str(new_p), '--reject', str(rej_p)])
            out = buf.getvalue()
            self.assertIn("lost numbers: ['74%']", out)
            self.assertIn("new numbers: ['75%']", out)
            self.assertIn('doubled word: the the', out)
            self.assertIn('undefined refs (??): 1', out)
            self.assertIn('undefined cites ([?]): 1', out)
            self.assertIn('rejected word "lockbox"', out)
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm2:
                    check_edit.main([str(old_p), str(Path(td) / 'missing.txt')])
            self.assertEqual(cm2.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
