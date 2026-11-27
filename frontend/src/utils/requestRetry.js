// Retry only operations known to be safe to repeat. Never infer that a failed
// mutation did not execute: its response may have been lost after committing.
export async function requestWithRetry(requestFn,maxRetries=3,delay=1000){
  const attempts=Number.isFinite(maxRetries)?Math.max(1,Math.min(5,Math.floor(maxRetries))):3
  const pause=Number.isFinite(delay)?Math.max(0,Math.min(30000,delay)):1000
  for(let i=0;i<attempts;i++){
    try{return await requestFn()}
    catch(error){
      const method=String(error?.config?.method||'').toUpperCase(),status=error?.response?.status
      const cancelled=error?.name==='AbortError'||error?.code==='ERR_CANCELED'||error?.__CANCEL__
      const safe=['GET','HEAD','OPTIONS'].includes(method)
      const transient=!status||status===408||status===429||status>=500
      if(cancelled||!safe||!transient||i===attempts-1)throw error
      await new Promise(resolve=>setTimeout(resolve,Math.min(30000,pause*2**i)))
    }
  }
}
