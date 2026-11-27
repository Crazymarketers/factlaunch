// Classic /simulation/:id/start — progress shown while running, Stop button visible, exactly one stop request,
// stopped state reached. All /api calls are intercepted (no backend involved).
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const SID = 'sim_uitest000001';
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e)));
let stops = 0, starts = 0, round = 0;
const ok = d => ({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, data: d }) });
await p.route(u => new URL(u).pathname.startsWith('/api/'), r => {
  const u = new URL(r.request().url()); const path = u.pathname; const m = r.request().method();
  if (path === '/api/simulation/start' && m === 'POST') { starts++; return r.fulfill(ok({ simulation_id: SID, runner_status: 'running', process_pid: 1 })); }
  if (path === '/api/simulation/stop' && m === 'POST') { stops++; return r.fulfill(ok({ simulation_id: SID, runner_status: 'stopped' })); }
  if (path.endsWith('/run-status')) { round = Math.min(round + 1, 5); return r.fulfill(ok({ simulation_id: SID, runner_status: 'running', current_round: round, total_rounds: 10, progress_percent: round * 10, reddit_current_round: round, reddit_actions_count: round * 2, twitter_actions_count: 0, reddit_running: true, twitter_running: false })); }
  if (path.endsWith('/run-status/detail')) return r.fulfill(ok({ all_actions: [], twitter_actions: [], reddit_actions: [] }));
  if (path === `/api/simulation/${SID}`) return r.fulfill(ok({ simulation_id: SID, project_id: 'proj_ui', graph_id: 'g', status: 'ready', enable_reddit: true, enable_twitter: false }));
  if (path.includes('/config')) return r.fulfill(ok({ time_config: { total_simulation_hours: 10, minutes_per_round: 60 }, agent_configs: [] }));
  if (path.includes('/api/graph/project/')) return r.fulfill(ok({ project_id: 'proj_ui', graph_id: 'g', name: 'UI test' }));
  if (path.includes('/api/graph/data/')) return r.fulfill(ok({ nodes: [], edges: [] }));
  if (path.includes('env-status')) return r.fulfill(ok({ env_alive: false }));
  return r.fulfill(ok({}));
});
await p.goto(`http://localhost:3001/simulation/${SID}/start?maxRounds=10`, { waitUntil: 'domcontentloaded' });
const stop = p.getByRole('button', { name: /stop simulation/i });
await stop.waitFor({ timeout: 15000 });
await p.waitForTimeout(4500); // a couple of status polls
const progressText = await p.evaluate(() => document.body.innerText);
await p.screenshot({ path: 'visual-qa/claude-review/classic-stop-running.png' });
await stop.click();
await stop.click({ timeout: 1000 }).catch(() => {}); // second click must not send another stop (button hides/disables)
await p.waitForTimeout(1200);
const after = await p.evaluate(() => document.body.innerText);
await p.screenshot({ path: 'visual-qa/claude-review/classic-stop-stopped.png' });
assert.ok(starts >= 1, 'simulation start requested');
assert.ok(/\b[1-5]\s*\/\s*10\b|Round|round/.test(progressText), 'progress visible while running');
assert.equal(stops, 1, 'exactly one stop request');
assert.ok(/Simulation stopped/.test(after), 'stopped state shown in log');
assert.equal(await p.getByRole('button', { name: /stop simulation/i }).count(), 0, 'stop button gone after stopping');
assert.ok(await p.getByRole('button', { name: /start generating report/i }).isEnabled(), 'report generation enabled after stop');
assert.equal(errs.length, 0, errs[0]);
console.log('PASS', JSON.stringify({ starts, stops }));
await b.close();
