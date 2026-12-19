from tests.debug import ROOT, Server, Thread, sync_playwright
from tests.bmp_test import bmp,source_image
import subprocess
import tempfile,json,base64,hashlib,zipfile,io
from pathlib import Path
from PIL import Image
OUT=ROOT/'out/scratch-vm'
OUT.mkdir(exist_ok=True)
report={'cases':{}}
with zipfile.ZipFile(ROOT/'ScratchVM.sb3') as z:
 doc=json.loads(z.read('project.json'))
 sprite=next(t for t in doc['targets'] if t['name']=='Block VM')
 ops=[b['opcode'] for b in sprite['blocks'].values()]
 assert all(x.startswith(('event_','motion_','data_','control_','operator_','procedures_','argument_','sensing_','pen_')) for x in ops),set(ops)
 assert not any(b['opcode']=='localio_launch' for t in doc['targets'] for b in t['blocks'].values())
 report.update(blocks=len(ops),procedures=ops.count('procedures_definition'),pen_blocks=sum(x.startswith('pen_') for x in ops))
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();(base/'files/main.cpp').write_text('#include <iostream>\nint main(){std::cout<<"Hello blocks"<<std::endl;return 0;}')
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page(viewport={"width":1600,"height":960})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000)
 ev=page.evaluate
 ev('vm.setCompilerOptions({enabled:true})')
 assert ev("typeof BlockCPU==='undefined'&&typeof PenDebugger==='undefined'&&!performance.getEntriesByType('resource').some(r=>/blockcpu.js|terminal.js/.test(r.name))")
 def state():return ev("Object.fromEntries(['pc','error','status','steps','api','output','exitCode','win','title','blits','revision'].map(n=>[n,lab.get(n)]))")
 def wait(expr):
  try:page.wait_for_function("lab.get('load')==='' && (lab.get('status')==='fault'||("+expr+"))",timeout=30000)
  except Exception:print(state(),errors);raise
  assert state()['status']!='fault',state()
 def status(name):wait('lab.get("status")==='+json.dumps(name))
 def load(f,assets=None):
  data=(ROOT/'out'/(f+'.exe')).read_bytes()
  ev('([s,a])=>lab.start(s,a)',[data.hex(),assets or {}])
 def snap(name):
  data=ev('''()=>new Promise(ok=>{const r=vm.runtime.renderer;r.requestSnapshot(ok);vm.runtime.requestRedraw();r.draw()})''')
  im=Image.open(io.BytesIO(base64.b64decode(data.split(',')[1])));assert im.size==(1280,720) and len(im.getcolors(200000) or [])>=3
  im.save(OUT/(name+'.png'))
 def check(name,text='',rc=0):
  status('exited');st=state();print(name,st,flush=True)
  assert (st['exitCode'],st['output'])==(rc,text),(rc,text,st)
  assert ev("lab.list('handles').length===0&&lab.list('alloc').length===0"),ev("[lab.list('alloc'),lab.list('handles')]")
  report['cases'][name]=st
 def feed(text):
  status('input');ev('s=>lab.feed(s,true)',text)
 def click(x,y):
  X,Y=ev('''([x,y])=>{const r=vm.runtime.renderer.canvas.getBoundingClientRect();return [r.x+(640+lab.get('ox')+x)*r.width/1280,r.y+(360-lab.get('oy')+y)*r.height/720]}''',[x,y]);page.mouse.click(X,Y)
 for f in ['semantics46','types47','pointers48']:
  (base/'files/main.cpp').write_bytes((ROOT/'examples'/f/'main.cpp').read_bytes())
  ev("vm.greenFlag()")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||lab.get('image')!==window.oldImage&&lab.get('load')===''&&['exited','fault'].includes(lab.get('status'))",timeout=30000)
  assert ev("String(lab.vars['v状态'].value).startsWith('成功')"),ev("lab.vars['v状态'].value")
  assert ev('window.oldImage=lab.get("image")')==(base/'out/main.exe').read_bytes().hex()
  refs=json.loads((ROOT/'out'/f/'report.json').read_text(encoding='utf8'))['checks']
  text=''.join(str(i['expected'])+'\n' for i in refs.values())
  check(f,text)
  q=subprocess.run([base/'out/main.exe'],capture_output=True,cwd=base,timeout=5);assert q.returncode==0 and q.stdout.decode().replace('\r\n','\n')==text
  report['cases'][f].update(windows=True,checks=len(refs),peepholes=ev("lab.vars['v栈消除'].value"))
 assert not errors,errors
 (OUT/'round3-semantics.json').write_text(json.dumps(report,indent=2),encoding='utf8');browser.close();s.shutdown()
