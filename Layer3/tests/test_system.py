import sys, json, tempfile, unittest, threading, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import database
from config import DATA, ASPECTS
from preprocessing import load_sentences,split_data,normalize
from prediction import analyze
from app import dispatch,Handler,ThreadingHTTPServer
class SystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.old=database.DB;database.DB=Path(self.tmp.name)/'test.sqlite3'
    def tearDown(self):database.DB=self.old;self.tmp.cleanup()
    def test_dataset(self):self.assertEqual(len(load_sentences('Restaurants_Train_v2.xml')),3041)
    def test_no_leakage(self):
        groups=[set(f.review.map(normalize)) for f in split_data(load_sentences('Restaurants_Train_v2.xml'))];self.assertFalse(groups[0]&groups[1] or groups[0]&groups[2] or groups[1]&groups[2])
    def test_prediction(self):
        r=analyze('The pizza was delicious.');self.assertTrue(r['aspects']);self.assertTrue(all(x['aspect'] in ASPECTS for x in r['aspects']))
    def test_invalid(self):self.assertEqual(dispatch('POST','/api/analyze',{'review':''})[0],400)
    def test_save_export_clear(self):
        self.assertEqual(dispatch('POST','/api/analyze',{'review':'The food was delicious.'})[0],200);self.assertEqual(len(database.history()),1);self.assertIn(b'delicious',dispatch('GET','/api/export')[2]);dispatch('POST','/api/clear');self.assertEqual(database.history(),[])
    def test_no_save(self):
        dispatch('POST','/api/analyze',{'review':'Excellent food.','save':False});self.assertFalse(database.history())
    def test_routes(self):
        for p in ['/','/static/style.css','/static/app.js','/api/metrics','/api/analytics','/api/history','/figures/confusion_matrix.png']:self.assertEqual(dispatch('GET',p)[0],200,p)
        self.assertEqual(dispatch('GET','/static/../templates/index.html')[0],404)
    def test_live_http(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            base=f'http://127.0.0.1:{s.server_port}';self.assertIn(b'DineSense',urllib.request.urlopen(base+'/').read());q=urllib.request.Request(base+'/api/analyze',data=b'{"review":"Great food!"}',headers={'Content-Type':'application/json'});self.assertIn('overall',json.load(urllib.request.urlopen(q)))
        finally:s.shutdown();s.server_close();t.join()
if __name__=='__main__':unittest.main()
