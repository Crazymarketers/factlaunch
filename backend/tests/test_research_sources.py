import importlib.util
import pathlib
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('research_sources', pathlib.Path(__file__).resolve().parents[1] / 'app/validation/research_sources.py')
r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)

class ResearchTests(unittest.TestCase):
    def test_documented_response_shapes(self):
        fixtures={
          'openalex':{'results':[{'title':'Nigerian markets','doi':'https://doi.org/10.1/example','publication_year':2025}]},
          'crossref':{'message':{'items':[{'title':['Nigerian markets'],'URL':'https://doi.org/10.1/example','abstract':'<jats:p>Study</jats:p>'}]}},
          'zenodo':{'hits':{'hits':[{'metadata':{'title':'Nigerian markets','description':'Dataset'},'links':{'html':'https://zenodo.org/records/123'}}]}},
          'dataverse':{'data':{'items':[{'name':'Nigerian markets','url':'https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:123','description':'Dataset'}]}},
          'dryad':{'_embedded':{'stash:datasets':[{'title':'Nigerian markets','identifier':'doi:10.1/example','abstract':'Dataset'}]}},
          'semantic_scholar':{'data':[{'title':'Nigerian markets','url':'https://www.semanticscholar.org/paper/123','year':2025}]},
          'pubmed':{'result':{'uids':['123'],'123':{'title':'Nigerian markets','pubdate':'2025'}}},
          'core':{'results':[{'id':123,'title':'Nigerian markets','abstract':'Study'}]},
          'fred':{'seriess':[{'id':'TEST','title':'Nigerian markets','notes':'Series'}]},
          'ajol':{'message':{'items':[{'title':['Nigerian markets'],'URL':'https://doi.org/10.4314/x','issued':{'date-parts':[[2024]]}}]}},
          'africarxiv':{'message':{'items':[{'title':['Nigerian markets'],'URL':'https://doi.org/10.31730/x'}]}},
          'openaire':{'results':[{'mainTitle':'Nigerian markets','pids':[{'scheme':'doi','value':'10.1/x'}],'descriptions':['Study'],'publicationDate':'2025-01-01'}]},
          'reshare':{'data':[{'attributes':{'doi':'10.5255/ukda-sn-1','titles':[{'title':'Nigerian markets'}],'publicationYear':2024}}]},
        }
        for source, fixture in fixtures.items():
            with self.subTest(source=source):
                item=r.parse(source,fixture)[0]
                self.assertEqual(item['title'],'Nigerian markets')
                self.assertEqual(item['source'],source)
                self.assertEqual(item['retrieval'],'metadata_api')
                self.assertTrue(item['url'].startswith('https://'))
    def test_unsafe_evidence_rejected(self):
        for url in ['http://example.com','https://localhost/x','https://127.0.0.1/x','javascript:alert(1)','https://user:pass@example.com','https://192.168.1.2','https://[::1]/']:
            self.assertEqual(r.parse('searxng',{'results':[{'title':'x','url':url}]}),[])
    def test_catalog_all_twenty_three(self):
        self.assertEqual(len(r.catalog()),23)
        self.assertEqual(len({s['id'] for s in r.catalog()}),23)
    def test_site_fallback_scope(self):
        with patch.dict(r.os.environ,{'SEARXNG_URL':'http://searxng:8080'}), patch.object(r,'_get',return_value={'results':[
            {'title':'Pew','url':'https://www.pewresearch.org/a','content':'Survey'},
            {'title':'Spoof','url':'https://pewresearch.org.evil.com/a'}]}) as fetch:
            found=r._search_site(next(s for s in r.CATALOG if s['id']=='pew'),'Nigeria')
            self.assertEqual(len(found),1)
            self.assertEqual(found[0]['retrieval'],'site_search')
            self.assertIn('site%3Apewresearch.org',fetch.call_args.args[0])
    def test_failures_do_not_leak_credentials(self):
        with patch.object(r,'_retrieve',side_effect=RuntimeError('api_key=secret')):
            evidence,warnings=r.research('Nigeria',['crossref'])
            self.assertEqual(evidence,[])
            self.assertNotIn('secret',str(warnings))
    def test_selected_and_deduplicated(self):
        item={'source':'crossref','title':'Study','url':'https://doi.org/10.1/x','snippet':'','date':'','retrieval':'metadata_api'}
        with patch.object(r,'_retrieve',return_value=[item,item]) as retrieve:
            evidence,warnings=r.research('Nigeria',['crossref','crossref','unknown'])
            self.assertEqual(len(evidence),1)
            self.assertEqual(retrieve.call_count,1)
            self.assertIn('Unknown',warnings[0])
    def test_no_network_for_empty_query(self):
        with patch.object(r,'_get') as fetch:
            self.assertEqual(r.research('')[0],[])
            fetch.assert_not_called()

if __name__=='__main__': unittest.main()
