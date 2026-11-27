"""Run the actual staged engine without importing the Flask app bootstrap."""
import importlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest

ROOT = Path(__file__).parents[1] / 'app'
for name, directory in [('panel_test_app', ROOT), ('panel_test_app.validation', ROOT / 'validation'), ('panel_test_app.utils', ROOT / 'utils')]:
    module = types.ModuleType(name)
    module.__path__ = [str(directory)]
    sys.modules[name] = module
engine = importlib.import_module('panel_test_app.validation.engine')
personas = importlib.import_module('panel_test_app.validation.personas')


class EnginePanelTests(unittest.TestCase):
    def config(self):
        return {'count': 12, 'audience': ['Parent', 'School bursar'], 'audience_mode': 'manual',
                'market': 'Nigeria', 'objective': 'Assess school payments', 'research_query': 'Nigeria fees',
                'kind': 'ads', 'discovery': {'pricing': 'NGN 500 monthly'}}

    def test_exact_selected_profiles_evaluated_for_each_asset(self):
        config = self.config()
        config['personas'] = personas.build_personas(config, config['audience'])
        config['personas'][0]['budget'] = 'User edited budget context'
        evaluated = []
        def infer(prompt, tokens):
            if prompt.startswith('Independently evaluate'):
                data = json.loads(prompt.split('ordinal rubric, not a probability. Return ', 1)[1].split('. ', 1)[1])
                evaluated.append(data['persona'])
                return {'score': 65, 'reason': 'Transparent cost', 'objection': 'Needs proof of reliability'}
            return {'headline': 'Clearer payment information'}
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / 'first.txt'
            second = Path(directory) / 'second.txt'
            first.write_text('School payments for NGN 500 monthly')
            second.write_text('A second payment message')
            result = engine.run(config, [('First', first), ('Second', second)], lambda *_: None,
                                lambda: False, infer=infer, search=lambda q: ([], []))
        self.assertEqual(24, len(evaluated))
        self.assertEqual('User edited budget context', evaluated[0]['budget'])
        self.assertEqual([p['profile_id'] for p in evaluated[:12]], [p['profile_id'] for p in evaluated[12:]])
        self.assertEqual(12, len(result['personas']))
        self.assertTrue(all(len(r['individual_evaluations']) == 12 for r in result['ranking']))
        self.assertEqual('Needs proof of reliability', result['ranking'][0]['individual_evaluations'][0]['objection'])
        self.assertEqual({'Parent': 65, 'School bursar': 65}, result['ranking'][0]['segments'])

    def test_invalid_panel_stops_before_scoring(self):
        config = self.config()
        config['personas'] = []
        with self.assertRaises(ValueError):
            engine.run(config, [], lambda *_: None, lambda: False,
                       infer=lambda *_: self.fail('Should not call inference'), search=lambda q: ([], []))

    def test_legacy_idea_manual_panel_and_cancellation(self):
        config = {**self.config(), 'kind': 'idea'}
        result = engine.run(config, [], lambda *_: None, lambda: False,
                            infer=lambda prompt, _: {'score': 50, 'reason': 'Hypothesis', 'objection': ''},
                            search=lambda q: ([], []))
        self.assertEqual(12, result['ranking'][0]['evaluations'])
        self.assertEqual(12, len(result['personas']))
        with self.assertRaises(InterruptedError):
            engine.run(config, [], lambda *_: None, lambda: True)


if __name__ == '__main__':
    unittest.main()
