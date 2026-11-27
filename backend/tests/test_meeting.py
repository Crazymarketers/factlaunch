import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

STAGE=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
meeting=module('meeting_test',STAGE/'app/validation/meeting.py')

class MeetingTests(unittest.TestCase):
    def setUp(self):
        self.config={'objective':'Cooperative management platform','market':'Nigeria','discovery':{'pricing':'NGN 2 million per year'}}
        self.people=[{'profile_id':'p1','name':'Participant 1','role':'Cooperative treasurer'},{'profile_id':'p2','name':'Participant 2','role':'Cooperative member'}]
        self.result={'personas':self.people,'ranking':[{'name':'Business idea','score':40,'individual_evaluations':[dict(p,score=40,reason='High upfront cost',objection='Cash flow') for p in self.people]}],'evidence':[]}
        self.contexts=[]
    def infer(self,prompt,tokens):
        if prompt.startswith('Role-play'):
            c=json.loads(prompt.split('Data: ',1)[1]);self.contexts.append(c)
            other=c.get('respond_to')
            return {'text':'I need a smaller upfront commitment and clear ongoing costs.','objection':'Training time remains uncertain.','score':65,'topic':'Pricing','reply_to':other['id'] if other else None}
        return {'summary':'The panel prefers a smaller upfront commitment, with training still unresolved.','open_questions':['Test a paid pilot with real cooperatives.']}
    def test_real_peers_context_and_identity(self):
        events=[];r=meeting.start_meeting(self.config,self.result,self.infer,events.append)
        self.assertEqual(5,len(r['meeting']['messages']))
        self.assertEqual('question',r['meeting']['messages'][2]['kind'])
        self.assertIn('I need a smaller',self.contexts[1]['prior_discussion'][-1]['text'])
        self.assertEqual('Participant 1',self.contexts[1]['prior_discussion'][-1]['name'])
        self.assertEqual(['p1','p2'],[m['profile_id'] for m in r['meeting']['messages'][-2:]])
        self.assertGreaterEqual(len(events),4)
        self.assertEqual(self.result['ranking'],r['ranking'])
        self.assertNotIn('meeting',self.result)
    def test_scenario_scope_comparison_and_followup(self):
        r=meeting.start_meeting(self.config,self.result,self.infer)
        changed=meeting.continue_meeting(self.config,r,'Would yearly payments help?','Cooperative treasurer','NGN 500000 yearly',self.infer)
        last=changed['meeting']['iterations'][-1]
        self.assertEqual(1,last['participant_count']);self.assertEqual(25,last['delta'])
        self.assertEqual('NGN 500000 yearly',changed['meeting']['scenario'])
        self.assertEqual(self.result['ranking'],changed['ranking'])
        again=meeting.continue_meeting(self.config,changed,'What about training?',infer=self.infer)
        self.assertEqual('NGN 500000 yearly',self.contexts[-1]['scenario'])
        self.assertEqual(3,again['meeting']['round'])
    def test_invalid_score_and_empty_reply_are_transactional(self):
        original=copy.deepcopy(self.result)
        for reply in ({'text':'x','score':True},{'text':'x','score':101},{'text':'x','score':float('nan')},{'text':'','score':30}):
            with self.assertRaises(ValueError):meeting.start_meeting(self.config,self.result,lambda p,t:reply)
        self.assertEqual(original,self.result)
    def test_invalid_scope_question_and_missing_profile_history(self):
        for payload in ({'question':'x'},{'question':'Valid question','role':'not a stakeholder'},{'question':'Valid question','scenario':'x'*1001}):
            with self.assertRaises(ValueError):meeting.validate_question(payload,self.people)
        with self.assertRaises(ValueError):meeting.start_meeting(self.config,{'personas':self.people,'ranking':[{'name':'Old'}]},self.infer)
    def test_explicit_price_override_and_single_repair(self):
        calls=[]
        def infer(prompt,tokens):
            if prompt.startswith('Summarize'):return {'summary':'Test the yearly offer with a paid pilot.','open_questions':[]}
            c=json.loads(prompt.split('Data: ',1)[1]);calls.append(c)
            if prompt.startswith('Role-play'):return {'text':'The monthly cost of NGN 2 million remains high.','objection':'Cost','score':40,'topic':'Pricing'}
            return {'text':'NGN 40000 per year is worth a pilot, though setup time needs testing.','objection':'Training','score':55,'topic':'Pricing'}
        result=meeting.continue_meeting(self.config,self.result,'Would this yearly offer help?',role='p1',scenario='The proposed price is NGN 40000 per year. This replaces the earlier NGN 2 million per year.',infer=infer)
        self.assertEqual(2,len(calls));self.assertEqual(40000,calls[0]['current_price']['amount'])
        self.assertEqual(40000,calls[0]['product']['discovery']['pricing']['amount'])
        self.assertNotIn('NGN 2 million',calls[0]['scenario'])
        self.assertIn('40000',result['meeting']['messages'][-1]['text'])
        self.assertEqual('NGN 2 million per year',self.config['discovery']['pricing'])
        def still_wrong(prompt,tokens):return {'text':'The monthly fee of NGN 2 million is high.','score':50,'topic':'Pricing'}
        with self.assertRaisesRegex(ValueError,'mixed original and proposed'):
            meeting.continue_meeting(self.config,self.result,'Would the new offer help?',scenario='NGN 40000 per year',infer=still_wrong)
    def test_price_terms_parse_without_assuming_period(self):
        self.assertEqual(500000,meeting._active_price('Replace ₦2 million upfront with ₦500000 per year','')['amount'])
        self.assertEqual('year',meeting._active_price('NGN 40000 per year instead of NGN 5000 monthly','')['period'])
        self.assertIn('unspecified',meeting._active_price('NGN 40000','')['period'])
        self.assertIsNone(meeting._active_price('NGN 40000 yearly plus NGN 1000 setup',''))
        price=meeting._active_price('NGN 40000 yearly','')
        self.assertFalse(meeting._mentions_superseded_price('I would test NGN 20000 yearly instead.',price,{5000}))
        self.assertTrue(meeting._mentions_superseded_price('The NGN 40000 monthly fee',price,{5000}))
    def test_cancel_and_untrusted_reply_ids(self):
        with self.assertRaises(InterruptedError):meeting.start_meeting(self.config,self.result,self.infer,cancelled=lambda:True)
        def bad_ref(prompt,tokens):
            if prompt.startswith('Role-play'):return {'text':'Opinion','score':42,'topic':'Made up','reply_to':'fake-id'}
            return {'summary':'A provisional outcome. Another sentence.','open_questions':[]}
        r=meeting.start_meeting(self.config,self.result,bad_ref)
        self.assertEqual('Other',r['meeting']['messages'][-1]['topic'])
        self.assertNotEqual('fake-id',r['meeting']['messages'][-1]['reply_to'])
        self.assertIn(r['meeting']['messages'][-1]['reply_to'],[m['id'] for m in r['meeting']['messages'][:-1]])
        self.assertEqual('A provisional outcome.',r['meeting']['summary'])

if __name__=='__main__':unittest.main()
