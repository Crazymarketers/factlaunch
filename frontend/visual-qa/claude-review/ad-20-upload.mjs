// Ad Lab: 20 creatives all reach the submission with their names; a 21st is refused. POST is intercepted (no run).
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const dir = 'visual-qa/claude-review/ad20';
const files = fs.readdirSync(dir).filter(f => f.endsWith('.png')).sort().map(f => `${dir}/${f}`);
const draft = { id: 'claude-ad20', lab: 'ad', participantCount: 3, brief: 'Bookkeeping app ads for Lagos market traders.', targetMarkets: '', publicResearch: false, publicQuery: '',
  values: { product: 'Bookkeeping app', audience: 'Market traders', market: 'Nigeria', goal: 'Choose the ad that drives demo sign-ups' }, origins: {}, links: '', files: [] };
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
let posted = null;
await p.route('**/api/validation/experiments', async r => {
  if (r.request().method() !== 'POST') return r.continue();
  const body = r.request().postDataBuffer().toString('latin1');
  posted = { config: JSON.parse(body.match(/name="config"\r\n\r\n([\s\S]*?)\r\n--/)[1]), files: [...body.matchAll(/name="files"; filename="([^"]+)"/g)].map(m => m[1]) };
  return r.fulfill({ status: 202, contentType: 'application/json', body: JSON.stringify({ id: 'e'.repeat(32) }) });
});
await p.route('**/api/validation/experiments/' + 'e'.repeat(32) + '*', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'running', stage: 'Queued', progress: 1 }) }));
await p.goto('http://localhost:3001/labs/ad'); await p.evaluate(d => localStorage.setItem('mirofishLabBriefs', JSON.stringify([d])), draft);
await p.goto('http://localhost:3001/labs/ad?draft=claude-ad20', { waitUntil: 'networkidle' });
for (let i = 0; i < 5 && !(await p.locator('input[type=file]').count()); i++) { await p.getByRole('button', { name: /continue|next|materials|→/i }).first().click(); await p.waitForTimeout(300); }
const input = p.locator('input[type=file]');
await input.setInputFiles(files);            // 21 files → must be refused
await p.waitForTimeout(400);
const refused = await p.getByText('Choose up to 20 files.').count();
await input.setInputFiles(files.slice(0, 20)); // exactly 20
await p.waitForTimeout(600);
await p.getByRole('button', { name: /review brief/i }).click(); await p.waitForTimeout(400);
await p.getByRole('button', { name: /compare my ads/i }).click();
await p.waitForTimeout(1500);
await p.screenshot({ path: 'visual-qa/claude-review/ad-20-upload.png', fullPage: false });
assert.ok(refused, '21 files refused with message');
assert.ok(posted, 'submission sent');
assert.equal(posted.files.length, 20, 'all 20 files uploaded');
assert.equal(posted.config.creative_names.length, 20, '20 creative names');
assert.equal(posted.config.count, 3, 'participant count honoured');
console.log('PASS', JSON.stringify({ refused21: !!refused, files: posted.files.length, names: posted.config.creative_names.slice(0, 3), count: posted.config.count }));
await b.close();
