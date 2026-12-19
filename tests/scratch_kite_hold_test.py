from tests.debug import ROOT,Server,Thread,sync_playwright
import tempfile,json,sys,statistics,hashlib
frames=9
assert 3<=frames<=500
name=sys.argv[1] if len(sys.argv)>1 else 'kite-after'
assert name.isidentifier() or name.replace('-','_').isidentifier()
from pathlib import Path
out=ROOT/'out/scratch-vm';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 s=Server(Path(tmp),0);Thread(target=s.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 p=browser.new_page(viewport={'width':1600,'height':960});p.goto(s.url+'/scratch');p.wait_for_function('window.compilerReady===true',timeout=25000)
 p.evaluate('vm.setCompilerOptions({enabled:true})')
 assert p.evaluate("typeof BlockCPU==='undefined'")
 data=(ROOT/'out/kite/Kite.exe').read_bytes()
 p.evaluate('hex=>lab.start(hex)',data.hex())
 p.wait_for_function("lab.get('blits')>=2",timeout=10000)
 import io,base64
 from PIL import Image
 def loc():return p.evaluate("[lab.get('blits'),lab.get('steps'),lab.list('events').length/3,lab.get('status'),lab.get('error')]")
 def sample():
  data=p.evaluate('''()=>new Promise(ok=>{const r=vm.runtime.renderer;r.requestSnapshot(ok);vm.runtime.requestRedraw();r.draw()})''')
  im=Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
  # Red patrol on platform 2 is independent of keyboard motion. The first platform stays in view.
  patch=im.crop((690,415,825,501));pixels=[i%patch.width for i,(r,g,b) in enumerate(patch.getdata()) if r>180 and g<150 and b<150]
  assert pixels, 'missing patrol';return loc()+[round(sum(pixels)/len(pixels),1)]
 def hold(key,code):
  p.keyboard.down(key)
  p.evaluate('''([key,code])=>{window.repeatId=setInterval(()=>window.dispatchEvent(new KeyboardEvent('keydown',{key,keyCode:code,repeat:true,bubbles:true})),18)}''',[key,code])
  samples=[]
  try:
   for i in range(7):p.wait_for_timeout(105);samples.append(sample())
  finally:p.evaluate('clearInterval(window.repeatId)');p.keyboard.up(key)
  p.wait_for_timeout(180);print(key,samples,flush=True)
  assert samples[-1][0]-samples[0][0]>=5 and len({s[5] for s in samples})>=3,samples
  assert not any(s[4] for s in samples) and loc()[2]==0 and p.evaluate('lab.list("heldKeys").length===0')
  return samples
 result={'initial':loc(),'right':hold('d',68),'released':loc(),'left':hold('ArrowLeft',37),'final':loc()}
 p.keyboard.down('ArrowRight');p.wait_for_timeout(100);p.evaluate("window.dispatchEvent(new Event('blur'))");p.wait_for_function("lab.list('heldKeys').length===0&&lab.list('events').length===0",timeout=3000);p.keyboard.up('ArrowRight')
 p.keyboard.press('Escape');p.wait_for_function("lab.get('status')==='exited'",timeout=5000);assert p.evaluate("lab.get('exitCode')===0")
 result['blur_and_exit']=True;(out/(name+'.json')).write_text(json.dumps(result,indent=2));print('PASS hold')
 browser.close();s.shutdown()
