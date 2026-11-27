// "← Your brief" on a completed results page restores THAT run's brief and options (from its immutable config),
// does not open or overwrite an unrelated draft, and the original run stays viewable. Requests are intercepted.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const dir = 'visual-qa/claude-review/native-results';
const result = JSON.parse(fs.readFileSync(`${dir}/expansion-result.json`)).result;
const config = JSON.parse(fs.readFileSync(`${dir}/expansion-job.json`)).config;
const id = 'a'.repeat(32);
const unrelated = { id: 'unrelated-draft', lab: 'expansion', brief: 'UNRELATED: furniture export to Kenya', values: { product: 'Furniture' }, origins: {}, links: '', files: [], targetMarkets: 'Kenya', publicResearch: false, publicQuery: '' };
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.route(`**/api/validation/experiments/${id}**`, r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'completed', stage: 'Complete', progress: 100, config, result }) }));
await p.goto('http://localhost:3001/labs'); await p.evaluate(d => { localStorage.setItem('mirofishLabBriefs', JSON.stringify([d])); sessionStorage.setItem('mirofishLabSession:expansion', JSON.stringify(d)); }, unrelated);
await p.goto(`http://localhost:3001/labs/expansion/runs/${id}`, { waitUntil: 'networkidle' });
await p.getByRole('button', { name: /your brief/i }).click();
await p.waitForURL(/\/labs\/expansion(\?|$)/, { timeout: 5000 });
await p.waitForTimeout(600);
const brief = await p.evaluate(() => [...document.querySelectorAll('input,textarea')].map(e => e.value).join(' | ') + ' || ' + document.body.innerText);
const drafts = await p.evaluate(() => JSON.parse(localStorage.getItem('mirofishLabBriefs') || '[]').map(d => ({ id: d.id, brief: (d.brief || '').slice(0, 40) })));
await p.screenshot({ path: 'visual-qa/claude-review/revision-restore.png' });
console.log('URL', p.url()); console.log('SHOWN', brief.slice(0, 400).replace(/\n/g, ' '));
assert.ok(brief.includes('Bookkeeping service') && brief.includes('Ghana'), 'run brief restored');
assert.ok(!brief.includes('UNRELATED'), 'unrelated draft not opened');
assert.ok(drafts.some(d => d.id === 'unrelated-draft' && d.brief.startsWith('UNRELATED')), 'unrelated draft preserved');
// original run still viewable
await p.goto(`http://localhost:3001/labs/expansion/runs/${id}`, { waitUntil: 'networkidle' });
assert.ok((await p.evaluate(() => document.body.innerText)).includes(result.ranking[0].name.split(' · ')[1] || result.ranking[0].name), 'original result still shown');
assert.equal(errs.length, 0, errs[0]);
console.log('PASS', JSON.stringify({ restored: config.brief.slice(0, 50), drafts }));
await b.close();
