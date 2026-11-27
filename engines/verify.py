"""Verify each installed engine sequentially; never call a hosted model."""
from pathlib import Path
import json, subprocess, time
ROOT=Path(__file__).resolve().parent
CHECKS={
 'mirofish': 'from oasis import ActionType, ManualAction, LLMAction; from camel.models import ModelFactory; from importlib.metadata import version; print(version("camel-oasis"))',
 'tinytroupe': 'from tinytroupe.agent import TinyPerson; from tinytroupe.environment import TinyWorld; from importlib.metadata import version; print(version("tinytroupe"))',
 'concordia': 'from concordia.agents import entity_agent; from concordia.contrib.language_models.ollama.ollama_model import OllamaLanguageModel; from importlib.metadata import version; print(version("gdm-concordia"))',
 'agentsociety': 'from agentsociety2 import AgentBase, EnvBase; from agentsociety2.society import AgentSociety; from importlib.metadata import version; print(version("agentsociety2"))',
}
results=[]
for engine,code in CHECKS.items():
 start=time.monotonic()
 try:
  p=subprocess.run([str(ROOT/engine/'.venv/bin/python'),'-c',code],cwd=ROOT/engine,text=True,capture_output=True,timeout=180)
  result={'engine':engine,'passed':p.returncode==0,'seconds':round(time.monotonic()-start,2),'output':p.stdout,'error':p.stderr}
 except subprocess.TimeoutExpired:
  result={'engine':engine,'passed':False,'error':'Core import exceeded 180 seconds.'}
 results.append(result)
 print(engine, 'PASS' if result['passed'] else 'FAIL',flush=True)
(ROOT/'verification.json').write_text(json.dumps(results,indent=2))
raise SystemExit(0 if all(x['passed'] for x in results) else 1)
