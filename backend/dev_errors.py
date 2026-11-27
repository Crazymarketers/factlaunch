"""Bounded, redacted diagnostics for the loopback development service only."""
import collections,hashlib,json,logging,re,threading,time,uuid
from datetime import datetime,timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent/'logs/diagnostics'
LOCK=threading.RLock()
_logger=None
_client_times=collections.deque()
_client_ids=collections.OrderedDict()
_client_ids_seeded=False

def clean(value,limit=1600):
    text=str(value) if isinstance(value,(str,int,float)) else ''
    def url(match):
        try:
            p=urlsplit(match.group(0));return p.scheme+'://'+(p.hostname or '')+((':'+str(p.port)) if p.port else '')+p.path
        except ValueError:return '[url]'
    text=re.sub(r'https?://[^\s<>"\']+',url,text)
    text=re.sub(r'(?i)(bearer\s+)[^\s,;]+',r'\1[redacted]',text)
    text=re.sub(r"(?i)((?:api[_-]?key|password|secret|access[_-]?token|authorization)[\"']?\s*[:=]\s*)(?:\"[^\"]*\"|'[^']*')",r'\1[redacted]',text)
    text=re.sub(r'(?i)((?:api[_-]?key|password|secret|access[_-]?token|authorization)\s*[=:]\s*)[^\s,;]+',r'\1[redacted]',text)
    text=re.sub(r'\bsk-[A-Za-z0-9_-]+','[redacted-key]',text)
    text=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','[redacted-email]',text)
    text=re.sub(r'[A-Za-z0-9+/=_-]{100,}','[long-value]',text)
    return text[:limit]

def route(value):
    if not isinstance(value,str):return ''
    try:return clean(urlsplit(value).path,250)
    except ValueError:return ''

class DiagnosticHandler(RotatingFileHandler):
    def handleError(self,record):
        raise OSError('Diagnostic storage write failed.')

def logger():
    global _logger
    with LOCK:
        if _logger is None:
            ROOT.mkdir(parents=True,exist_ok=True)
            _logger=logging.Logger('mirofish-dev-diagnostics',logging.INFO)
            handler=DiagnosticHandler(ROOT/'errors.jsonl',maxBytes=2*1024*1024,backupCount=5,encoding='utf-8')
            handler.setFormatter(logging.Formatter('%(message)s'));_logger.addHandler(handler)
        return _logger

def record(kind,message,**fields):
    """Never serialize payloads/configs, request bodies, headers or local variables."""
    event={'id':uuid.uuid4().hex,'time':datetime.now(timezone.utc).isoformat(),'kind':clean(kind,60),'message':clean(message),
           'origin':clean(fields.get('origin','backend'),30),'severity':'warning' if fields.get('severity')=='warning' else 'error'}
    for key in ('run_id','lab','session','stack','stage','method','historical_time','request_id','occurred_at','client_id'):
        if fields.get(key):event[key]=clean(fields[key],3000 if key=='stack' else 200)
    for key in ('page','endpoint'):
        if fields.get(key):event[key]=route(fields[key])
    if isinstance(fields.get('status'),int):event['status']=fields['status']
    event['historical']=fields.get('historical') is True
    event['verification']=fields.get('verification') is True
    event['fingerprint']=hashlib.sha256((event['kind']+'|'+re.sub(r'[0-9a-f]{32}','<run>',event['message'])+'|'+re.sub(r'[0-9a-f]{32}','<run>',event.get('endpoint',''))).encode()).hexdigest()[:16]
    try:
        with LOCK:logger().info(json.dumps(event,ensure_ascii=False))
    except OSError:
        # Diagnostics must never break a simulation or turn a handled API error into a crash.
        return None
    if kind=='simulation' and not event['historical'] and re.fullmatch(r'[0-9a-f]{32}',event.get('run_id','')):
        try:
            with LOCK:
                index=ROOT/'history-index.json'
                try:seen=set(json.loads(index.read_text()))
                except (OSError,ValueError):seen=set()
                seen.add(event['run_id']);temp=index.with_suffix('.tmp');temp.write_text(json.dumps(sorted(seen)));temp.replace(index)
        except OSError:pass
    return event['id']

def accept(payload):
    global _client_ids_seeded
    if not isinstance(payload,dict) or not isinstance(payload.get('events'),list) or not 1<=len(payload['events'])<=20:raise ValueError('Provide 1–20 diagnostic events.')
    events=payload['events']
    kinds={'javascript','promise','vue','console','http','network','resource','router'}
    for e in events:
        if not isinstance(e,dict) or e.get('kind') not in kinds or not isinstance(e.get('message'),str) or len(e['message'])>4000:raise ValueError('Invalid diagnostic event.')
        if e.get('client_id') is not None and (not isinstance(e['client_id'],str) or not re.fullmatch(r'[0-9a-f-]{36}',e['client_id'])):raise ValueError('Invalid diagnostic identity.')
    with LOCK:
        if not _client_ids_seeded:
            for old in reversed(recent(200)):
                if old.get('client_id'):_client_ids[(old.get('session',''),old['client_id'])]=True
            _client_ids_seeded=True
        now=time.monotonic()
        while _client_times and _client_times[0]<now-60:_client_times.popleft()
        if len(_client_times)+len(events)>120:return 429,{'error':'Diagnostic rate limit reached. Retry shortly.'}
        _client_times.extend([now]*len(events))
        written=0
        for e in events:
            client_id=e.get('client_id')
            identity=(clean(e.get('session',''),200),client_id)
            if client_id and identity in _client_ids:continue
            safe={k:e[k] for k in ('session','stack','page','endpoint','method','status','request_id','occurred_at','client_id') if k in e}
            status=e.get('status')
            severity='warning' if e['kind']=='http' and isinstance(status,int) and 400<=status<500 else 'error'
            if not record(e['kind'],e['message'],origin='browser',severity=severity,verification=e.get('verification') is True,**safe):return 503,{'error':'Diagnostic storage temporarily unavailable.'}
            written+=1
            if client_id:
                _client_ids[identity]=True
                if len(_client_ids)>5000:_client_ids.popitem(last=False)
    return 202,{'accepted':len(events),'recorded':written}

def recent(limit=100):
    limit=min(200,max(1,int(limit)));events=[]
    with LOCK:
        # Read at most the bounded active file and five rotations, newest first.
        for p in [ROOT/'errors.jsonl']+[ROOT/('errors.jsonl.'+str(i)) for i in range(1,6)]:
            if not p.is_file():continue
            lines=collections.deque(maxlen=limit)
            try:
                with p.open(encoding='utf-8') as stream:
                    for line in stream:lines.append(line)
                for line in reversed(lines):
                    try:events.append(json.loads(line))
                    except (ValueError,TypeError):continue
                    if len(events)>=limit:return events
            except OSError:continue
    return events

def import_history(root):
    """Index only old failed state metadata; do not relabel it as a fresh error."""
    try:
        with LOCK:
            ROOT.mkdir(parents=True,exist_ok=True);index=ROOT/'history-index.json'
            try:seen=set(json.loads(index.read_text()))
            except (OSError,ValueError):seen=set()
            for path in sorted(Path(root).glob('*/state.json'),key=lambda x:x.stat().st_mtime):
                if path.parent.name in seen:continue
                try:value=json.loads(path.read_text())
                except (OSError,ValueError):continue
                if value.get('status')=='running':continue
                seen.add(path.parent.name)
                if value.get('status')=='failed':record('simulation',value.get('error','Simulation failed'),run_id=path.parent.name,lab=value.get('config',{}).get('lab',''),historical=True,historical_time=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())
            temp=index.with_suffix('.tmp');temp.write_text(json.dumps(sorted(seen)));temp.replace(index)
    except OSError:return
