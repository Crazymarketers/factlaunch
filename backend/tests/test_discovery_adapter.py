import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('adapter', Path(__file__).resolve().parents[1] / 'run_discovery.py')
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class AdapterTests(unittest.TestCase):
    def handler(self, path, body=b'', size=None):
        handler = object.__new__(adapter.Handler)
        handler.path = path
        handler.headers = {'Content-Length': str(len(body) if size is None else size)}
        handler.rfile = io.BytesIO(body)
        handler.connection = type('Connection', (), {'settimeout': lambda *_: None})()
        handler.send_json = lambda status, payload: setattr(handler, 'result', (status, payload))
        return handler

    def test_health_does_not_call_model(self):
        handler = self.handler('/health')
        with patch.object(adapter, 'infer', side_effect=AssertionError('No model probe')):
            handler.do_GET()
        self.assertEqual(handler.result[0], 200)

    def test_invalid_and_oversize_body_rejected_before_model(self):
        for body, size in [(b'bad json', None), (b'{}', 65537), (b'{}', -1), (b'[]', None)]:
            handler = self.handler('/api/validation/discovery', body, size)
            with patch.object(adapter, 'infer', side_effect=AssertionError('No model probe')):
                handler.do_POST()
            self.assertEqual(handler.result[0], 400)

    def test_provider_failure_returns_fallback(self):
        handler = self.handler('/api/validation/discovery', json.dumps({'kind': 'idea', 'brief': 'Salons booking'}).encode())
        with patch.object(adapter, 'infer', side_effect=TimeoutError()):
            handler.do_POST()
        self.assertEqual(handler.result[0], 200)
        self.assertEqual(handler.result[1]['mode'], 'fallback')

    def test_literal_env_allowlist_and_environment_precedence(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / 'backend'
            base.mkdir()
            (base.parent / '.env').write_text('LLM_MODEL_NAME="literal-model"\nLLM_API_KEY=secret\nOTHER=ignored\nLLM_BASE_URL=$(never-execute)\n')
            with patch.object(adapter, 'BASE', base), patch.dict(adapter.os.environ, {'LLM_MODEL_NAME': 'override'}, clear=True):
                values = adapter.llm_settings()
            self.assertEqual(values['LLM_MODEL_NAME'], 'override')
            self.assertEqual(values['LLM_BASE_URL'], '$(never-execute)')
            self.assertNotIn('OTHER', values)


if __name__ == '__main__':
    unittest.main()
