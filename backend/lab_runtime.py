"""Isolated native runtime dispatch for the remaining labs."""
import json,os,queue,signal,subprocess,threading,time
from pathlib import Path
ENGINES={'idea':'concordia','market':'mirofish','expansion':'agentsociety'}

def run(config,assets,folder,update,cancelled):
    base=Path(__file__).resolve().parent
    engine=ENGINES[config['lab']];python=base.parent/'engines'/engine/'.venv/bin/python'
    if not python.is_file():raise ValueError(engine+' runtime is not installed.')
    job=folder/'native-lab-job.json';job.write_text(json.dumps({'config':config,'assets':[{'name':n,'path':str(p)} for n,p in assets]},ensure_ascii=False))
    env={**os.environ,'PYTHONUNBUFFERED':'1','TOKENIZERS_PARALLELISM':'false','HF_HUB_OFFLINE':'1','MEM0_TELEMETRY':'False','ANONYMIZED_TELEMETRY':'False','LITELLM_LOCAL_MODEL_COST_MAP':'True','LLM_API_KEY':'ollama','OPENAI_API_KEY':'ollama','LLM_BASE_URL':'http://127.0.0.1:11434/v1','LLM_MODEL_NAME':'simlab-qwen2.5:3b-16k','OPENAI_API_BASE_URL':'http://127.0.0.1:11434/v1'}
    proc=subprocess.Popen([str(python),str(base/'run_native_lab.py'),str(job)],cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',start_new_session=True)
    q=queue.Queue()
    def read():
        try:
            for line in proc.stdout:
                if line.startswith('MIROFISH_EVENT '):q.put(line)
        finally:q.put(None)
    threading.Thread(target=read,daemon=True).start();deadline=time.monotonic()+7200;result=None
    try:
        while True:
            if cancelled():raise InterruptedError('Simulation cancelled. Your brief is preserved.')
            if time.monotonic()>deadline:raise ValueError('Simulation exceeded its two-hour limit. Try fewer options.')
            try:line=q.get(timeout=.3)
            except queue.Empty:continue
            if line is None:break
            if not line.startswith('MIROFISH_EVENT '):continue
            e=json.loads(line[len('MIROFISH_EVENT '):])
            if e.get('type')=='progress':update(e['stage'],e['progress'])
            elif e.get('type')=='result':result=e['result']
            elif e.get('type')=='error':raise ValueError(e['error'])
        if proc.wait(timeout=5)!=0 or result is None:raise ValueError(engine+' did not complete the simulation. No substitute result was generated.')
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
