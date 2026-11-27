// Independent review capture: every main route × 4 widths. Read-only toward production:
// any non-GET request to :5001 is aborted and recorded.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const BASE = process.env.BASE || 'http://localhost:3001';
const OUT = path.resolve(process.argv[2] || 'visual-qa/claude-review/baseline');
const WIDTHS = [320, 390, 768, 1440];
const ROUTES = (process.env.ROUTES || '/,/labs,/labs/ad,/labs/idea,/labs/market,/labs/expansion,/validation/legacy,/validation/workspace,/validation/research,/diagnostics,/classic').split(',');
fs.mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch();
const report = [];
for (const route of ROUTES) {
  for (const width of WIDTHS) {
    const ctx = await browser.newContext({ viewport: { width, height: width < 768 ? 844 : 900 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    const errors = [], failed = [], blocked = [];
    page.on('pageerror', e => errors.push(String(e).slice(0, 300)));
    page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text().slice(0, 300)); });
    page.on('requestfailed', r => failed.push(`${r.method()} ${r.url()} ${r.failure()?.errorText}`));
    await page.route(/localhost:5001|127\.0\.0\.1:5001/, r => {
      if (r.request().method() === 'GET') return r.continue();
      blocked.push(`${r.request().method()} ${r.request().url()}`); return r.abort();
    });
    const t0 = Date.now();
    let status = null;
    try {
      const resp = await page.goto(BASE + route, { waitUntil: 'networkidle', timeout: 30000 });
      status = resp?.status();
    } catch (e) { errors.push('goto: ' + String(e).slice(0, 200)); }
    const loadMs = Date.now() - t0;
    await page.waitForTimeout(600);
    const metrics = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth,
      title: document.title, h1: document.querySelector('h1')?.innerText?.slice(0, 120) || null,
      unlabeled: [...document.querySelectorAll('input,select,textarea')].filter(el => el.type !== 'hidden' && !el.labels?.length && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby') && !el.getAttribute('title')).length,
      imgsNoAlt: [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length,
      distortedImgs: [...document.querySelectorAll('img')].filter(i => i.naturalWidth && i.clientWidth && Math.abs((i.naturalWidth / i.naturalHeight) - (i.clientWidth / i.clientHeight)) > 0.05 && getComputedStyle(i).objectFit === 'fill').map(i => i.src.split('/').pop()).slice(0, 5),
    }));
    const file = `${route.replace(/\//g, '_') || '_root'}_${width}.png`;
    await page.screenshot({ path: path.join(OUT, file), fullPage: true });
    report.push({ route, width, status, loadMs, overflowX: metrics.scrollWidth > metrics.clientWidth + 1, ...metrics, errors, failed, blocked, file });
    await ctx.close();
  }
}
await browser.close();
fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
const bad = report.filter(r => r.errors.length || r.failed.length || r.overflowX || r.blocked.length || r.distortedImgs.length);
console.log(`captured ${report.length}; issues on ${bad.length}`);
for (const r of bad) console.log(r.route, r.width, { overflowX: r.overflowX, errors: r.errors.slice(0, 2), failed: r.failed.slice(0, 2), blocked: r.blocked, distorted: r.distortedImgs });
console.log('load ms (1440):', report.filter(r => r.width === 1440).map(r => `${r.route}=${r.loadMs}`).join(' '));
console.log('unlabeled controls (1440):', report.filter(r => r.width === 1440 && r.unlabeled).map(r => `${r.route}=${r.unlabeled}`).join(' '));
