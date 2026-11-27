import importlib.util,json,tempfile,threading,unittest
from unittest.mock import patch
from pathlib import Path
s=importlib.util.spec_from_file_location('diagnostic_unit',Path(__file__).resolve().parents[1]/'dev_errors.py');log=importlib.util.module_from_spec(s);s.loader.exec_module(log)
class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.oldroot=log.ROOT;log.ROOT=Path(self.temp.name)/'logs';log._logger=None;log._client_times.clear();log._client_ids.clear();log._client_ids_seeded=False
    def tearDown(self):
        if log._logger:
            for h in log._logger.handlers:h.close()
        log._logger=None;log.ROOT=self.oldroot;self.temp.cleanup()
    def test_redaction_and_query_removal(self):
        value=log.clean('https://user:password@example.test/api?token=private#secret password=private Bearer private api_key=private sk-abcdef123 tester@example.test')
        self.assertNotIn('hidden words',log.clean('password="hidden words"'))
        self.assertNotIn('private',value);self.assertNotIn('user:password',value);self.assertNotIn('tester@',value)
        self.assertEqual(log.route('/labs/idea?brief=private'),'/labs/idea')
    def test_allowlist_never_serializes_payload(self):
        log.record('simulation','failed',config={'brief':'private'},payload='private',origin='backend',run_id='a'*32)
        events=log.recent();self.assertEqual(len(events),1);self.assertNotIn('private',json.dumps(events));self.assertEqual(events[0]['run_id'],'a'*32)
    def test_invalid_browser_batch_is_atomic(self):
        for value in ({'events':[]},{'events':[{'kind':'javascript','message':'ok'},{'kind':'invalid','message':'bad'}]},None):
            with self.assertRaises(ValueError):log.accept(value)
        self.assertEqual(log.recent(),[])
    def test_browser_origin_and_paths(self):
        self.assertEqual(log.accept({'events':[{'kind':'http','message':'HTTP 500','page':'/labs?brief=private','endpoint':'/api/test?key=private','config':'private','status':500} ]})[0],202)
        event=log.recent()[0];self.assertEqual(event['origin'],'browser');self.assertEqual(event['endpoint'],'/api/test');self.assertNotIn('private',json.dumps(event))
    def test_rate_limit_bounds_infinite_errors(self):
        batch={'events':[{'kind':'console','message':'loop'}]*20}
        for _ in range(6):self.assertEqual(log.accept(batch)[0],202)
        self.assertEqual(log.accept(batch)[0],429);self.assertEqual(len(log.recent(200)),120)
    def test_delivery_retry_is_idempotent(self):
        batch={'events':[{'kind':'javascript','message':'failure','session':'test','client_id':'a'*36}]}
        self.assertEqual(log.accept(batch)[1]['recorded'],1)
        self.assertEqual(log.accept(batch)[1]['recorded'],0)
        log._client_ids.clear();log._client_ids_seeded=False
        self.assertEqual(log.accept(batch)[1]['recorded'],0)
        self.assertEqual(len(log.recent()),1)
    def test_expected_client_errors_are_warnings(self):
        log.accept({'events':[{'kind':'http','message':'HTTP 400','status':400}]})
        self.assertEqual(log.recent()[0]['severity'],'warning')

    def test_parallel_records_are_valid_json(self):
        threads=[threading.Thread(target=lambda:log.record('http','failure',status=500)) for _ in range(20)]
        for t in threads:t.start()
        for t in threads:t.join()
        events=log.recent();self.assertEqual(len(events),20);self.assertEqual(len({x['id'] for x in events}),20)
    def test_history_imported_once_and_labeled(self):
        root=Path(self.temp.name)/'runs';folder=root/('a'*32);folder.mkdir(parents=True);(folder/'state.json').write_text(json.dumps({'status':'failed','error':'Prior failure','config':{'lab':'idea','brief':'private'}}))
        log.import_history(root);log.import_history(root);events=log.recent();self.assertEqual(len(events),1);self.assertTrue(events[0]['historical']);self.assertNotIn('private',json.dumps(events))
    def test_live_failure_not_reimported_after_restart(self):
        root=Path(self.temp.name)/'runs';folder=root/('a'*32);folder.mkdir(parents=True);(folder/'state.json').write_text(json.dumps({'status':'failed','error':'failure'}))
        log.record('simulation','failure',run_id='a'*32)
        log.import_history(root)
        self.assertEqual(len(log.recent()),1)

    def test_write_failure_requests_client_retry(self):
        handler=log.logger().handlers[0]
        with patch.object(handler,'emit',side_effect=OSError('disk unavailable')):
            self.assertIsNone(log.record('server','failure'))
            self.assertEqual(log.accept({'events':[{'kind':'javascript','message':'failure'}]})[0],503)

    def test_logging_disk_failure_does_not_break_app(self):
        log.ROOT=Path(self.temp.name)/'not-a-directory';log.ROOT.write_text('file')
        self.assertIsNone(log.record('http','failed'))

if __name__=='__main__':unittest.main()
