"""Loopback-only HTTP demo; intentionally not a production web server."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from .core import Graph, Policy, ValidationError, record, route
from .demo import demo_graph

MAX_BODY = 8 * 1024 * 1024
STATIC = {'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}

def solve(payload):
    record(payload,{'graph','start','goal','policy','closed','algorithm'},{'graph','start','goal'},'request')
    p = payload.get('policy',{})
    record(p,{'profile','max_slope_pct','min_width_m','allow_unknown'},set(),'policy')
    return route(Graph.from_dict(payload['graph']),payload['start'],payload['goal'],Policy(**p),closed=payload.get('closed',[]),algorithm=payload.get('algorithm','astar'))

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, mime='application/json; charset=utf-8'):
        if not isinstance(data,bytes):
            data = json.dumps(data,allow_nan=False,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def local_host(self):
        allowed = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        if self.server.server_port == 80:
            allowed.update({'127.0.0.1','localhost'})
        return self.headers.get('Host') in allowed

    def do_GET(self):
        if not self.local_host():
            return self.reply(403,{'error':'invalid host'})
        if self.path in STATIC:
            filename,mime = STATIC[self.path]
            self.reply(200,files('accessroute').joinpath('web',filename).read_bytes(),mime)
        elif self.path == '/api/demo':
            self.reply(200,demo_graph())
        elif self.path == '/api/health':
            self.reply(200,{'status':'ok','version':'0.1.0'})
        else:
            self.reply(404,{'error':'not found'})

    def do_POST(self):
        if not self.local_host():
            return self.reply(403,{'error':'invalid host'})
        if self.path != '/api/route':
            return self.reply(404,{'error':'not found'})
        if self.headers.get('Origin') not in (None,f'http://{self.headers.get("Host")}'):
            return self.reply(403,{'error':'cross-origin request rejected'})
        if self.headers.get_content_type() != 'application/json':
            return self.reply(415,{'error':'application/json required'})
        try:
            size = int(self.headers.get('Content-Length','-1'))
        except ValueError:
            return self.reply(400,{'error':'invalid content length'})
        if not 0 <= size <= MAX_BODY:
            return self.reply(413,{'error':'body missing or too large'})
        try:
            self.connection.settimeout(10)
            payload = json.loads(self.rfile.read(size))
            result = solve(payload)
        except (ValidationError,ValueError,TypeError,RecursionError,UnicodeError,TimeoutError) as exc:
            return self.reply(400,{'error':str(exc)[:300] or 'invalid input'})
        self.reply(200,result)


def serve(port=8765):
    with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server:
        print(f'AccessRoute: http://127.0.0.1:{server.server_port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
