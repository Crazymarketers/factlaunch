"""Subprocess boundary for genuine TinyTroupe jobs; no dependencies added to API."""
import json,os,queue,signal,subprocess,threading,time
from pathlib import Path

def run(config,assets,update,cancelled):
    root=Path(__file__).resolve().parent.parent
    python=root/'engines/tinytroupe/.venv/bin/python'
    if not python.is_file():raise ValueError('TinyTroupe is not installed in the development environment.')
    folder=assets[0][1].parent
    job=folder/'ad-job.json'
    job.write_text(json.dumps({'config':config,'assets':[{'name':name,'path':str(path)} for name,path in assets]}))
    # A process-local config avoids external embeddings and cross-run caches.
    # Native TinyTroupe on the local model: 16k-context tag (TinyTroupe prompts exceed Ollama's 4k default), no cache,
    # no external embeddings, images described once then perceived as text (see ENGINE notes in CLAUDE-IMPLEMENTATION-REPORT.md).
    (folder/'config.ini').write_text('[OpenAI]\nAPI_TYPE=ollama\nMODEL=simlab-qwen2.5:3b-16k\nBASE_URL=http://127.0.0.1:11434/v1\nMAX_COMPLETION_TOKENS=900\nTEMPERATURE=0.6\nTIMEOUT=300\nMAX_ATTEMPTS=2\nCACHE_API_CALLS=False\n'
        '[Simulation]\nPARALLEL_AGENT_ACTIONS=False\nPARALLEL_AGENT_GENERATION=False\n'
        '[Cognition]\nENABLE_MEMORY_CONSOLIDATION=False\nENABLE_CONTINUOUS_CONTEXTUAL_SEMANTIC_MEMORY_RETRIEVAL=False\nMAX_IMAGE_STIMULI_TO_RECALL=0\n'
        '[ActionGenerator]\nMAX_ATTEMPTS=2\nENABLE_QUALITY_CHECKS=False\n[Logging]\nLOGLEVEL=ERROR\nLOGLEVEL_CONSOLE=ERROR\nLOGLEVEL_FILE=NONE\n')
    env_extra={'OPENAI_API_KEY':'ollama'}
    env={**os.environ,'PYTHONUNBUFFERED':'1','TOKENIZERS_PARALLELISM':'false','HF_HUB_OFFLINE':'1',**env_extra}
    proc=subprocess.Popen([str(python),str(Path(__file__).with_name('run_ad_lab.py')),str(job)],cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',start_new_session=True)
    events=queue.Queue()
    def consume():
        try:
            for line in proc.stdout:
                if line.startswith('MIROFISH_EVENT '):events.put(line)
        finally:events.put(None)
    threading.Thread(target=consume,daemon=True).start()
    deadline=time.monotonic()+7200
    result=None
    try:
        while True:
            if cancelled():raise InterruptedError('Ad comparison cancelled. Your brief is preserved.')
            if time.monotonic()>deadline:raise ValueError('Ad comparison exceeded its two-hour limit. Try fewer or shorter creatives.')
            try:line=events.get(timeout=.3)
            except queue.Empty:continue
            if line is None:break
            if not line.startswith('MIROFISH_EVENT '):continue
            value=json.loads(line[len('MIROFISH_EVENT '):])
            if value.get('type')=='progress':update(value['stage'],value['progress'])
            elif value.get('type')=='result':result=value['result']
            elif value.get('type')=='error':raise ValueError(value['error'])
        if proc.wait(timeout=5)!=0 or result is None:raise ValueError('TinyTroupe could not complete this comparison. Retry or use fewer creatives.')
        return result
    finally:
        if proc.poll() is None:
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                proc.wait(timeout=5)
        proc.stdout.close()
