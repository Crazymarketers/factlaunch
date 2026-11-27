import { chromium } from 'playwright';
const b = await chromium.launch(); const p = await b.newPage();
p.on('response', r => { if (r.status() >= 400) console.log(r.status(), r.request().method(), r.url()); });
for (const u of ['/', '/diagnostics']) { await p.goto('http://localhost:3001' + u, { waitUntil: 'networkidle' }); await p.waitForTimeout(800); }
await b.close();
