import importlib.util
import json
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path

DEV=Path('/Users/BlessedOne/MiroFish-Design-Dev/backend');STAGE=Path(__file__).resolve().parents[1]
class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();base=Path(cls.temp.name)
        for rel in ['run_validation.py','run_discovery.py','app/validation/engine.py','app/validation/meeting.py','app/validation/personas.py','app/validation/research_sources.py','app/validation/discovery.py']:
            target=base/rel;target.parent.mkdir(parents=True,exist_ok=True);src=STAGE/rel;shutil.copy(src if src.exists() else DEV/rel,target)
        spec=importlib.util.spec_from_file_location('interactive_runtime_test',base/'run_validation.py');cls.r=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.r)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def seed(self):
        eid='b'*32;folder=self.r.ROOT/eid;folder.mkdir(parents=True,exist_ok=True)
        config={'kind':'idea','count':2,'market':'Nigeria','objective':'Test cooperative software','research_query':'Nigeria cooperatives','audience':['Treasurer','Member'],'audience_mode':'manual','sources':[],'discovery':{'problem':'Records','solution':'Software','customer':'Cooperatives','revenue':'Subscription'}}
        profiles=self.r.personas.build_personas(config,config['audience']);config['personas']=profiles
        result={'personas':profiles,'ranking':[{'name':'Idea','score':40,'individual_evaluations':[dict(p,score=40,reason='Price concern',objection='Upfront fee') for p in profiles]}],'evidence':[]}
        self.r.write_json(folder/'state.json',{'status':'completed','progress':100,'config':config,'result':result})
        return eid,folder/'state.json',result
    def wait(self,eid):
        for _ in range(200):
            with self.r.LOCK:
                if eid not in self.r.ACTIVE:return
            time.sleep(.01)
        self.fail('Worker did not stop')
    def test_async_round_persists_and_reopens(self):
        eid,state,original=self.seed();calls=[];entered=threading.Event();release=threading.Event();previous=self.r.engine.llm
        def infer(prompt,tokens,**kwargs):
            calls.append(prompt);entered.set();release.wait(2)
            if prompt.startswith('Role-play'):return {'text':'I would test a smaller annual fee.','score':70,'topic':'Pricing','objection':'Need transparent costs.'}
            return {'summary':'Participants want a smaller annual fee.','open_questions':['Run a real paid pilot.']}
        self.r.engine.llm=infer
        try:
            status,job=self.r.start_discussion(eid,{'question':'Would a lower annual price help?','scenario':'NGN 500000 yearly'})
            self.assertEqual(202,status);self.assertTrue(entered.wait(1))
            self.assertEqual(409,self.r.start_discussion(eid,{'question':'Duplicate question'})[0])
            release.set();self.wait(eid);saved=json.loads(state.read_text())
            self.assertEqual('completed',saved['followup']['status']);self.assertEqual(100,saved['followup']['progress'])
            self.assertEqual(original['ranking'],saved['result']['ranking']);self.assertEqual(1,saved['result']['meeting']['round'])
            self.assertEqual('NGN 500000 yearly',saved['result']['meeting']['scenario'])
        finally:release.set();self.r.engine.llm=previous
    def test_failure_preserves_previous_result(self):
        eid,state,original=self.seed();previous=self.r.engine.llm;self.r.engine.llm=lambda *a,**k:(_ for _ in ()).throw(ValueError('Model unavailable'))
        try:
            self.assertEqual(202,self.r.start_discussion(eid,{'question':'Explain the concern'})[0]);self.wait(eid)
            saved=json.loads(state.read_text());self.assertEqual(original,saved['result']);self.assertEqual('failed',saved['followup']['status'])
        finally:self.r.engine.llm=previous
    def test_cancellation_preserves_committed_round(self):
        eid,state,original=self.seed();previous=self.r.engine.llm;entered=threading.Event();release=threading.Event()
        def infer(*args,**kwargs):
            entered.set();release.wait(2)
            return {'text':'A provisional reply','score':50,'topic':'Product'}
        self.r.engine.llm=infer
        try:
            self.r.start_discussion(eid,{'question':'Explain the product concern'})
            self.assertTrue(entered.wait(1));self.r.ACTIVE[eid].set();release.set();self.wait(eid)
            saved=json.loads(state.read_text());self.assertEqual('cancelled',saved['followup']['status']);self.assertEqual(original,saved['result'])
        finally:release.set();self.r.engine.llm=previous
    def test_engine_initial_meeting_and_recoverable_failure(self):
        eid,state,_=self.seed();config=json.loads(state.read_text())['config'];config['interactive']=True;events=[]
        def infer(prompt,tokens):
            if prompt.startswith('Independently'):return {'score':40,'reason':'Upfront fee concern','objection':'Training'}
            if prompt.startswith('Role-play'):return {'text':'I agree on simpler records but need predictable fees.','score':60,'topic':'Pricing'}
            if prompt.startswith('Summarize'):return {'summary':'The panel wants predictable fees.','open_questions':['Test a paid pilot.']}
            return {'headline':'Explain the fee'}
        output=self.r.engine.run(config,[],lambda *args:None,lambda:False,infer=infer,search=lambda query:([],[]),on_event=events.append)
        self.assertEqual(5,len(output['meeting']['messages']));self.assertTrue(all(e['type']=='meeting' for e in events))
        def failed(prompt,tokens):
            if prompt.startswith('Role-play'):raise ValueError('Model unavailable')
            return infer(prompt,tokens)
        output=self.r.engine.run(config,[],lambda *args:None,lambda:False,infer=failed,search=lambda query:([],[]))
        self.assertEqual(40,output['ranking'][0]['score']);self.assertIn('meeting_error',output)
    def test_missing_and_invalid_requests(self):
        self.assertEqual(404,self.r.start_discussion('c'*32,{'question':'Explain the result'})[0])
        eid,_,_=self.seed()
        with self.assertRaises(ValueError):self.r.start_discussion(eid,{'question':'x'})

if __name__=='__main__':unittest.main()
