import importlib.util,math,unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'run_ad_lab.py';s=importlib.util.spec_from_file_location('ad_scoring',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class AdLabTests(unittest.TestCase):
 def row(self,id='creative-1',score=7):return {'creative_id':id,'metrics':{k:score for k in m.METRICS},'reason':'The clear CTA explains the next step.','hook':'Visible offer','improvements':['Clarify the trial conditions.']}
 def test_complete_coverage(self):
  ids=['creative-'+str(i) for i in range(1,21)];rows=[self.row(x) for x in ids];self.assertEqual(len(m.validate_evaluations({'evaluations':rows},ids)),20)
  for bad in (rows[:-1],rows+[rows[0]],[rows[0]]*20):
   with self.assertRaises(ValueError):m.validate_evaluations({'evaluations':bad},ids)
 def test_metrics_are_bounded_numbers(self):
  for bad in (True,-1,11,float('nan'),float('inf'),'7',None):
   row=self.row();row['metrics']['hook']=bad
   with self.assertRaises(ValueError):m.validate_evaluations({'evaluations':[row]},['creative-1'])
 def test_reasoning_required(self):
  for key in ('reason','hook','improvements'):
   row=self.row();row[key]=[] if key=='improvements' else ''
   with self.assertRaises(ValueError):m.validate_evaluations({'evaluations':[row]},['creative-1'])
 def test_aggregate_and_ties(self):
  creatives=[{'creative_id':'creative-1','name':'One'},{'creative_id':'creative-2','name':'Two'}];profiles=[{},{}]
  ranking=m.aggregate(creatives,profiles,[self.row('creative-1',5),self.row('creative-1',9),self.row('creative-2',8),self.row('creative-2',8)])
  self.assertEqual(ranking[0]['name'],'Two');self.assertEqual(ranking[0]['score'],80);self.assertEqual(ranking[1]['score'],70);self.assertEqual(ranking[1]['score_range'],[50,90])
  tied=m.aggregate(creatives,[{}],[self.row('creative-1',7),self.row('creative-2',7)])
  self.assertEqual([r['rank'] for r in tied],[1,1])
 def test_no_partial_ranking(self):
  with self.assertRaises(ValueError):m.aggregate([{'creative_id':'creative-1'}],[{},{}],[self.row()])
if __name__=='__main__':unittest.main()
