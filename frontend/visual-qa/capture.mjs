import { chromium } from 'playwright';
import fs from 'node:fs/promises';
const base=process.env.QA_URL||'http://localhost:3000';
const out=new URL('./actual/',import.meta.url);await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch();const results=[];
for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
 const context=await browser.newContext({viewport,deviceScaleFactor:1});const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 // Fixture responses are deliberately isolated from the live backend.
 await page.route('**/api/validation/discovery',r=>r.fulfill({json:{discovery:{},research_query:'cooperative software adoption'}}));
 await page.route('**/api/validation/stakeholders',r=>r.fulfill({json:{roles:[{role:'Cooperative treasurer',reason:'Evaluates budget'}],evidence:[],warnings:['QA fixture only']}}));
 const capture=async(name,fn)=>{try{await fn();await page.locator('h1').first().waitFor({state:'visible',timeout:15000});await page.evaluate(()=>document.fonts.ready);await page.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(i=>i.decode().catch(()=>{}))));const broken=await page.locator('img').evaluateAll(imgs=>imgs.filter(i=>!i.naturalWidth).map(i=>i.src));await page.screenshot({path:new URL(`${viewport.width}-${name}.png`,out).pathname,fullPage:true,animations:'disabled'});results.push({viewport:viewport.width,name,status:broken.length?'FAIL':'CAPTURED',broken,errors:errors.splice(0)});}catch(e){results.push({viewport:viewport.width,name,status:'FAIL',error:e.message});}};
 await capture('home',()=>page.goto(base));
 await capture('choose',()=>page.goto(base+'/validation/workspace?test=choose'));
 for(const kind of ['idea','ads']){
 await capture(kind+'-description',()=>page.goto(base+'/validation/workspace?test='+kind));
 await capture(kind+'-interview',async()=>{await page.locator('textarea').first().fill('Test cooperative software pricing and adoption.');await page.getByRole('button',{name:/Build my brief/}).click();await page.getByText(/Review living brief/).waitFor();});
 await capture(kind+'-upload',()=>page.getByRole('button',{name:/Continue/}).click());
 await capture(kind+'-research',async()=>{if(kind==='ads')await page.locator('input[type=file]').setInputFiles({name:'qa.png',mimeType:'image/png',buffer:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII=','base64')});await page.getByRole('button',{name:/Continue/}).click();});
 await capture(kind+'-participants',async()=>{await page.getByRole('button',{name:/Continue/}).click();await page.getByRole('button',{name:/Recommend stakeholders/}).click();await page.getByText('Cooperative treasurer',{exact:false}).first().waitFor();});
 await capture(kind+'-approval',()=>page.getByRole('button',{name:/Continue/}).click());
 }
 await capture('workspace',()=>page.goto(base+'/validation/workspace'));
 await context.close();
}
await browser.close();await fs.writeFile(new URL('./capture-report.json',import.meta.url),JSON.stringify(results,null,2));console.table(results.map(({viewport,name,status})=>({viewport,name,status})));if(results.some(r=>r.status==='FAIL'||r.errors?.length))process.exitCode=1;
