// Web Speech returns a cumulative result list, not just the new sentence.
export function readSpeechResults(results) {
  const final = [], interim = []
  let uncertain = false
  for (let i=0; i<results.length; i++) {
    const result=results[i], text=result[0]?.transcript?.trim()
    if(!text) continue
    ;(result.isFinal ? final : interim).push(text)
    const confidence=result[0]?.confidence
    if(result.isFinal && confidence>0 && confidence<0.65) uncertain=true
  }
  return {final:final.join(' '), interim:interim.join(' '), uncertain}
}
export function joinTranscript(...parts) {
  return parts.map(x => String(x || '').trim()).filter(Boolean).join(' ')
}
export function createDictation({Recognition,language,initialText,onChange,onState,onError}) {
  const recognition=new Recognition()
  recognition.lang=language
  recognition.continuous=true
  recognition.interimResults=true
  recognition.maxAlternatives=3
  let active=true, finishing=false, latest={final:'',interim:'',uncertain:false}
  // Browsers end continuous recognition by themselves after a pause or ~60 s. Unless the user pressed Stop,
  // resume (bounded) and carry the captured text forward as the new base so nothing is lost or repeated.
  let base=initialText, restarts=0
  const startedAt=Date.now(), MAX_RESTARTS=20, MAX_MS=10*60*1000
  let resolveStop, stopTimer
  const stopped=new Promise(resolve=>{resolveStop=resolve})
  function end() {
    if(!active) return
    active=false; clearTimeout(stopTimer)
    onState({listening:false,finishing:false,interim:latest.interim,uncertain:latest.uncertain})
    resolveStop()
  }
  recognition.onresult=event=>{
    if(!active) return
    latest=readSpeechResults(event.results)
    // Rebuild from the session's starting text; never append cumulative results.
    onChange(joinTranscript(base,latest.final,latest.interim))
    onState({listening:true,finishing,interim:latest.interim,uncertain:latest.uncertain})
  }
  recognition.onend=()=>{
    if(active && !finishing && restarts<MAX_RESTARTS && Date.now()-startedAt<MAX_MS) {
      base=joinTranscript(base,latest.final,latest.interim)
      latest={final:'',interim:'',uncertain:latest.uncertain}
      restarts++
      try { recognition.start(); return } catch { /* fall through to a normal end */ }
    }
    end()
  }
  recognition.onerror=event=>{
    if(!active) return
    // A silence timeout is not a failure: onend follows and recognition resumes.
    if(event.error==='no-speech' && !finishing) return
    onError(event.error)
    restarts=MAX_RESTARTS
    end()
  }
  try {
    recognition.start()
    onState({listening:true,finishing:false,interim:'',uncertain:false})
  } catch(e) {onError(e.name || 'start-failed');end()}
  return {
    stop() {
      if(active && !finishing) {
        finishing=true
        onState({listening:true,finishing:true,interim:latest.interim,uncertain:latest.uncertain})
        // stop() allows the recognizer to deliver the final correction before onend.
        stopTimer=setTimeout(()=>{recognition.abort();end()},2500)
        try {recognition.stop()} catch {end()}
      }
      return stopped
    },
    abort() {
      if(!active) return
      recognition.onresult=null; recognition.onerror=null; recognition.onend=null
      try {recognition.abort()} catch { /* Some engines already ended. */ }
      end()
    }
  }
}
