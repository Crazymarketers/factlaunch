// Regression: lab participant count is honoured in the submitted config, persisted with the draft,
// validated (1–15), and a double click submits exactly once. All /api/validation/experiments POSTs are intercepted.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const BASE = process.env.BASE || 'http://localhost:3001';
const draft = { id: 'claude-count-test', lab: 'idea', participantCount: 4, scenarioLines: 'Current offer\nSame offer with a short trial', targetMarkets: '',
  publicResearch: false, publicQuery: '', brief: 'Bookkeeping app for Lagos market traders at NGN 5000 monthly.',
  values: { product: 'Bookkeeping app', problem: 'Lost paper records', audience: 'Market traders', market: 'Nigeria', revenue: 'Monthly subscription', pricing: 'NGN 5000 monthly', goal: 'Choose an offer people would buy' },
  origins: {}, links: '', files: [] };
const browser = await chromium.launch();
const results = {};
for (const width of [390, 1440]) {
  const page = await (await browser.newContext({ viewport: { width, height: 900 } })).newPage();
  const posts = [];
  await page.route('**/api/validation/experiments', async r => {
    if (r.request().method() !== 'POST') return r.continue();
    const body = r.request().postData() || '';
    const m = body.match(/name="config"\r\n\r\n([\s\S]*?)\r\n--/);
    posts.push(JSON.parse(m[1]));
    await new Promise(res => setTimeout(res, 400)); // slow response so a second click would race
    return r.fulfill({ status: 202, contentType: 'application/json', body: JSON.stringify({ id: 'f'.repeat(32) }) });
  });
  await page.route('**/api/validation/experiments/' + 'f'.repeat(32) + '*', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'running', stage: 'Queued', progress: 1, config: posts[0] || {} }) }));
  await page.goto(BASE + '/labs/idea');
  await page.evaluate(d => localStorage.setItem('mirofishLabBriefs', JSON.stringify([d])), draft);
  await page.goto(BASE + '/labs/idea?draft=' + draft.id, { waitUntil: 'networkidle' });
  // advance to the review step
  for (let i = 0; i < 6 && !(await page.locator('#lab-participant-count').count()); i++) {
    const next = page.getByRole('button', { name: /continue|review|next|→/i }).first();
    if (!(await next.count())) break;
    await next.click(); await page.waitForTimeout(300);
  }
  const input = page.locator('#lab-participant-count');
  assert.equal(await input.count(), 1, 'participant count control visible on review step');
  // invalid value is rejected with a message, nothing submitted
  await input.fill('0');
  await page.getByRole('button', { name: /run|start|simulat/i }).last().click();
  await page.waitForTimeout(300);
  assert.equal(posts.length, 0, 'no submission for invalid count');
  assert.ok(await page.getByText('Choose between 1 and 15 synthetic participants.').count(), 'validation message shown');
  // valid value; double click
  await input.fill('7');
  const run = page.getByRole('button', { name: /run|start|simulat/i }).last();
  await run.dblclick();
  await page.waitForURL(/\/labs\/idea\/runs\//, { timeout: 5000 }).catch(() => {});
  assert.equal(posts.length, 1, 'double click submits exactly once');
  assert.equal(posts[0].count, 7, 'submitted config honours participant count');
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem('mirofishLabBriefs'))[0].participantCount);
  assert.equal(saved, 7, 'count persisted with the saved draft');
  await page.screenshot({ path: `visual-qa/claude-review/participant-count-${width}.png`, fullPage: false });
  results[width] = { submitted_count: posts[0].count, submissions: posts.length, saved };
}
await browser.close();
console.log('PASS', JSON.stringify(results));
