"""Contracts for framework-native cognition helpers (no engine or model needed)."""
import ast
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('native_cognition', ROOT / 'native_cognition.py')
nc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nc)


class NativeCognition(unittest.TestCase):
    def test_explanation_parsed(self):
        out = nc._parse_explanation('Reason: too costly | Barrier: unstable data | Condition: a free trial')
        self.assertEqual(out, {'reason': 'too costly', 'barrier': 'unstable data', 'condition': 'a free trial'})

    def test_missing_parts_labelled_not_invented(self):
        out = nc._parse_explanation('I would wait and see.')
        self.assertEqual(out['reason'], 'I would wait and see.')
        self.assertEqual(out['barrier'], 'Not stated by the participant.')
        self.assertEqual(out['condition'], 'Not stated by the participant.')

    def test_consistency_flags(self):
        self.assertIsNotNone(nc.consistency_flag({'decision': 'proceed', 'interest': 5, 'feasibility': 0}))
        self.assertIsNotNone(nc.consistency_flag({'decision': 'proceed', 'interest': 0, 'feasibility': 5}))
        self.assertIsNotNone(nc.consistency_flag({'decision': 'decline', 'interest': 10, 'feasibility': 10}))
        self.assertIsNone(nc.consistency_flag({'decision': 'defer', 'interest': 5, 'feasibility': 3.3}))

    def test_choice_scales_cover_rubric(self):
        self.assertEqual(sorted(nc.INTEREST_SCORE.values()), [0, 2.5, 5, 7.5, 10])
        self.assertEqual(set(nc.DECISIONS_PURCHASE.values()), {'proceed', 'defer', 'decline'})
        self.assertEqual(set(nc.DECISIONS_EXPANSION.values()), {'proceed', 'defer', 'decline'})

    def test_adapters_no_longer_use_single_prompt_decide(self):
        """Regression for F2: Idea/Expansion adapters must call native cognition, not lab_common.decide."""
        tree = ast.parse((ROOT / 'run_native_lab.py').read_text())
        for fn in (n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in ('concordia', 'agentsociety')):
            calls = {c.func.id for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
            self.assertNotIn('decide', calls, fn.name)
            self.assertTrue(calls & {'concordia_participant', 'agentsociety_cohorts'}, fn.name)


if __name__ == '__main__':
    unittest.main()


class AdLabNative(unittest.TestCase):
    def test_ad_lab_uses_native_tinytroupe_cognition(self):
        """Regression for F2: no custom ActionGenerator may replace TinyTroupe's own action generation."""
        src = (ROOT / 'run_ad_lab.py').read_text()
        self.assertNotIn('ActionGenerator', src)
        self.assertIn('listen_and_act', src)
        self.assertIn('native_evaluation(TinyPerson', src)

    def test_ad_config_uses_local_long_context_model_without_cache(self):
        src = (ROOT / 'ad_lab.py').read_text()
        for needle in ('API_TYPE=ollama', 'simlab-qwen2.5:3b-16k', 'CACHE_API_CALLS=False', 'MAX_IMAGE_STIMULI_TO_RECALL=0'):
            self.assertIn(needle, src)


class AgentSocietyAnswers(unittest.TestCase):
    class A:
        def __init__(self, raw, parsed=None, ok=False):
            self.raw_text, self.parsed_value, self.parse_success = raw, parsed, ok

    def test_schema_echo_is_not_an_answer(self):
        a = self.A("{'description': 'Complete answer returned to the caller.', 'properties': {'answer': {'description': 'Would not adopt'}}}")
        self.assertIsNone(nc._choice_answer(a))

    def test_raw_text_choice_and_negation(self):
        self.assertEqual(nc._choice_answer(self.A('I would not adopt it right now.')), 'Would not adopt')
        self.assertEqual(nc._choice_answer(self.A('I would adopt it under this condition.')), 'Adopt it under this condition')
        self.assertEqual(nc._choice_answer(self.A('x', 'Wait or need more information', True)), 'Wait or need more information')

    def test_numbers_from_raw_text(self):
        self.assertEqual(nc._num_answer(self.A('About 7/10 for me')), 7.0)
        self.assertEqual(nc._num_answer(self.A('15')), 10.0)
        self.assertIsNone(nc._num_answer(self.A('{"type": "integer"}', {'type': 'integer'})))

    def test_complete_requires_all_three(self):
        full = {'decision': self.A('Would not adopt', 'Would not adopt', True), 'interest': self.A('3'), 'feasibility': self.A('2')}
        self.assertTrue(nc._complete(full))
        self.assertFalse(nc._complete({**full, 'feasibility': self.A('no idea')}))


class AdLabEcho(unittest.TestCase):
    def test_rating_echo_is_not_an_improvement(self):
        src = (ROOT / 'run_ad_lab.py').read_text()
        ns = {}
        start = src.index('def is_rating_echo'); end = src.index('def native_evaluation')
        exec(src[start:end], ns)
        self.assertTrue(ns['is_rating_echo']("hook=5; engagement=8; memorability=7; relevance=6; cta=9"))
        self.assertFalse(ns['is_rating_echo']("Show the price and a photo of a real trader using the app"))


class ExplanationSeparators(unittest.TestCase):
    def test_semicolon_separated_parts(self):
        out = nc._parse_explanation('Barrier: Pricing not determined; Condition: Verify pricing via a small pilot')
        self.assertEqual(out['barrier'], 'Pricing not determined')
        self.assertEqual(out['condition'], 'Verify pricing via a small pilot')


class AdLabTaggedReplies(unittest.TestCase):
    def fn(self):
        src = (ROOT / 'run_ad_lab.py').read_text()
        ns = {}
        start = src.index("ACTION_TAGS="); end = src.index('def _talk(')
        exec(src[start:end], ns)
        return ns['tagged_actions']

    def test_think_talk_tags_become_actions(self):
        # Shape observed on real run cdc7fa6e… (27 Nov 2026)
        out = self.fn()("<THINK>\nI see the ad offering remote VA jobs.\n</THINK>\n<TALK>\nIt seems promising, but I am not sure I trust it.\n</TALK>")
        self.assertEqual([a['type'] for a in out['actions']], ['THINK', 'TALK', 'DONE'])
        self.assertEqual(out['actions'][1]['content'], 'It seems promising, but I am not sure I trust it.')

    def test_unclosed_final_tag_kept(self):
        out = self.fn()("<THINK>curious</THINK><TALK>Looks useful but vague")
        self.assertEqual(out['actions'][1]['content'], 'Looks useful but vague')

    def test_no_tags_returns_empty(self):
        self.assertEqual(self.fn()("just prose"), {})

    def test_unit_retry_covers_any_exception(self):
        self.assertIn('except Exception:  # any single-unit failure', (ROOT / 'run_ad_lab.py').read_text())
