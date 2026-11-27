"""Simulated clock starts when agents are active (short runs used to fall at 00:00 with no active agent)."""
import importlib.util, os, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]


def load(name):
    src = (ROOT / 'scripts' / name).read_text()
    start = src.index('def _clock_start_minutes'); end = src.index('\n\n', src.index('return start * 60'))
    ns = {}; exec(src[start:end], ns); return ns['_clock_start_minutes']


def test_all_scripts_start_at_first_active_hour():
    cfg = {'time_config': {}, 'agent_configs': [{'active_hours': [19, 20]}, {'active_hours': [9, 10, 11]}]}
    for name in ('run_reddit_simulation.py', 'run_twitter_simulation.py', 'run_parallel_simulation.py'):
        fn = load(name)
        assert fn(cfg) == 9 * 60, name
        assert fn({'time_config': {'start_hour': 14}, 'agent_configs': cfg['agent_configs']}) == 14 * 60
        assert fn({}) == 8 * 60


def test_scripts_use_the_clock_helper():
    for name in ('run_reddit_simulation.py', 'run_twitter_simulation.py', 'run_parallel_simulation.py'):
        src = (ROOT / 'scripts' / name).read_text()
        assert 'simulated_minutes = round_num * minutes_per_round' not in src
