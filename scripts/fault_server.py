"""Private QA only: return controlled evidence failures without modifying files."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/'site'),**kw)
 def do_GET(self):
  mode=(R/'analysis/fault-mode.txt').read_text().strip()
  if (self.path.split('?')[0]=='/data.json' and mode=='404') or (self.path.split('?')[0]=='/source.json' and mode=='source404'):self.send_error(404);return
  if (self.path.split('?')[0]=='/data.json' and mode=='checksum') or (self.path.split('?')[0]=='/source.json' and mode=='sourcechecksum'):
   b=b'{"corrupted":true}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  super().do_GET()
ThreadingHTTPServer(('127.0.0.1',4779),Handler).serve_forever()
