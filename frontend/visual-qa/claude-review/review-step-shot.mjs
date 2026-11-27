import { chromium } from 'playwright';
const draft={id:'claude-shot',lab:'idea',participantCount:6,scenarioLines:'Current offer\nSame offer with a short trial',targetMarkets:'',publicResearch:true,publicQuery:'Bookkeeping Nigeria',brief:'Bookkeeping app for Lagos market traders at NGN 5000 monthly.',values:{product:'Bookkeeping app',problem:'Lost paper records',audience:'Market traders',market:'Nigeria',revenue:'Monthly subscription',pricing:'NGN 5000 monthly',goal:'Choose an offer people would buy'},origins:{},links:'',files:[]};
const b=await chromium.launch();
for (const w of [320,390,1440]) { const p=await (await b.newContext({viewport:{width:w,height:900}})).newPage();
await p.goto('http://localhost:3001/labs/idea');await p.evaluate(d=>localStorage.setItem('mirofishLabBriefs',JSON.stringify([d])),draft);
await p.goto('http://localhost:3001/labs/idea?draft=claude-shot',{waitUntil:'networkidle'});
for(let i=0;i<6&&!(await p.locator('#lab-participant-count').count());i++){const n=p.getByRole('button',{name:/continue|review|next|→/i}).first();if(!(await n.count()))break;await n.click();await p.waitForTimeout(300)}
const el=p.locator('.lab-participants');await el.scrollIntoViewIfNeeded();
const ov=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1);
await p.screenshot({path:`visual-qa/claude-review/review-step-${w}.png`});console.log(w,'overflow',ov);}
await b.close();
