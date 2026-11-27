import axios from 'axios'
const endpoint='/api/validation/diagnostics/events'
const queueKey='mirofishDiagnosticQueue',sessionKey='mirofishDiagnosticSession'

export function scrub(value,limit=1000){
  return String(value||'').replace(/https?:\/\/[^\s<>"']+/g,value=>{try{const u=new URL(value);return u.origin+u.pathname}catch{return '[url]'}})
    .replace(/(bearer\s+)[^\s,;]+/gi,'$1[redacted]')
    .replace(/((?:api[_-]?key|password|secret|access[_-]?token|authorization)["']?\s*[:=]\s*)(?:"[^"]*"|'[^']*')/gi,'$1[redacted]')
    .replace(/((?:api[_-]?key|password|secret|access[_-]?token|authorization)\s*[=:]\s*)[^\s,;]+/gi,'$1[redacted]')
    .replace(/\bsk-[A-Za-z0-9_-]+/g,'[redacted-key]').replace(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/g,'[redacted-email]')
    .replace(/[A-Za-z0-9+/=_-]{100,}/g,'[long-value]').slice(0,limit)
}
function path(value){try{return new URL(value,location.origin).pathname.slice(0,250)}catch{return ''}}
export function installErrorLogging(app,router){
  if(!import.meta.env.DEV||!['localhost','127.0.0.1'].includes(location.hostname)||window.__mirofishDiagnostics)return
  window.__mirofishDiagnostics=true
  const originalFetch=window.fetch.bind(window),originalConsole=console.error.bind(console)
  let verification=false
  try{verification=sessionStorage.getItem('mirofishDiagnosticVerification')==='1'}catch{}
  let session=crypto.randomUUID(),queue=[],timer,busy=false,delay=1000
  try{session=sessionStorage.getItem(sessionKey)||session;sessionStorage.setItem(sessionKey,session);const saved=JSON.parse(sessionStorage.getItem(queueKey)||'[]');if(Array.isArray(saved))queue=saved.filter(x=>x&&typeof x.message==='string').slice(-50).map(e=>({...e,client_id:e.client_id||crypto.randomUUID()}))}catch{}
  const seen=new Map()
  function save(){try{sessionStorage.setItem(queueKey,JSON.stringify(queue))}catch{}}
  function schedule(){if(!timer&&queue.length)timer=setTimeout(()=>{timer=null;flush()},delay)}
  function report(kind,message,fields={}){
    try{
      const event={kind,message:scrub(message),client_id:crypto.randomUUID(),verification,session,occurred_at:new Date().toISOString(),page:path(location.href),...fields}
      if(event.stack)event.stack=scrub(event.stack,1800)
      const key=kind+'|'+event.message+'|'+(event.endpoint||''),now=Date.now()
      if(now-(seen.get(key)||0)<10000)return
      seen.set(key,now);if(seen.size>200)seen.delete(seen.keys().next().value)
      queue.push(event);queue=queue.slice(-50);save();schedule()
    }catch{/* Diagnostics must not interrupt the application. */}
  }
  async function flush(){
    if(busy||!queue.length)return
    busy=true;const batch=queue.slice(0,10),delivery=new AbortController(),timeout=setTimeout(()=>delivery.abort(),10000)
    const acknowledge=()=>{const ids=new Set(batch.map(e=>e.client_id));queue=queue.filter(e=>!ids.has(e.client_id));save()}
    try{const response=await originalFetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({events:batch}),keepalive:true,signal:delivery.signal});if([400,413].includes(response.status)){acknowledge();return}if(!response.ok)throw Error('diagnostic delivery unavailable');acknowledge();delay=1000}
    catch{delay=Math.min(30000,delay*2)}finally{clearTimeout(timeout);busy=false;schedule()}
  }
  const describe=e=>e instanceof Error?e.name+': '+e.message:typeof e==='string'?e:'Non-text rejection (payload omitted)'
  window.addEventListener('error',event=>{
    if(event.target&&event.target!==window){const src=event.target.currentSrc||event.target.src||event.target.href;if(src&&!(String(src).startsWith('blob:')||String(src).startsWith('data:')))report('resource','Failed to load '+event.target.tagName,{endpoint:path(src)});return}
    report('javascript',event.message||'JavaScript error',{stack:event.error?.stack||'',endpoint:path(event.filename||'')})
  },true)
  window.addEventListener('unhandledrejection',event=>{if(event.reason?.name!=='AbortError')report('promise',describe(event.reason),{stack:event.reason?.stack||''})})
  const previous=app.config.errorHandler
  app.config.errorHandler=(error,instance,info)=>{report('vue',describe(error)+' · '+scrub(info,150),{stack:error?.stack||''});if(previous)previous(error,instance,info);else originalConsole('Vue error:',error)}
  router.onError(error=>report('router',describe(error),{stack:error?.stack||''}))
  console.error=(...args)=>{originalConsole(...args);report('console',args.map(x=>x instanceof Error?describe(x):typeof x==='string'?x:'[object omitted]').join(' '),{stack:args.find(x=>x instanceof Error)?.stack||''})}
  function requestDetails(input,init){const url=typeof input==='string'||input instanceof URL?String(input):input?.url;return {endpoint:path(url||''),method:String(init?.method||input?.method||'GET').slice(0,12)}}
  window.fetch=async(input,init)=>{
    const fields=requestDetails(input,init);if(fields.endpoint.startsWith('/api/validation/diagnostics'))return originalFetch(input,init)
    try{const response=await originalFetch(input,init);if(!response.ok)report('http','HTTP '+response.status,{...fields,status:response.status,request_id:response.headers.get('X-MiroFish-Error-ID')||''});return response}
    catch(error){if(error?.name!=='AbortError')report('network',describe(error),fields);throw error}
  }
  axios.interceptors.response.use(response=>response,error=>{
    if(!axios.isCancel(error)&&error.code!=='ERR_CANCELED'){
      const fields=requestDetails(error.config?.url,{method:error.config?.method||'GET'})
      if(!fields.endpoint.startsWith('/api/validation/diagnostics'))report(error.response?'http':'network',error.response?'HTTP '+error.response.status:describe(error),{...fields,status:error.response?.status,request_id:error.response?.headers?.['x-mirofish-error-id']||''})
    }
    return Promise.reject(error)
  })
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')flush()})
  window.addEventListener('online',()=>{delay=1000;flush()});schedule()
}
