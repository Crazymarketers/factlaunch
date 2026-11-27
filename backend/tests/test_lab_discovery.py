import ast,json,unittest
from pathlib import Path
source=Path(__file__).resolve().parents[1]/'run_validation.py'
tree=ast.parse(source.read_text())
selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='discover_lab' or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='LAB_FIELDS' for t in n.targets)]
ns={'json':json};exec(compile(ast.Module(body=selected,type_ignores=[]),str(source),'exec'),ns)
discover=ns['discover_lab']
class LabDiscoveryTests(unittest.TestCase):
 def test_all_labs(self):
  for lab,fields in ns['LAB_FIELDS'].items():
   key=next(iter(fields));result=discover({'lab':lab,'brief':'Provided information'},lambda p,n:{'fields':{key:'A stated fact'}})
   self.assertEqual(result['fields'],{key:'A stated fact'})
 def test_preserves_manual_answers(self):
  result=discover({'lab':'idea','brief':'Original brief','known':{'market':'Nigeria'}},lambda p,n:{'fields':{'market':'UK','product':'Bookkeeping'}})
  self.assertEqual(result['fields']['market'],'Nigeria')
 def test_missing_unknown_and_model_failure(self):
  for response in ({'fields':{'imagined':'Unsupported'}},{'fields':{'product':123}},None):
   result=discover({'lab':'ad','brief':'An advertisement'},lambda p,n:response)
   self.assertEqual(result['mode'],'manual');self.assertEqual(result['fields'],{})
 def test_request_validation(self):
  for bad in ({'lab':'unknown','brief':'x'},{'lab':'ad','brief':''},{'lab':'idea','brief':'x','known':{'arbitrary':'value'}},{'lab':'idea','brief':'x','known':{'market':42}}):
   with self.assertRaises(ValueError):discover(bad)
 def test_known_avoids_model(self):
  known={k:'Provided fact' for k in ns['LAB_FIELDS']['ad']}
  self.assertEqual(discover({'lab':'ad','brief':'x','known':known})['mode'],'provided')
if __name__=='__main__':unittest.main()
