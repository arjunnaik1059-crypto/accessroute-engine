import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from accessroute.server import Handler
from accessroute.demo import demo_graph

class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def call(self,method,path,body=None,headers=None):
        con=HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        try:
            con.request(method,path,body=body,headers=headers or {});r=con.getresponse();return r.status,r.read(),dict(r.getheaders())
        finally:con.close()
    def test_assets(self):
        for path in ['/','/app.js','/style.css','/api/demo','/api/health']:
            status,body,h=self.call('GET',path);self.assertEqual(status,200);self.assertTrue(body);self.assertIn('Content-Security-Policy',h)
    def test_route(self):
        body=json.dumps(dict(graph=demo_graph(),start='gate',goal='library',policy={'profile':'wheelchair'}))
        status,data,_=self.call('POST','/api/route',body,{'Content-Type':'application/json'});self.assertEqual(status,200);self.assertEqual(json.loads(data)['distance_m'],670)
    def test_malformed(self):
        for body in ['{','null','{}','{"graph":[]}', '[]']:
            status,_,_=self.call('POST','/api/route',body,{'Content-Type':'application/json'});self.assertEqual(status,400)
    def test_origin(self):
        self.assertEqual(self.call('POST','/api/route','{}',{'Content-Type':'application/json','Origin':'https://example.org'})[0],403)
    def test_host(self):
        self.assertEqual(self.call('GET','/',headers={'Host':'example.org'})[0],403)
    def test_content_type(self):
        self.assertEqual(self.call('POST','/api/route','{}',{'Content-Type':'text/plain'})[0],415)
    def test_not_found(self):
        self.assertEqual(self.call('GET','/../LICENSE')[0],404)
    def test_body_limit(self):
        self.assertEqual(self.call('POST','/api/route','',{'Content-Type':'application/json','Content-Length':str(9*1024*1024)})[0],413)
