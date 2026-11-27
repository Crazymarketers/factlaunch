"""Run with the classic dev env: backend/.venv-classic-dev/bin/python -m pytest backend/tests_classic -q
Needs no database: create_app tolerates Neo4j being unavailable (the endpoint under test fails before using it)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
os.environ['MIROFISH_ENV_FILE'] = os.path.join(os.path.dirname(__file__), '..', 'dev-classic', 'classic-dev.env')
from app import create_app


def test_tracebacks_stripped_and_logged(caplog):
    app = create_app()

    @app.route('/__boom')
    def boom():
        from flask import jsonify
        return jsonify({'success': False, 'error': 'kaput', 'traceback': 'Traceback (most recent call last): /secret/path.py'}), 500
    client = app.test_client()
    with caplog.at_level('ERROR'):
        r = client.get('/__boom')
    body = r.get_json()
    assert r.status_code == 500 and body == {'success': False, 'error': 'kaput'}
    assert any('secret/path.py' in rec.getMessage() for rec in caplog.records)


def test_success_untouched():
    client = create_app().test_client()
    assert client.get('/health').get_json()['status'] == 'ok'
