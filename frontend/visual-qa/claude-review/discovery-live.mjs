// LIVE adaptive-clarification check (real /api/validation/labs/discovery on :5003, local model). No simulation is started.
import { chromium } from 'playwright';
import fs from 'node:fs';
const BRIEF = 'I run a bookkeeping app for market traders in Lagos, Nigeria. It replaces paper ledgers and costs NGN 5,000 per month. I want to know which offer traders would actually pay for.';
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
const calls = [];
p.on('response', async r => { if (r.url().includes('/labs/discovery')) { try { calls.push({ status: r.status(), body: await r.json(), req: JSON.parse(r.request().postData() || '{}') }); } catch {} } });
await p.goto('http://localhost:3001/labs/idea?fresh=' + Date.now(), { waitUntil: 'networkidle' });
await p.fill('#lab-brief', BRIEF);
const t0 = Date.now();
await p.getByRole('button', { name: /build my brief/i }).click();
await p.waitForResponse(r => r.url().includes('/labs/discovery'), { timeout: 180000 });
await p.waitForTimeout(1500);
const ms = Date.now() - t0;
const first = calls[0]?.body || {};
const fields = await p.evaluate(() => [...document.querySelectorAll('input,textarea')].filter(e => e.id && e.id !== 'lab-brief').map(e => ({ id: e.id, value: e.value })).filter(x => x.value));
const questions = await p.evaluate(() => [...document.querySelectorAll('label')].map(l => l.innerText.trim()).filter(t => t.endsWith('?')));
await p.screenshot({ path: 'visual-qa/claude-review/discovery-live-1440.png', fullPage: true });
const asked = JSON.stringify(first).toLowerCase();
const report = { latency_ms: ms, http: calls[0]?.status, response_keys: Object.keys(first), questions_shown: questions.slice(0, 6), populated_fields: fields.slice(0, 12),
  checks: {
    market_preserved: JSON.stringify(fields).includes('Nigeria') || JSON.stringify(first).includes('Nigeria'),
    price_preserved: JSON.stringify(fields).includes('5,000') || JSON.stringify(fields).includes('5000') || JSON.stringify(first).includes('5,000') || JSON.stringify(first).includes('5000'),
    at_most_two_questions: questions.length <= 2,
  } };
fs.writeFileSync('visual-qa/claude-review/discovery-live.json', JSON.stringify({ report, raw: calls }, null, 1));
console.log(JSON.stringify(report, null, 1));
await b.close();
