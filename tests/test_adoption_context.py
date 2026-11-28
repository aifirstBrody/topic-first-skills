import copy
import unittest
from test_rank import candidate, m


def context():
    return dict(stars=0, contributors=2, recent_activity='Synthetic activity',
                usage='Synthetic usage', source='https://example.invalid/context',
                as_of='2026-11-28')


class AdoptionContextTests(unittest.TestCase):
    def test_round_trip_display_only(self):
        c = candidate(); baseline = m.evaluate(c)
        c['adoption_context'] = context()
        result = m.evaluate(c)
        self.assertEqual(result.pop('adoption_context'), context())
        self.assertEqual(result, baseline)

    def test_optional_and_partial(self):
        self.assertNotIn('adoption_context', m.evaluate(candidate()))
        for value in ({}, dict(source='https://example.invalid', as_of='2024-02-29'),
                      dict(stars=0, source='https://example.invalid', as_of='2024-02-29')):
            c = candidate(); c['adoption_context'] = value
            self.assertEqual(m.evaluate(c)['adoption_context'], value)

    def test_invalid_context(self):
        invalid = [None, [], '', True]
        for key in ('stars', 'contributors'):
            for value in (-1, True, 1.5, '2', None):
                invalid.append(dict(context(), **{key: value}))
        for key in ('recent_activity', 'usage', 'source'):
            for value in ('', '  ', None, [], 1, True):
                invalid.append(dict(context(), **{key: value}))
        for value in ('2026-02-29', '2026-13-01', '20261128', '2026-1-01',
                      '2026-11-28T00:00:00', '', None, 2026):
            invalid.append(dict(context(), as_of=value))
        invalid.extend([dict(context(), source='not a URL'),
                        dict(context(), source='https://'), {'unknown': 1}])
        for key in ('source', 'as_of'):
            value = context(); del value[key]; invalid.append(value)
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.evaluate(dict(candidate(), adoption_context=value))

    def test_no_rescue_or_gate_bypass(self):
        for change in ({'safety': 'fail'}, {'safety': 'unknown'}, {'license': 'restricted'},
                       {'license': 'unknown'}, {'compatible': False}, {'task_test_passed': False},
                       {'test_evidence': ''}, {'test_evidence': '   '}, {}):
            c = dict(candidate(), **change)
            if not change: c['dimensions']['topic_fit']['score'] = 1
            baseline = m.evaluate(c)
            c['adoption_context'] = dict(context(), stars=999999999)
            result = m.evaluate(c); result.pop('adoption_context')
            self.assertEqual(result, baseline)

    def test_ranking_unchanged_including_ties(self):
        a = candidate(); a['name'] = 'a'
        b = copy.deepcopy(a); b['name'] = 'b'
        review = dict(topic='fixture', task='fixture', acceptance_checks=['check'], candidates=[b, a])
        baseline = m.rank(review)
        b['adoption_context'] = dict(context(), stars=999999999)
        a['adoption_context'] = context()
        result = m.rank(review)
        for rating in result['ratings']: rating.pop('adoption_context')
        self.assertEqual(result, baseline)
