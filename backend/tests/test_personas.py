import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('personas', Path(__file__).parents[1] / 'app/validation/personas.py')
personas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(personas)


class PersonaTests(unittest.TestCase):
    def config(self, count=8, **extra):
        return {'count': count, 'market': 'Nigeria', 'objective': 'Test a school payment app',
                'discovery': {'customer': 'Parents paying school fees and school administrators', 'pricing': 'NGN 500 monthly'}, **extra}

    def test_exact_counts_and_stable_unique_individuals(self):
        for count in range(1, 16):
            config = self.config(count)
            panel = personas.build_personas(config, ['Parent'])
            self.assertEqual(count, len(panel))
            self.assertEqual(count, len({p['profile_id'] for p in panel}))
            self.assertEqual(panel, personas.build_personas(config, ['Parent']))
            self.assertEqual(count, len(set(p['portrait_variant'] for p in panel)))
            self.assertTrue(all(0 <= p['portrait_variant'] < 16 for p in panel))

    def test_manual_role_profiles_have_product_and_pricing_context(self):
        def forbidden(*args):
            raise AssertionError('Manual mode must not call model')
        panel = personas.recommend_panel(self.config(12, audience='Parent;School administrator', audience_mode='manual'), forbidden)
        self.assertEqual(12, len(panel['personas']))
        self.assertEqual(['Parent', 'School administrator'], panel['roles'])
        self.assertTrue(all(p['pricing_context'] == 'NGN 500 monthly' for p in panel['personas']))
        self.assertTrue(all('school payment app' in p['product_context']['objective'] for p in panel['personas']))

    def test_nigerian_variation_is_explicitly_synthetic(self):
        panel = personas.build_personas(self.config(15), ['Parent'])
        self.assertEqual(15, len({p['city'] for p in panel}))
        self.assertEqual(3, len({p['budget'] for p in panel}))
        self.assertGreater(len({p['digital_access'] for p in panel}), 3)
        self.assertTrue(all(p['synthetic'] and p['portrait_group'] == 'nigeria' for p in panel))
        self.assertTrue(all('ethnicity' not in p and 'religion' not in p for p in panel))
        self.assertTrue(all('never infer thoughts' in p['reasoning_basis'] for p in panel))

    def test_direct_roles_and_investor_filter(self):
        def infer(prompt, tokens):
            self.assertIn('discovery.customer', prompt)
            return {'roles': [{'role': 'Parent', 'relationship': 'payer', 'reason': 'Pays school fees'},
                              {'role': 'Investor', 'relationship': 'decisionmaker', 'reason': 'Generic investor'},
                              {'role': 'Missing relevance', 'relationship': 'user'},
                              'Invalid role']}
        result = personas.recommend_panel(self.config(15), infer)
        self.assertEqual(['Parent'], result['roles'])
        self.assertEqual(15, len(result['personas']))

    def test_fallback_preserves_explicit_customer(self):
        def failed(*args):
            raise TimeoutError()
        result = personas.recommend_panel(self.config(), failed)
        self.assertIn('Parents paying school fees', result['roles'][0])
        self.assertTrue(result['warnings'])

    def test_hybrid_keeps_user_roles(self):
        result = personas.recommend_panel(self.config(audience=['School bursar'], audience_mode='hybrid'),
                  lambda *_: {'roles': [{'role': 'Parent', 'relationship': 'payer', 'reason': 'Pays school fees'}]})
        self.assertEqual(['School bursar', 'Parent'], result['roles'])

    def test_research_callback_contract_and_failure(self):
        calls = []
        def research(query, sources):
            calls.append((query, sources))
            return [{'title': 'Source metadata'}], ['Metadata only']
        result = personas.recommend_panel(self.config(), lambda *_: {}, research)
        self.assertEqual(1, len(calls))
        self.assertIn('Metadata only', result['warnings'])

    def test_invalid_counts(self):
        for count in (0, 16, True, 2.5, None):
            with self.assertRaises(ValueError):
                personas.build_personas(self.config(count), ['Parent'])

    def test_role_brief_and_city_boundary(self):
        config = self.config(audience=['Parent'], role_context={'Parent': 'Pays tuition; wants predictable fees.'})
        panel = personas.build_personas(config, ['Parent'])
        self.assertEqual('Pays tuition; wants predictable fees.', panel[0]['role_context'])
        self.assertEqual('general', personas.build_personas({**config, 'market': 'San Jose'}, ['Parent'])[0]['portrait_group'])
        # The same role has multiple budgets: no occupation or nationality
        # determines spending capacity or a single predictable reaction.
        self.assertEqual(3, len({p['budget'] for p in panel}))

    def test_validate_panel_and_reject_bad_client_fields(self):
        config = self.config(audience='Parent')
        panel = personas.validate_personas(config)
        self.assertEqual(8, len(panel))
        validated = personas.validate_personas({**config, 'personas': panel})
        self.assertEqual(8, len(validated))
        self.assertTrue(all(p['synthetic'] for p in validated))
        for mutation in ({'age': 17}, {'synthetic': False}, {'role': 'Unselected'},
                         {'portrait_group': '../bad'}, {'role_context': 'x' * 1001}):
            changed = [dict(p) for p in panel]
            changed[0].update(mutation)
            with self.assertRaises(ValueError):
                personas.validate_personas({**config, 'personas': changed})
        duplicate = [dict(p) for p in panel]
        duplicate[1]['profile_id'] = duplicate[0]['profile_id']
        with self.assertRaises(ValueError):
            personas.validate_personas({**config, 'personas': duplicate})


if __name__ == '__main__':
    unittest.main()
