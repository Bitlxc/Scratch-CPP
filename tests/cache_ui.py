from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from tests.fetch import *
import sys
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**k): super().__init__(*a,directory='turbowarp',**k)
 def log_message(self,*a): pass
 def do_GET(self):
  if self.path.startswith('/editor'):
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write((root/'editor').read_bytes());return
  p=self.path.split('?')[0];
  if '..' not in p and not (root/p.lstrip('/')).exists() and not p.endswith('sw.js'): download(p)
  super().do_GET()
if __name__=='__main__':
 s=ThreadingHTTPServer(('127.0.0.1',18746),Handler);Thread(target=s.serve_forever,daemon=True).start()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge');p=browser.new_page(locale='zh-CN',service_workers='block');p.on('pageerror',lambda e: print(str(e)[:250]));p.on('console',lambda m:print(m.text[:150]) if m.type=='error' else None);p.goto('http://127.0.0.1:18746/editor',timeout=90000);p.wait_for_timeout(6000);print(p.evaluate('[document.body.innerText.slice(0,150), !!window.vm, Object.keys(window).filter(k=>/scratch|vm|warp/i.test(k))]'));browser.close()
