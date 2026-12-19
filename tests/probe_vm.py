from tests.debug import *
from pathlib import Path
import tempfile,shutil,io
from PIL import Image
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 base=Path(td).resolve();(base/'files').mkdir();(base/'out').mkdir();shutil.copyfile('examples/demo.cpp',base/'files/main.cpp');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
 try:
  page=open_editor(browser,s);page.evaluate('vm.greenFlag()');page.wait_for_timeout(1300);print(page.evaluate('[lab.cpu?.status,lab.cpu?.output,lab.terminal.drawn,lab.terminal.visible,document.querySelector("#vm-status").textContent]'));page.screenshot(path='out/vm-screen.png');print(page.evaluate('Array.from(document.querySelectorAll("canvas")).map(x=>[x.className,x.width,x.height])'))
 finally:browser.close();s.shutdown()
