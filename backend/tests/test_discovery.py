"""Run directly with unittest; no Flask application or network is imported."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('discovery', Path(__file__).resolve().parents[1] / 'app/validation/discovery.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DiscoveryTests(unittest.TestCase):
    def payload(self, **extra):
        return {'kind': 'idea', 'brief': 'A booking service for salons.', **extra}

    def test_extracts_missing_preserves_known_and_caps_questions(self):
        result = module.discover(self.payload(known={'goal': 'My edited goal'}),
                                 lambda *_: {'fields': {'goal': 'Overwrite', 'problem': 'Missed bookings', 'solution': 'Booking service'}})
        self.assertEqual(result['fields']['goal'], 'My edited goal')
        self.assertEqual([q['id'] for q in result['questions']], ['market', 'customer'])
        self.assertFalse(result['complete'])

    def test_single_answer_is_mapped_before_extraction(self):
        def infer(prompt, tokens):
            self.assertIn('"market": "Canada"', prompt)
            return {'fields': {'market': 'Invented market'}}
        result = module.discover(self.payload(answer='Canada', question_ids=['market']), infer)
        self.assertEqual(result['fields']['market'], 'Canada')

    def test_two_answers_are_not_blindly_assigned(self):
        result = module.discover(self.payload(answer='Canada; higher sales', question_ids=['market', 'goal']), lambda *_: {'fields': {}})
        self.assertEqual(result['fields'], {})
        self.assertEqual(len(result['questions']), 2)

    def test_model_failure_is_recoverable(self):
        def fail(*_):
            raise TimeoutError('private provider detail')
        result = module.discover(self.payload(known={'market': 'Kenya'}), fail)
        self.assertEqual(result['mode'], 'fallback')
        self.assertEqual(result['fields'], {'market': 'Kenya'})
        self.assertNotIn('private', result['warning'])
        self.assertEqual(len(result['questions']), 2)

    def test_invalid_model_output_cannot_set_complete(self):
        for extracted in ({'complete': True}, {'fields': {'unknown': 'x'}}, {'fields': {'goal': ['x']}}, {'fields': {'goal': 'x' * 2001}}):
            with self.subTest(extracted=str(extracted)[:50]):
                result = module.discover(self.payload(), lambda *_, r=extracted: r)
                self.assertFalse(result['complete'])
                self.assertEqual(result['mode'], 'fallback')

    def test_mixed_narrative_prompt_defines_required_fields_before_optional(self):
        brief = ('I am building a $20 monthly coffee subscription for commuters in Chicago, United States. '
                 'It solves long morning queues with preordered pickup. I want to test purchase intent. '
                 'Commuters pay the monthly subscription.')
        def infer(prompt, _):
            self.assertIn('The decision, experiment objective', prompt)
            self.assertIn('The explicitly named geographic location', prompt)
            self.assertIn('How money is earned', prompt)
            self.assertLess(prompt.index('"goal":'), prompt.index('"pricing":'))
            self.assertIn('not a copy of the entire paragraph', prompt)
            self.assertIn('Do not infer missing facts, invent values', prompt)
            self.assertIn(brief, prompt)
            return {'fields': {'goal': 'Test purchase intent', 'market': 'Chicago, United States',
                               'problem': 'Long morning queues', 'solution': 'Coffee subscription with preordered pickup',
                               'customer': 'Commuters use and pay', 'revenue': 'Monthly subscription paid by commuters',
                               'pricing': '$20 monthly'}}
        result = module.discover({'kind': 'idea', 'brief': brief}, infer)
        self.assertTrue(result['complete'])
        self.assertEqual(result['questions'], [])
        self.assertEqual(result['fields']['goal'], 'Test purchase intent')

    def test_two_partial_extractions_complete_required_fields(self):
        calls = []
        def infer(prompt, _):
            calls.append(prompt)
            if len(calls) == 1:
                return {'fields': {'goal': 'Test purchase intent', 'market': 'Chicago', 'revenue': 'Monthly subscription'}}
            self.assertIn('ONLY these missing required fields', prompt)
            self.assertIn('"problem":', prompt)
            self.assertIn('"known":', prompt)
            return {'fields': {'problem': 'Long queues', 'solution': 'Preorder pickup', 'customer': 'Commuters'}}
        result = module.discover(self.payload(), infer)
        self.assertTrue(result['complete'])
        self.assertEqual(len(calls), 2)
        self.assertEqual(result['questions'], [])

    def test_failed_second_pass_preserves_first_pass_fields(self):
        calls = []
        def infer(*_):
            calls.append(1)
            if len(calls) == 1:
                return {'fields': {'goal': 'Purchase intent'}}
            raise TimeoutError()
        result = module.discover(self.payload(), infer)
        self.assertEqual(result['fields']['goal'], 'Purchase intent')
        self.assertEqual(result['mode'], 'fallback')
        self.assertEqual(len(calls), 2)

    def test_empty_first_pass_does_not_retry(self):
        calls = []
        def infer(*_):
            calls.append(1)
            return {'fields': {}}
        result = module.discover(self.payload(), infer)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(result['questions']), 2)

    def test_completion_uses_required_fields(self):
        fields = {k: 'Provided ' + k for k in module.REQUIRED['ads']}
        result = module.discover({'kind': 'ads', 'brief': 'Test this ad', 'known': fields}, lambda *_: {'fields': {}})
        self.assertTrue(result['complete'])
        self.assertEqual(result['questions'], [])

    def test_second_pass_ignores_repeated_known_values(self):
        calls = iter([{'fields': {'goal': 'User goal', 'market': 'Kenya', 'customer': 'Shoppers'}},
                      {'fields': {'goal': 'Do not overwrite', 'success': 'Stated success'}}])
        result = module.discover({'kind': 'ads', 'brief': 'An ad'}, lambda *_: next(calls))
        self.assertEqual(result['fields']['goal'], 'User goal')
        self.assertEqual(result['fields']['success'], 'Stated success')
        self.assertTrue(result['complete'])

    def test_model_can_return_allowlisted_fields_without_wrapper(self):
        calls = iter([{'goal':'Test intent','market':'Kenya','customer':'Shoppers'}, {'success':'Measure interest'}])
        result = module.discover({'kind':'ads','brief':'An ad'}, lambda *_:next(calls))
        self.assertTrue(result['complete'])
        self.assertEqual(result['mode'],'model')
        self.assertEqual(result['fields']['success'],'Measure interest')

    def test_client_validation_precedes_inference(self):
        invalid = [None, [], self.payload(kind='other'), self.payload(kind={}), self.payload(brief=''), self.payload(known=[]), self.payload(known={'unknown': 'x'}), self.payload(answer=2), self.payload(question_ids=['goal', 'goal']), self.payload(question_ids=[{}]), self.payload(answer='x'*2001, question_ids=['goal'])]
        def unexpected(*_):
            self.fail('Invalid input reached inference')
        for payload in invalid:
            with self.subTest(payload=str(payload)[:50]):
                with self.assertRaises(ValueError):
                    module.discover(payload, unexpected)


if __name__ == '__main__':
    unittest.main()
