import { chromium } from 'playwright';
const b = await chromium.launch(); const p = await b.newPage(); const hits = [];
p.on('request', r => { if (/:(5001)\b/.test(r.url())) hits.push(r.method() + ' ' + r.url()); });
for (const u of ['/classic', '/process/proj_160fa9872899']) { await p.goto('http://localhost:3001' + u, { waitUntil: 'networkidle' }); await p.waitForTimeout(1500); }
console.log('requests to :5001 =', hits.length, hits.slice(0, 3)); await b.close();
