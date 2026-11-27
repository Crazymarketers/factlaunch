import json, threading, uuid, os
from pathlib import Path
from flask import Blueprint, request, current_app, jsonify
from werkzeug.utils import secure_filename
from ..validation.engine import run, llm, research
from ..validation.discovery import discover as discover_fields
from ..validation.personas import recommend_panel, build_personas, validate_personas, _roles, _count
from ..validation.research_sources import catalog
from ..validation.meeting import continue_meeting, validate_question
from urllib.parse import urlsplit
bp=Blueprint('validation',__name__)
lock=threading.RLock(); active=set(); stops=set()

def write(path,data):
    tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(data,ensure_ascii=False)); os.replace(tmp,path)

def root():
    p=Path(current_app.config['UPLOAD_FOLDER'])/'validation'; p.mkdir(parents=True,exist_ok=True); return p

@bp.post('/discovery')
def discovery():
    try:
        return jsonify(discover_fields(request.get_json(silent=True), lambda prompt, tokens: llm(prompt, tokens, timeout=12)))
    except ValueError as e:
        return jsonify(error=str(e)),400

def panel_config(payload):
    if not isinstance(payload, dict):
        raise ValueError('Provide an experiment configuration object.')
    c = dict(payload)
    if 'interactive' in c and not isinstance(c['interactive'],bool): raise ValueError('Invalid discussion mode.')
    c['count'] = _count(c)
    c['audience'] = _roles(c.get('audience', []))
    c.setdefault('audience_mode', 'auto')
    if c['audience_mode'] not in ('auto', 'manual', 'hybrid'):
        raise ValueError('Choose automatic, manual or hybrid audience selection.')
    if not isinstance(c.get('discovery', {}), dict):
        raise ValueError('Business discovery must be an object.')
    for key, limit in (('objective', 8000), ('research_query', 2000), ('market', 300)):
        if not isinstance(c.get(key, ''), str) or len(c.get(key, '')) > limit:
            raise ValueError('Invalid ' + key)
    allowed = {key for row in catalog() for key in (row['id'], row['name'])} | {'Web search'}
    selected = c.get('sources', [])
    if not isinstance(selected, list) or any(not isinstance(x, str) or x not in allowed for x in selected):
        raise ValueError('Unsupported connector')
    return c


@bp.get('/research/sources')
def research_catalog():
    return jsonify(sources=catalog())


@bp.post('/panel')
def panel():
    try:
        payload = request.get_json(silent=True)
        c = panel_config(payload)
        roles = c['audience'] or _roles(payload.get('roles', []))
        return jsonify(personas=build_personas(c, roles), roles=roles)
    except (ValueError, TypeError, OverflowError) as e:
        return jsonify(error=str(e)), 400


@bp.post('/stakeholders')
def stakeholders():
    try:
        c = panel_config(request.get_json(silent=True))
        if not c.get('research_query', '').strip():
            raise ValueError('Research query required')
        if c['audience_mode'] == 'manual' and (not c['audience'] or len(c['audience']) > c['count']):
            raise ValueError('Specify at least one role and no more roles than participants')
        result = recommend_panel(c, lambda prompt, tokens: llm(prompt, tokens, timeout=12), research)
        result['role_names'] = result['roles']
        result['roles'] = result['role_details']
        return jsonify(result)
    except (ValueError, TypeError, OverflowError) as e:
        return jsonify(error=str(e)), 400
    except Exception:
        return jsonify(error='Stakeholder service unavailable. Please try again.'), 502

@bp.post('/experiments')
def create():
    try:
        raw_config=request.form['config']
        if len(raw_config.encode('utf-8'))>256*1024: raise ValueError('Provide a configuration of at most 256 KiB.')
        c=panel_config(json.loads(raw_config)); files=request.files.getlist('files')
        if not 1<=c['count']<=15 or len(files)>20 or not c['objective'].strip() or not c['research_query'].strip() or c['audience_mode'] not in ('auto','manual','hybrid'): raise ValueError('Provide objective, research query, 1–15 participants and at most 20 files')
        if c['audience_mode']=='manual' and (not c['audience'] or len(set(c['audience']))>c['count']): raise ValueError('Specify at least one role and no more roles than participants')
        if c.get('kind') not in ('ads','idea'): raise ValueError('Choose experiment type')
        if c['kind']=='ads' and not files: raise ValueError('Upload advertisements')
        if c['kind']=='idea' and not all(str(c.get('discovery',{}).get(k,'')).strip() for k in ('problem','solution','customer','revenue')): raise ValueError('Complete business discovery')
        if c.get('personas') is not None: c['personas']=validate_personas(c)
        if any(urlsplit(x).scheme!='https' or not urlsplit(x).hostname for x in c.get('custom_sources',[])): raise ValueError('Use HTTPS source URLs')
        allowed=current_app.config['ALLOWED_EXTENSIONS']; names=[secure_filename(f.filename or '') for f in files]
        if any(not n or n.rsplit('.',1)[-1].lower() not in allowed for n in names): raise ValueError('Unsupported file')
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as e: return jsonify(error=str(e)),400
    with lock:
        if active: return jsonify(error='An experiment is already running'),409
        eid=uuid.uuid4().hex; folder=root()/eid; folder.mkdir(); assets=[]
        for i,(f,n) in enumerate(zip(files,names)):
            path=folder/(str(i)+'_'+n); f.save(path); assets.append((n,path))
        state=folder/'state.json'; write(state,{'status':'running','stage':'Queued','progress':0,'config':c}); active.add(eid)
    def worker():
        current={'status':'running','stage':'Queued','progress':0,'config':c}
        def update(stage,progress):
            with lock:
                current.update(stage=stage,progress=progress);write(state,current)
        def event(value):
            if value.get('type')=='meeting':
                with lock: current['meeting']=value['meeting'];write(state,current)
        try:
            kwargs={'on_event':event} if c.get('interactive') is True else {}
            result=run(c,assets,update,lambda:eid in stops,**kwargs)
            if eid in stops: raise InterruptedError('Cancelled')
            if result.get('meeting_error') and current.get('meeting'): result['meeting']=dict(current['meeting'],status='failed')
            with lock: current.update(status='completed',progress=100,result=result);write(state,current)
        except Exception as e:
            with lock: current.update(status='cancelled' if isinstance(e,InterruptedError) else 'failed',error=str(e));write(state,current)
        finally:
            with lock: active.discard(eid);stops.discard(eid)
    threading.Thread(target=worker,daemon=True).start();return jsonify(id=eid),202

@bp.post('/experiments/<eid>/discussion')
def discussion(eid):
    if request.content_length and request.content_length>32768:return jsonify(error='Discussion request is too large.'),400
    if len(eid)!=32 or any(x not in '0123456789abcdef' for x in eid):return jsonify(error='Invalid ID'),400
    state=root()/eid/'state.json'
    with lock:
        if not state.is_file():return jsonify(error='Experiment not found'),404
        value=json.loads(state.read_text())
        if value.get('status')!='completed' or not value.get('result'):return jsonify(error='Wait for the evaluation to finish first.'),409
        try:question,role,scenario=validate_question(request.get_json(silent=True),value['result'].get('personas') or [])
        except (ValueError,TypeError,KeyError) as e:return jsonify(error=str(e)),400
        if active:return jsonify(error='A meeting or evaluation is already running.'),409
        import copy
        baseline=copy.deepcopy(value['result']);job=uuid.uuid4().hex;active.add(eid)
        value['followup']={'id':job,'status':'running','progress':0};value.pop('error',None);write(state,value)
    def worker():
        def emit(meeting):
            with lock:
                value['meeting']=meeting;value['followup']['progress']=round(90*meeting.get('received_replies',0)/max(1,meeting.get('expected_replies',1)));write(state,value)
        try:
            result=continue_meeting(value['config'],baseline,question,role,scenario,infer=llm,emit=emit,cancelled=lambda:eid in stops)
            if eid in stops:raise InterruptedError('Discussion cancelled')
            with lock:value.update(result=result,meeting=result['meeting']);value['followup'].update(status='completed',progress=100);write(state,value)
        except Exception as e:
            with lock:
                value.update(result=baseline,meeting=baseline.get('meeting'));value['followup'].update(status='cancelled' if isinstance(e,InterruptedError) else 'failed',error=str(e));write(state,value)
        finally:
            with lock:active.discard(eid);stops.discard(eid)
    threading.Thread(target=worker,daemon=True).start();return jsonify(id=job),202

@bp.get('/experiments/<eid>')
def status(eid):
    if len(eid)!=32 or any(x not in '0123456789abcdef' for x in eid): return jsonify(error='Invalid ID'),400
    p=root()/eid/'state.json'
    if not p.exists(): return jsonify(error='Not found'),404
    s=json.loads(p.read_text());
    if s['status']=='running' and eid not in active: s['status']='interrupted'
    if s.get('followup',{}).get('status')=='running' and eid not in active:
        s['followup'].update(status='interrupted',error='The discussion was interrupted. Your previous results are safe; ask again.')
        s['meeting']=s.get('result',{}).get('meeting')
    return jsonify(s)

@bp.post('/experiments/<eid>/cancel')
def cancel(eid):
    with lock:
        if eid not in active: return jsonify(error='Not running'),409
        stops.add(eid)
    return jsonify(status='cancellation requested')
