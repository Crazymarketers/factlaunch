"""Live classic-workflow check against the ISOLATED dev backend only (default http://127.0.0.1:5021).

Stages: ontology/upload → graph build → simulation create → prepare (profiles) → start (bounded rounds) →
run status/actions → report generate → report chat (interaction). Optionally exercises stop/cancel.
Refuses to run against port 5001 (production). Stdlib only. Writes a JSON record next to this file.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:5021').rstrip('/')
if BASE.endswith(':5001'):
    sys.exit('Refusing to run against production (:5001).')
OUT = Path(__file__).with_name('live-check-result.json')
LOG = {'base': BASE, 'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'stages': []}


def call(method, path, body=None, files=None, timeout=900):
    if files:
        boundary = '----simlabboundary'
        parts = []
        for k, v in (body or {}).items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for name, (fname, data, ctype) in files.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{fname}"\r\nContent-Type: {ctype}\r\n\r\n'.encode() + data + b'\r\n')
        data = b''.join(parts) + f'--{boundary}--\r\n'.encode()
        headers = {'Content-Type': f'multipart/form-data; boundary={boundary}'}
    else:
        data = json.dumps(body).encode() if body is not None else None
        headers = {'Content-Type': 'application/json'}
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = json.loads(r.read())
    except urllib.error.HTTPError as e:  # surface the server's error message, not just the status
        raise RuntimeError(f'{path}: HTTP {e.code}: {e.read()[:400].decode(errors="replace")}') from None
    if payload.get('success') is False:
        raise RuntimeError(f'{path}: {payload.get("error")}')
    return payload.get('data', payload)


def stage(name, fn):
    t0 = time.time()
    rec = {'stage': name}
    try:
        rec['result'] = fn()
        rec['ok'] = True
    except Exception as e:  # recorded, never hidden
        rec['ok'] = False
        rec['error'] = f'{type(e).__name__}: {str(e)[:400]}'
    rec['seconds'] = round(time.time() - t0, 1)
    LOG['stages'].append(rec)
    OUT.write_text(json.dumps(LOG, indent=1, default=str))
    print(f"[{rec['seconds']:7.1f}s] {name}: {'OK' if rec['ok'] else 'FAILED ' + rec['error']}", flush=True)
    if not rec['ok']:
        sys.exit(1)
    return rec['result']


def poll(fn, done, label, interval=5, timeout=5400):
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = fn()
        if done(s):
            return s
        if str(s.get('status', '')).lower() in ('failed', 'error'):
            raise RuntimeError(f'{label} failed: {s.get("error") or s.get("message")}')
        time.sleep(interval)
    raise TimeoutError(label)


SEED = ('# Kano solar cooperative briefing\n\nA solar cooperative in Kano, Nigeria plans to sell pay-as-you-go home solar kits to market '
        'traders. Amina Bello, a fabric trader, wants reliable evening light. Musa Danladi, the cooperative treasurer, worries '
        'about repayment risk. The Kano Traders Association can endorse or oppose the scheme. A competitor, BrightGrid, sells '
        'cheaper kits without maintenance. The state electricity distributor has frequent outages.\n')
REQUIREMENT = 'Predict how traders, the cooperative and the traders association react over the first weeks after the solar kit launch.'

proj = stage('1 ontology + upload', lambda: call('POST', '/api/graph/ontology/generate',
             {'simulation_requirement': REQUIREMENT, 'project_name': 'Classic live check (dev)'},
             files={'files': ('briefing.md', SEED.encode(), 'text/markdown')}))
pid = proj['project_id']
LOG['project_id'] = pid
build = stage('2 graph build start', lambda: call('POST', '/api/graph/build', {'project_id': pid}))
stage('2 graph build complete', lambda: poll(lambda: call('GET', f"/api/graph/task/{build['task_id']}"),
                                             lambda s: str(s.get('status')).lower() in ('completed', 'success'), 'graph build'))
graph_id = stage('2 graph data', lambda: (lambda p: p.get('graph_id'))(call('GET', f'/api/graph/project/{pid}')))
stage('2 graph contents', lambda: (lambda g: {'nodes': len(g.get('nodes', [])), 'edges': len(g.get('edges', []))})(call('GET', f'/api/graph/data/{graph_id}')))
sim = stage('3 simulation create', lambda: call('POST', '/api/simulation/create', {'project_id': pid, 'graph_id': graph_id, 'enable_twitter': False, 'enable_reddit': True}))
sid = sim['simulation_id']
LOG['simulation_id'] = sid
prep = stage('3 prepare start', lambda: call('POST', '/api/simulation/prepare', {'simulation_id': sid, 'parallel_profile_count': 2}))
stage('3 prepare complete', lambda: poll(lambda: call('POST', '/api/simulation/prepare/status', {'simulation_id': sid, 'task_id': prep.get('task_id')}),
                                         lambda s: str(s.get('status')).lower() in ('ready', 'completed') or s.get('already_prepared'), 'prepare', 10))
stage('3 profiles', lambda: (lambda p: {'count': len(p.get('profiles', p) if isinstance(p, dict) else p)})(call('GET', f'/api/simulation/{sid}/profiles?platform=reddit')))
stage('4 simulation start', lambda: call('POST', '/api/simulation/start', {'simulation_id': sid, 'platform': 'parallel', 'max_rounds': 2, 'force': True}))  # platform as the classic UI (Step3Simulation.vue)
stage('4 simulation complete', lambda: poll(lambda: call('GET', f'/api/simulation/{sid}/run-status'),
                                            lambda s: str(s.get('runner_status')).lower() in ('completed', 'stopped'), 'simulation', 10))
stage('4 actions recorded', lambda: (lambda a: {'actions': len(a.get('actions', []))})(call('GET', f'/api/simulation/{sid}/actions?limit=200')))
rep = stage('5 report start', lambda: call('POST', '/api/report/generate', {'simulation_id': sid}))
done = stage('5 report complete', lambda: poll(lambda: call('POST', '/api/report/generate/status', {'simulation_id': sid, 'task_id': rep.get('task_id')}),
                                              lambda s: str(s.get('status')).lower() == 'completed', 'report', 15, 7200))
rid = done.get('report_id') or rep.get('report_id')
LOG['report_id'] = rid
stage('5 report contents', lambda: (lambda r: {'chars': len(str(r.get('markdown_content') or r.get('content') or ''))})(call('GET', f'/api/report/{rid}')))
stage('6 interaction (report chat)', lambda: (lambda r: {'answer_chars': len(str(r))})(call('POST', '/api/report/chat', {'simulation_id': sid, 'report_id': rid,
      'message': 'Which stakeholder is most opposed and why?', 'chat_history': []}, timeout=900)))
LOG['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
OUT.write_text(json.dumps(LOG, indent=1, default=str))
print('CLASSIC LIVE CHECK COMPLETE', json.dumps({k: LOG.get(k) for k in ('project_id', 'simulation_id', 'report_id')}))
