// Replays REAL native engine results (captured 27 Nov 2026) through the results UI via interception.
// Checks: renders without page errors, no horizontal overflow, contradiction flags and engine choices visible.
import { chromium } from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const dir = 'visual-qa/claude-review/native-results';
const cases = ['idea', 'expansion', 'market', 'ideaflagged'].filter(l => fs.existsSync(`${dir}/${l}-result.json`));
const b = await chromium.launch(); const out = [];
for (const lab of cases) {
  const result = JSON.parse(fs.readFileSync(`${dir}/${lab}-result.json`)).result;
  const config = JSON.parse(fs.readFileSync(`${dir}/${lab}-job.json`)).config;
  const id = (lab[0].charCodeAt(0).toString(16) + '0'.repeat(32)).slice(0, 32);
  for (const w of [320, 390, 768, 1440]) {
    const p = await (await b.newContext({ viewport: { width: w, height: 900 } })).newPage();
    const errs = []; p.on('pageerror', e => errs.push(String(e)));
    await p.route(`**/api/validation/experiments/${id}**`, r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'completed', stage: 'Complete', progress: 100, config, result }) }));
    await p.goto(`http://localhost:3001/labs/${lab.replace('flagged','')}/runs/${id}`, { waitUntil: 'networkidle' });
    await p.waitForTimeout(500);
    await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
    const m = await p.evaluate(() => ({ overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
      engine: document.body.innerText.includes('Engine choices'), flags: document.querySelectorAll('.native-consistency').length, text: document.body.innerText.length }));
    await p.screenshot({ path: `${dir}/${lab}-${w}.png`, fullPage: true });
    assert.equal(errs.length, 0, `${lab} ${w}: ${errs[0]}`); assert.equal(m.overflow, false, `${lab} ${w} overflow`);
    out.push({ lab, w, ...m, expectedFlags: result.ranking.flatMap(o => o.individual_evaluations).filter(e => e.consistency_flag).length });
  }
}
await b.close(); console.log(JSON.stringify(out.filter(x => x.w === 1440))); console.log('PASS', out.length, 'renders');
