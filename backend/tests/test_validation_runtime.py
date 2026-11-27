"""Isolated runtime contract tests; no app/db imports, model or network needed."""
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

DEV = Path('/Users/BlessedOne/MiroFish-Design-Dev/backend')
STAGED = Path(__file__).resolve().parents[1]


class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        base = Path(cls.temp.name)
        (base / 'app/validation').mkdir(parents=True)
        shutil.copy(STAGED / 'run_validation.py', base)
        shutil.copy(DEV / 'run_discovery.py', base)
        shutil.copy(DEV / 'app/validation/discovery.py', base / 'app/validation')
        for name in ('engine.py', 'personas.py', 'research_sources.py', 'meeting.py'):
            source = STAGED / 'app/validation' / name
            shutil.copy(source if source.exists() else DEV / 'app/validation' / name, base / 'app/validation')
        spec = importlib.util.spec_from_file_location('runtime_test', base / 'run_validation.py')
        cls.runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.runtime)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def config(self):
        return {'count': 4, 'kind': 'idea', 'objective': 'Test payment app', 'research_query': 'Nigeria payment app', 'audience_mode': 'manual', 'audience': 'shop owners', 'sources': [], 'market': 'Nigeria', 'discovery': {'problem': 'fees', 'solution': 'payments', 'customer': 'shop owners', 'revenue': 'subscription'}}

    def test_flask_panel_config_parity_without_flask_app(self):
        import ast
        tree = ast.parse((STAGED / 'app/api/validation.py').read_text())
        helper = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'panel_config')
        namespace = {'_count': self.runtime.personas._count, '_roles': self.runtime.personas._roles,
                     'catalog': self.runtime.research_sources.catalog}
        exec(compile(ast.Module(body=[helper], type_ignores=[]), '<flask-panel-config>', 'exec'), namespace)
        normalize = namespace['panel_config']
        c = normalize(dict(self.config(), sources=['OpenAlex', 'pubmed']))
        self.assertEqual(c['audience'], ['shop owners'])
        self.assertEqual(c['count'], 4)
        for invalid in (dict(c, count=True), dict(c, count=16), dict(c, sources=['unknown']), dict(c, discovery=[]), None):
            with self.subTest(config=invalid), self.assertRaises(ValueError):
                normalize(invalid)

    def test_ad_lab_submission_contract(self):
        c=dict(self.config(),lab='ad',kind='ads',creative_names=['Ad '+str(i) for i in range(20)])
        files=[('creative'+str(i)+'.png',b'image') for i in range(20)]
        self.assertEqual(len(self.runtime.validate_config(c,files,True)['creative_names']),20)
        for change in ({'creative_names':['Only one']},{'creative_names':['']*20},{'kind':'idea'}):
            with self.assertRaises(ValueError):self.runtime.validate_config(dict(c,**change),files,True)
        with self.assertRaises(ValueError):self.runtime.validate_config(dict(c,creative_names=['Document']),[('ad.pdf',b'pdf')],True)

    def test_native_lab_config_is_idempotent(self):
        facts={'product':'Records','problem':'Paper','audience':'Traders','market':'Nigeria','revenue':'Subscription','goal':'Choose offer'}
        for lab in ('idea','market','expansion'):
            values=dict(facts) if lab=='idea' else ({'event':'Fee change','audience':'Members','market':'Nigeria','goal':'Choose response'} if lab=='market' else {'product':'Records','home':'Nigeria','markets':'Ghana, Kenya','audience':'Traders','goal':'Choose pilot'})
            c=dict(self.config(),lab=lab,brief='Compare choices',run_id='fresh-id',discovery=values,options=[{'name':'Current terms'},{'name':'Changed terms'}],target_markets=['Ghana','Kenya'])
            first=self.runtime.validate_config(c,[],True)
            second=self.runtime.validate_config(first,[],True)
            self.assertEqual(first,second)
            self.assertEqual(len(first['options']),4 if lab=='expansion' else 2)
            for change in ({'options':[{'name':'Only'}]}, {'options':[{'name':'Same'},{'name':'same'}]}, {'research_enabled':'yes'}, {'brief':''}):
                with self.subTest(lab=lab,change=change),self.assertRaises(ValueError):
                    self.runtime.validate_config(dict(c,**change),[],True)
        for targets in ([],['Ghana','ghana'],['Ghana']*5,[12]):
            with self.assertRaises(ValueError):self.runtime.validate_config(dict(c,target_markets=targets),[],True)

    def test_validation(self):
        c = self.runtime.validate_config(self.config(), [], True)
        self.assertEqual(c['audience'], ['shop owners'])
        self.assertEqual(c['count'], 4)
        for bad in (0, 16, True, 3.5):
            with self.subTest(count=bad), self.assertRaises(ValueError):
                self.runtime.validate_config(dict(c, count=bad))
        with self.assertRaises(ValueError):
            self.runtime.validate_config(dict(c, sources=['Unknown']))
        with self.assertRaises(ValueError):
            self.runtime.validate_config(dict(c, custom_sources=['file:///etc/passwd']))

    def test_catalog_names_and_ids(self):
        names = self.runtime.source_names()
        self.assertIn('OpenAlex', names)
        self.assertIn('openalex', names)
        self.assertGreaterEqual(len(names), 46)

    def test_multipart_and_filename(self):
        c = dict(self.config(), kind='ads')
        body = ('--test\r\nContent-Disposition: form-data; name="config"\r\n\r\n' + json.dumps(c) + '\r\n--test\r\nContent-Disposition: form-data; name="files"; filename="../../brief.txt"\r\nContent-Type: text/plain\r\n\r\nhello\r\n--test--\r\n').encode()
        config, files = self.runtime.parse_multipart('multipart/form-data; boundary=test', body)
        self.assertEqual(files, [('brief.txt', b'hello')])

    def test_large_panel_configuration_is_bounded(self):
        r = self.runtime
        c = dict(self.config(), panel_notes='x' * 70000)
        def multipart(config):
            return ('--test\r\nContent-Disposition: form-data; name="config"\r\n\r\n' + json.dumps(config) + '\r\n--test--\r\n').encode()
        parsed, _ = r.parse_multipart('multipart/form-data; boundary=test', multipart(c))
        self.assertEqual(len(parsed['panel_notes']), 70000)
        with self.assertRaises(ValueError):
            r.parse_multipart('multipart/form-data; boundary=test', multipart(dict(c, panel_notes='x' * r.MAX_CONFIG)))
        self.assertIn("BASE.parent / 'models/whisper'", (STAGED / 'run_validation.py').read_text())

    def test_supplied_profiles_rejected_before_disk_writes(self):
        r = self.runtime
        with self.assertRaises(ValueError):
            r.start_experiment(dict(self.config(), personas=[{'synthetic': True}]), [])
        self.assertFalse(r.ACTIVE)

    def test_legacy_status_is_get_only_and_bounded(self):
        from unittest.mock import patch
        r = self.runtime
        class Response:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *_):
                pass
            def read(self, size):
                self.size = size
                return b'{"status":"completed","result":{"ranking":[]}}'
        response = Response()
        with patch.object(r, 'urlopen', return_value=response) as opened:
            value = r.legacy_status('a' * 32)
            self.assertTrue(value['legacy_runtime'])
            self.assertEqual(value['status'], 'completed')
            request = opened.call_args.args[0]
            self.assertEqual(request.get_method(), 'GET')
            self.assertEqual(request.full_url, 'http://127.0.0.1:5001/api/validation/experiments/' + 'a' * 32)
            self.assertEqual(response.size, 4_000_001)
            self.assertIsNone(r.legacy_status('../bad'))
            self.assertEqual(opened.call_count, 1)
        from urllib.error import URLError
        with patch.object(r, 'urlopen', side_effect=URLError('offline')):
            self.assertIsNone(r.legacy_status('a' * 32))

    def test_experiment_state_and_cancellation(self):
        r = self.runtime
        import threading
        started, release = threading.Event(), threading.Event()
        original = r.engine.run
        def fake_run(config, assets, update, cancelled, **kwargs):
            started.set()
            release.wait(2)
            if cancelled():
                raise InterruptedError('Cancelled')
            return {'ranking': []}
        r.engine.run = fake_run
        try:
            status, data = r.start_experiment(self.config(), [])
            self.assertEqual(status, 202)
            started.wait(1)
            self.assertEqual(r.start_experiment(self.config(), [])[0], 409)
            with r.LOCK:
                r.ACTIVE[data['id']].set()
            release.set()
            # Join the actual worker instead of arbitrary sleeps.
            import time
            end = time.monotonic() + 2
            while data['id'] in r.ACTIVE and time.monotonic() < end:
                release.wait(.001)
            state = json.loads((r.ROOT / data['id'] / 'state.json').read_text())
            self.assertEqual(state['status'], 'cancelled')
            self.assertTrue(r.ROOT.is_relative_to(Path(self.temp.name).resolve()))
        finally:
            release.set()
            r.engine.run = original


if __name__ == '__main__':
    unittest.main()
