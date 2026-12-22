import os,sys,tempfile,unittest,secrets
from pathlib import Path
from fastapi.testclient import TestClient
tmp=tempfile.TemporaryDirectory()
os.environ.update(TEST_DB=tmp.name+'/db',STAFF_KEY=secrets.token_hex(16),ROLE='patients')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'api'))
import main
main.init()
client=TestClient(main.app)
auth={'X-Staff-Key':main.key}
class TestDemo(unittest.TestCase):
    def setUp(self): main.role='patients'
    def test_access(self):
        self.assertEqual(client.get('/items').status_code,401)
    def test_write(self):
        r=client.post('/items',headers=auth,json={'title':'Sample C'})
        self.assertEqual(r.status_code,201)
        self.assertEqual(client.get('/items',headers=auth).json()[0]['title'],'Sample C')
        main.role='doctors'
        self.assertFalse(any(x['title']=='Sample C' for x in client.get('/items',headers=auth).json()))
    def test_invalid(self):
        self.assertEqual(client.post('/items',headers=auth,json={'title':' '}).status_code,422)
    def test_readonly(self):
        main.role='notifications'
        self.assertEqual(client.post('/items',headers=auth,json={'title':'test'}).status_code,403)
    def test_seed(self):
        main.init()
        self.assertEqual(sum(x['title']=='Demo Patient A' for x in client.get('/items',headers=auth).json()),1)
    def test_gateway_allowlist(self):
        main.role='web'
        self.assertEqual(client.get('/api/unknown',headers=auth).status_code,404)
        self.assertEqual(client.get('/api/doctors').status_code,401)
    def test_gateway_forward(self):
        from unittest.mock import patch,AsyncMock
        import httpx
        main.role='web'
        with patch.object(httpx.AsyncClient,'request',new_callable=AsyncMock) as forward:
            forward.return_value=httpx.Response(200,json=[{'title':'Demo'}])
            res=client.get('/api/patients',headers=auth)
            self.assertEqual(res.json(),[{'title':'Demo'}])
            self.assertEqual(forward.call_args.args,('GET','http://patients:8000/items'))
