from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from threading import Lock
import json, re, tempfile, mimetypes, sys, webbrowser, hashlib
ROOT=Path(__file__).resolve().parent
UI=ROOT/'turbowarp'
def file_path(base,name):
 if not re.fullmatch(r'[\w-]{1,80}\.(?:cpp|hpp|obj|sbo|txt|json|csv|s|log)',name) or re.match(r'(?i)(?:con|prn|aux|nul|com\d|lpt\d)\.',name):raise ValueError('文件名或扩展名不允许')
 d=base/'files';p=d/name
 if d.resolve()!=d or p.resolve().parent!=d or p.is_symlink():raise ValueError('路径不允许')
 return p
def write(path,data):
 if len(data)>524288:raise ValueError('超过 512 KiB')
 with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:f.write(data)
 Path(f.name).replace(path)
class Server(ThreadingHTTPServer):
 def __init__(self,base=ROOT,port=18746):
  self.base=base;self.lock=Lock();super().__init__(('127.0.0.1',port),Handler);self.host='127.0.0.1:'+str(self.server_port);self.url='http://'+self.host
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def send(self,data,kind='application/json',code=200):
  self.send_response(code);self.send_header('Content-Type',kind);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_GET(self):
  if self.headers.get('Host')!=self.server.host:return self.send_error(403)
  path=self.path.split('?')[0]
  if path=='/sw.js':return self.send(b'','application/javascript')
  if path=='/scratch':
   html=(UI/'editor').read_bytes().replace(b'</body>',b'<script src="/scratch_ui.js"></script><script src="/local.js"></script></body>');return self.send(html,'text/html; charset=utf-8')
  if path in ['/','/editor']:return self.send(b'<meta http-equiv=refresh content=0;url=/scratch>', 'text/html')
  if path in ['/ScratchVM.sb3','/scratch_ui.js','/local.js']:p=ROOT/path[1:]
  else:
   p=(UI/path.lstrip('/')).resolve()
   if UI not in p.parents or not p.is_file():return self.send(b'','text/plain',404)
  self.send(p.read_bytes(),'application/javascript; charset=utf-8' if p.suffix=='.js' else mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
 def do_POST(self):
  if self.headers.get('Host')!=self.server.host or self.headers.get('Origin')!=self.server.url or self.headers.get('X-Scratch-IO')!='1':return self.send_error(403)
  try:
   n=int(self.headers['Content-Length']);base=self.server.base
   if not 0<n<3200000:raise ValueError('请求大小无效')
   req=json.loads(self.rfile.read(n));result=''
   with self.server.lock:
    p=file_path(base,req.get('file','main.s'))
    if self.path in ('/getbytes','/putbytes'):
     if p.suffix!='.obj':raise ValueError('仅支持 obj')
     if self.path=='/getbytes':
      if p.stat().st_size>524288:raise ValueError('目标文件过大')
      result=p.read_bytes().hex()
     else:write(p,bytes.fromhex(req['hex']))
    elif self.path=='/optional' and not p.exists():result=''
    elif self.path in ('/read','/optional'):
     if p.stat().st_size>524288:raise ValueError('超过 512 KiB')
     result=p.read_text(encoding='utf-8-sig')
    elif self.path=='/write':write(p,req['text'].encode())
    elif self.path=='/binary':
     src=file_path(base,req.get('root','main.cpp')).read_text(encoding='utf-8-sig')
     if src!=req['src']:raise ValueError('源码已变化，请重新编译')
     data=bytes.fromhex(req['hex'])
     if (base/'out').resolve()!=base/'out':raise ValueError('输出路径无效')
     write(base/'out'/'main.exe',data)
     write(base/'out'/'main.sha256',hashlib.sha256(src.encode()).hexdigest().encode())
    else:raise ValueError('未知操作')
   self.send(json.dumps({'value':result}).encode())
  except Exception as e:self.send(json.dumps({'error':str(e)}).encode(),code=400)
if __name__=='__main__':
 for sub in ('files','out'): (ROOT/sub).mkdir(exist_ok=True)
 server=Server(port=0)
 url=server.url+'/scratch'
 print('Scratch C++  |  '+url, flush=True)
 print('Keep this window open. Press Ctrl+C to stop.', flush=True)
 if '--open' in sys.argv: webbrowser.open(url)
 try: server.serve_forever()
 except KeyboardInterrupt: pass
 finally: server.server_close()
