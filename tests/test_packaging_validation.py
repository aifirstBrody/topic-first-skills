import copy
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_rank import candidate, m

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'skills/topic-first-discovery'


def review():
    return dict(topic='fixture', task='fixture', acceptance_checks=['check'], candidates=[candidate()])


class ValidationTests(unittest.TestCase):
    def test_review_structures(self):
        for value in (None, [], '', 1, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.rank(value)

    def test_context_types(self):
        for key, values in {'topic': [[], 1, True], 'task': [{}, 1],
                            'acceptance_checks': ['check', {}, [None], [''] ],
                            'candidates': [None, {}, 'candidate']}.items():
            for value in values:
                r = review(); r[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    m.rank(r)

    def test_candidate_structures(self):
        for value in (None, [], '', 1, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.evaluate(value)

    def test_nested_structures(self):
        for value in (None, [], '', 1, True):
            for level in ('dimensions', 'dimension'):
                c = candidate()
                if level == 'dimensions': c['dimensions'] = value
                else: c['dimensions']['topic_fit'] = value
                with self.subTest(level=level, value=value), self.assertRaises(ValueError):
                    m.evaluate(c)

    def test_evidence_types(self):
        for value in (None, [], ['passed'], {}, True, 1):
            for field in ('test_evidence', 'evidence'):
                c = candidate()
                if field == 'test_evidence': c[field] = value
                else: c['dimensions']['topic_fit'][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    m.evaluate(c)

    def test_gaps_types(self):
        for value in (None, 'gap', {}, [None]):
            c = candidate(); c['gaps'] = value
            with self.subTest(value=value), self.assertRaises(ValueError): m.evaluate(c)

    def test_missing_evidence_still_zero(self):
        c = candidate(); del c['dimensions']['topic_fit']['evidence']
        self.assertEqual(m.evaluate(c)['effective_dimensions']['topic_fit'], 0)

    def test_standalone_package_and_root_equality(self):
        fixture = ROOT / 'examples/synthetic-review.json'
        self.assertEqual(fixture.read_bytes(), (PACKAGE / 'synthetic-review.json').read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / 'skill'
            shutil.copytree(PACKAGE, target)
            standalone = subprocess.run([sys.executable, 'scripts/rank.py', 'synthetic-review.json'],
                                        cwd=target, capture_output=True, text=True, check=True)
            root = subprocess.run([sys.executable, 'scripts/rank.py', str(fixture)],
                                  cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(root.stdout), json.loads(standalone.stdout))
            self.assertTrue((target / 'references/rubric.md').is_file())

    def test_cli_invalid_structure_no_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / 'bad.json'; p.write_text('null')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/rank.py'), str(p)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('Review error:', result.stderr)
            self.assertNotIn('Traceback', result.stderr)
