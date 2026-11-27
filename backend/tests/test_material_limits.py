import importlib.util,json,tempfile,unittest,sys,types
from pathlib import Path
from unittest.mock import patch
s=importlib.util.spec_from_file_location('bounded_media',Path(__file__).resolve().parents[1]/'prepare_lab_media.py');media=importlib.util.module_from_spec(s);s.loader.exec_module(media)
class MaterialLimitTests(unittest.TestCase):
    def test_large_utf8_text_has_explicit_excerpt(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/'large.txt';p.write_text('é'*100000)
            text,limitation=media.document(p,100)
            self.assertEqual(text,'é'*100);self.assertIn('first 100',limitation)
    def test_short_text_is_complete(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/'small.md';p.write_text('Actual offer')
            text,limitation=media.document(p)
            self.assertEqual(text,'Actual offer');self.assertNotIn('first 16000',limitation)
    def test_pdf_stops_extracting_pages_at_budget(self):
        class Page:
            def get_text(self):return 'a'*200
        class PDF:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def __len__(self):return 20
            def __iter__(self):
                yield Page()
                raise AssertionError('Should not extract pages beyond the excerpt budget')
        with patch.dict(sys.modules,{'pymupdf':types.SimpleNamespace(open=lambda _:PDF())}):
            text,limitation=media.document(Path('test.pdf'),100)
            self.assertEqual(len(text),100);self.assertIn('first 100',limitation)
    def test_empty_material_is_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/'empty.txt';p.write_text('  ')
            with self.assertRaises(ValueError):media.prepare({'assets':[{'name':'empty.txt','path':str(p)}]},Path(root)/'out.json')
if __name__=='__main__':unittest.main()
