"""Run state persistence: atomic concurrent saves; unreadable files fall back and log once."""
import json, os, sys, threading, logging
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
os.environ['MIROFISH_ENV_FILE'] = os.path.join(os.path.dirname(__file__), '..', 'dev-classic', 'classic-dev.env')
from app.services import simulation_runner as sr


def test_concurrent_saves_leave_valid_json(tmp_path, monkeypatch):
    monkeypatch.setattr(sr.SimulationRunner, 'RUN_STATE_DIR', str(tmp_path))
    state = sr.SimulationRunState(simulation_id='sim_test')
    def worker(n):
        for i in range(40):
            state.current_round = n * 1000 + i
            sr.SimulationRunner._save_run_state(state)
    threads = [threading.Thread(target=worker, args=(n,)) for n in range(8)]
    [t.start() for t in threads]; [t.join() for t in threads]
    json.loads((tmp_path / 'sim_test' / 'run_state.json').read_text())  # must parse


def test_unreadable_file_logged_once(tmp_path, monkeypatch):
    monkeypatch.setattr(sr.SimulationRunner, 'RUN_STATE_DIR', str(tmp_path))
    d = tmp_path / 'sim_bad'; d.mkdir()
    (d / 'run_state.json').write_text('{"runner_status": "idle", "x": "a\x01b')
    sr.SimulationRunner._run_states.pop('sim_bad', None)
    calls = []
    monkeypatch.setattr(sr.logger, 'error', lambda msg, *a, **k: calls.append(str(msg)))
    assert sr.SimulationRunner._load_run_state('sim_bad') is None
    assert sr.SimulationRunner._load_run_state('sim_bad') is None
    assert sum('Failed to load run state' in c for c in calls) == 1
