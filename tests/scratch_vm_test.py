from tests.debug import ROOT, Server, Thread, sync_playwright
from tests.bmp_test import bmp,source_image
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
  assert ev("['rax','rcx','rsp','rbp'].every((n,i)=>lab.get(n)===lab.list('reg')[[0,1,4,5][i]])"),state()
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
 ev('vm.greenFlag()');check('greenFlag','Hello blocks\n');snap('terminal')
 for f in ['semantics46/ControlFlow','types47/Types','pointers48/Pointers']:
  load(f);data=json.loads((ROOT/'out'/f.split('/')[0]/'report.json').read_text())['checks']
  check(f,''.join(str(t['expected'])+'\n' for t in data.values()))
 for f,src,out in [('tools41/wc','a bb\nc\n','2 3 7\n'),('csv42/CsvToJsonl','x,y\na,2\n','["x","y"]\n["a","2"]\n'),('json43/JsonPress',' { "a": 3 }','{"a":3}\n')]:
  load(f);feed(src);check(f,out)
 load('db45/PocketDB');feed('P 1 42\nC\nQ\n');check('commit','READY 0 0\nINSERT\nCOMMIT 1\n')
 load('tools41/wc');status('input');assert ev('lab.list("files").length')==0
 load('db45/PocketDB');feed('G 1\nQ\n');check('restart','READY 1 1\n42\n')
 load('bmp44/PixelMill',{'input.bmp':bmp(source_image(3,2)).hex()});status('exited');print(state());assert state()['exitCode']==0
 images={k:hashlib.sha256(bytes.fromhex(v)).hexdigest() for k,v in ev('lab.files()').items() if k!='input.bmp'}
 assert images==json.loads((ROOT/'out/bmp44/report.json').read_text())['cases']['3x2']['images'],images
 report['cases']['bmp']=images
 load('window/Window');status('window');click(100,80);wait("lab.get('output').includes('CLICK')");snap('window');click(742,-20);status('dialog');snap('dialog');page.keyboard.press('n');status('window');page.keyboard.press('Escape');status('dialog');page.keyboard.press('y');check('window','CLICK\nKEEP\nDESTROY\n',23)
 load('dialog/Dialog');status('dialog');page.keyboard.press('y');wait("lab.get('dialogTitle')==='Launch'");page.keyboard.press('Enter');check('dialog','LAUNCH',6)
 load('calc/Calc');status('window');click(66,80);page.keyboard.press('Backspace');page.keyboard.press('5');click(84,182);wait("lab.list('caption').includes(31)||lab.list('caption').includes('31')");snap('calc');click(704,-20);check('calc')
 load('paint/Paint');status('window');snap('paint')
 points=ev('''()=>{const r=vm.runtime.renderer.canvas.getBoundingClientRect();return [120,320].map(x=>[r.x+(640+lab.get('ox')+x)*r.width/1280,r.y+(360-lab.get('oy')+200)*r.height/720])}''')
 page.mouse.move(*points[0]);page.mouse.down();page.mouse.move(*points[1],steps=6);page.mouse.up()
 wait("lab.get('presented')>1&&lab.get('captured')===0&&lab.list('rawEvents').length===0&&lab.list('events').length===0&&lab.get('status')==='window'");snap('paint-drag')
 px,py=ev("[640+lab.get('ox')+220,360-lab.get('oy')+200]")
 with Image.open(OUT/'paint.png') as before, Image.open(OUT/'paint-drag.png') as after:
  assert before.getpixel((px,py))!=after.getpixel((px,py)), 'drag did not draw'
 click(ev("lab.get('ww')")-17,-17);check('paint')
 load('glow/Glow');status('window');assert state()['blits']>0;snap('blit');click(982,-18);check('blit')
 load('kite/Kite');wait("lab.get('blits')>=2");snap('mask');click(982,-16);check('maskTimer');assert ev('lab.list("mask").length===0')
 # Stop on pop rcx in a cached push/mov/push/pop/pop after a warm loop.
 load('tools41/wc');status('input');ev("lab.feed('ab',false)")
 wait("lab.get('status')==='input'&&lab.get('inputAt')===2&&lab.get('fused')>0")
 asm=(ROOT/'out/tools41/wc.s').read_text(encoding='utf8')
 pop_addr=int(asm.split('mov eax, 10\n',1)[1].splitlines()[1].split()[0])
 ev("bp=>{lab.set('breakpoint',bp);lab.feed('c',true)}",pop_addr);status('paused')
 assert state()['pc']==pop_addr
 n=state()['steps'];ev('document.querySelector("#vm-step").click()');wait('lab.get("steps")==='+str(n+1));assert state()['pc']==pop_addr+1
 ev('lab.set("breakpoint",0);document.querySelector("#vm-run").click()');check('insideFusion','0 1 3\n')
 ev('lab.set("breakpoint",8192)');load('tools41/wc');status('paused');ev('document.querySelector("#vm-step").click()');wait("lab.get('steps')===1 && lab.get('status')==='paused'");ev('document.querySelector("#vm-run").click()');feed('');check('step','0 0 0\n')
 load('tools41/wc');status('paused');ev('lab.set("breakpoint",0)');ev('document.querySelector("#vm-run").click()');status('input');ev('document.querySelector("#vm-pause").click()');status('paused');ev('document.querySelector("#vm-run").click()');feed('hello');check('pauseResume','0 1 5\n')
 ev("lab.start('00')");page.wait_for_function("lab.get('status')==='fault'");assert ev('lab.get("error")')
 (base/'files/main.cpp').write_text('#include <iostream>\nint main(){std::cout<<"Hello 0 你好"<<std::endl;return 0;}',encoding='utf8')
 ev('vm.greenFlag()');page.wait_for_function("lab.get('status')==='exited'&&lab.get('output').startsWith('Hello 0')",timeout=18000);check('utf8','Hello 0 你好\n');snap('utf8')
 with zipfile.ZipFile(ROOT/'BlockVM-only.sb3') as pack:
  solo=json.loads(pack.read('project.json'));assert solo['extensions']==['pen'] and not solo['targets'][0]['blocks']
 # Start a fresh TurboWarp editor with all custom scripts removed.
 bare=browser.new_page();bare.on('pageerror',lambda e:errors.append(str(e)))
 bare.route('**/scratch',lambda route: route.fulfill(content_type='text/html; charset=utf-8',body=(ROOT/'turbowarp/editor').read_bytes()))
 bare.goto(s.url+'/scratch');bare.wait_for_function('window.vm&&vm.runtime.getTargetForStage()&&window.ScratchBlocks')
 bare.evaluate('async b=>{await vm.loadProject(Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer);vm.setStageSize(1280,720);vm.greenFlag()}',base64.b64encode((ROOT/'BlockVM-only.sb3').read_bytes()).decode())
 bare.wait_for_function("vm.runtime.getTargetForStage().variables['vVM.status'].value==='exited'",timeout=20000)
 raw=bare.evaluate("['output','steps','exitCode'].map(n=>vm.runtime.getTargetForStage().variables['vVM.'+n].value)")
 assert raw==[report['cases']['pointers48/Pointers']['output'],709,0],raw
 assert bare.evaluate("['lab','ScratchPanel','BlockCPU','PenDebugger'].every(k=>typeof window[k]==='undefined')")
 report['cases']['standalone']=dict(steps=raw[1],exitCode=raw[2],extensions=['pen'])
 assert not errors,errors
 (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print('PASS',len(report['cases']))
 browser.close();s.shutdown()
