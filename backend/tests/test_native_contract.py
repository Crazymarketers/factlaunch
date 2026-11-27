"""Native comparison contracts, independent of model/network runtimes."""
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('native_contract',Path(__file__).resolve().parents[1]/'lab_common.py')
common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)

class NativeContracts(unittest.TestCase):
    def row(self,option='a',person='p',decision='proceed',score=5):
        return dict(option_id=option,profile_id=person,decision=decision,interest=score,feasibility=score,reason='Explicit terms',barrier='Unknown budget',condition='Verify budget')
    def test_complete_comparison(self):
        rows=[self.row('a'),self.row('b')]
        self.assertEqual(common.validate_choices({'evaluations':rows},['a','b']),rows)
    def test_invalid_model_output_rejected(self):
        for rows in ([self.row()], [self.row(),self.row()], [self.row(),self.row('unknown')], [self.row(),dict(self.row('b'),interest=True)], [self.row(),dict(self.row('b'),feasibility=float('nan'))], [self.row(),dict(self.row('b'),condition='')]):
            with self.subTest(rows=rows),self.assertRaises(ValueError):common.validate_choices({'evaluations':rows},['a','b'])
    def test_social_actions_must_target_existing_posts(self):
        self.assertEqual(common.validate_social_action({'action':'like_post','post_id':7},{7}),('like_post',{'post_id':7}))
        for value in ({'action':'like_post','post_id':8},{'action':'repost','post_id':True},{'action':'create_post','content':''},{'action':'delete_account'},None):
            with self.subTest(value=value),self.assertRaises(ValueError):common.validate_social_action(value,{7})
    def test_native_post_content_and_explicit_inactivity(self):
        self.assertEqual(common.validate_social_action({'action':'create_post','content':' Need details. '},set()),('create_post',{'content':'Need details.'}))
        self.assertEqual(common.validate_social_action({'action':'do_nothing'},set()),('do_nothing',{}))

    def test_official_country_evidence_is_not_hidden_by_metadata(self):
        records=[{'source':'Crossref','title':str(i)} for i in range(8)]+[{'source':'World Bank','market':'Ghana','value':3},{'source':'World Bank','market':'Kenya','value':5}]
        context=common.research_context(records)
        self.assertEqual(context[0]['source'],'World Bank');self.assertEqual(len(context),8)
        country=common.research_context(context,'Ghana')
        self.assertEqual([x['value'] for x in country if x['source']=='World Bank'],[3])
    def test_partial_native_reactions_cannot_produce_recommendation(self):
        with self.assertRaises(ValueError):common.validate_reactions([{'agent_id':0}],[0,1])
        self.assertEqual(len(common.validate_reactions([{'agent_id':0},{'agent_id':1}],[0,1])),2)

    def test_no_partial_recommendation(self):
        with self.assertRaises(ValueError):common.aggregate([{'id':'a','name':'A'}],[{'profile_id':'p'},{'profile_id':'q'}],[self.row()])
    def test_proceed_takes_priority_over_appeal(self):
        ranking=common.aggregate([{'id':'a','name':'A'},{'id':'b','name':'B'}],[{'profile_id':'p'}],[self.row(score=0),self.row('b',decision='defer',score=10)])
        self.assertEqual(ranking[0]['id'],'a')
    def test_country_specific_coverage(self):
        ranking=common.aggregate([{'id':'a','name':'Ghana','participant_ids':['p']}],[{'profile_id':'p'},{'profile_id':'q'}],[self.row()])
        self.assertEqual(ranking[0]['proceed'],1)
    def test_ties_not_false_winners(self):
        result=common.finish('Test','1',{'lab':'idea','options':[{'id':'a','name':'A'},{'id':'b','name':'B'}]},[{'profile_id':'p'}],[self.row(),self.row('b')],[],[])
        self.assertEqual([r['rank'] for r in result['ranking']],[1,1]);self.assertIn('No unique',result['recommendation'])
    def test_no_proceed_does_not_recommend_spend(self):
        result=common.finish('Test','1',{'lab':'idea','options':[{'id':'a','name':'A'}]},[{'profile_id':'p'}],[self.row(decision='decline')],[],[])
        self.assertIn('before committing',result['recommendation'])

if __name__=='__main__':unittest.main()
