from tests.debug import ROOT,Server,Thread,sync_playwright
from tests.bmp_test import bmp,source_image
import hashlib,json,sys,statistics,tempfile
from pathlib import Path
out=ROOT/'out/scratch-vm';out.mkdir(exist_ok=True)
name=sys.argv[1] if len(sys.argv)>1 else 'current'
assert name.isidentifier() and name not in ('base','round2'), 'Choose a new report name; base is the frozen pre-optimization reference'
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
 s=Server(Path(tmp),0);Thread(target=s.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 p=browser.new_page(viewport={'width':1600,'height':960});p.goto(s.url+'/scratch');p.wait_for_function('window.compilerReady===true',timeout=25000)
 p.evaluate('vm.setCompilerOptions({enabled:true})')
 assert p.evaluate("typeof BlockCPU==='undefined'")
 report={}
 for key,src,assets in [('tools41/wc','a bb c\n'*500,{}),('json43/JsonPress','['+','.join(['{"a":1234,"b":false}']*40)+']',{}),('bmp44/PixelMill',None,{'input.bmp':bmp(source_image(16,16)).hex()})]:
  data=(ROOT/'out'/(key+'.exe')).read_bytes();trials=[];meta={}
  if name.startswith('same6'):
   data=(out/'round5-images'/(key.split('/')[0]+'.exe')).read_bytes()
  if name.startswith('same5'):
   data=(out/'round4-images'/(key.split('/')[0]+'.exe')).read_bytes()
  if name.startswith('same4'):
   data=(out/'round3-images'/(key.split('/')[0]+'.exe')).read_bytes()
  if name.startswith('optimized'):
   import subprocess,struct
   source=ROOT/'examples'/key.split('/')[0]/('wc.cpp' if key=='tools41/wc' else 'main.cpp')
   (base/'files/main.cpp').write_bytes(source.read_bytes())
   p.evaluate('vm.greenFlag()')
   p.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||lab.get('status')==='input'||lab.get('status')==='fault'||lab.get('status')==='exited'&&lab.get('image')!==window.prevImage",timeout=45000)
   p.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||lab.get('image')!==window.prevImage&&lab.get('load')===''&&['input','exited','fault'].includes(lab.get('status'))",timeout=45000)
   print(key,p.evaluate("[lab.vars['v状态'].value,lab.get('status'),lab.get('error'),lab.vars['v栈消除'].value]"),flush=True)
   assert p.evaluate("lab.vars['v栈消除'].value>0&&String(lab.vars['v状态'].value).startsWith('成功')")
   image=(base/'out/main.exe').read_bytes();assert p.evaluate('window.prevImage=lab.get("image")')==image.hex()
   # Read VirtualSize of the .text section, not the padded file length.
   def textsize(buf):
    pe=struct.unpack_from('<I',buf,60)[0];pos=pe+24+struct.unpack_from('<H',buf,pe+20)[0]+40
    assert buf[pos:pos+5]==b'.text';return struct.unpack_from('<I',buf,pos+8)[0]
   meta=dict(frame_cmp=p.evaluate("lab.vars['v帧比较'].value"),operands=p.evaluate("lab.vars['v直接操作数'].value"),folded=p.evaluate("lab.vars['v负常量折叠'].value"),direct=p.evaluate("lab.vars['v直接分支'].value"),registers=p.evaluate("lab.vars['v寄存消除'].value"),old_bytes=textsize(data),new_bytes=textsize(image),peepholes=p.evaluate("lab.vars['v栈消除'].value"))
   assert meta['new_bytes']<meta['old_bytes'];data=image
   folder=out/('round6-images' if name.startswith('optimized6') else 'round5-images' if name.startswith('optimized5') else 'round4-images' if name.startswith('optimized4') else 'optimized');folder.mkdir(exist_ok=True)
   (folder/(source.parent.name+'.exe')).write_bytes(data);(folder/(source.parent.name+'.s')).write_bytes((base/'files/main.s').read_bytes())
   with tempfile.TemporaryDirectory() as run_dir:
    cwd=Path(run_dir)
    for file,hexdata in assets.items():(cwd/file).write_bytes(bytes.fromhex(hexdata))
    native=subprocess.run([str(base/'out/main.exe')],cwd=cwd,input=(src or '').encode(),capture_output=True,timeout=8)
    assert native.returncode==0,(native.returncode,native.stdout[:60]);native_files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in cwd.glob('*.bmp')}
    native_stdout=hashlib.sha256(native.stdout.replace(b'\r\n',b'\n')).hexdigest()
  for j in range(7):
   p.evaluate('bp=>lab.set("breakpoint",bp)',1 if j==0 else 0)
   result=p.evaluate('''async ([hex,src,assets])=>{
    await lab.start(hex,assets);const start=performance.now(),rt=vm.runtime;let prev=0,elapsed=0,fed=false;
    return await new Promise((resolve,reject)=>{
     function begin(){prev=performance.now()}
     function end(){let now=performance.now();elapsed+=now-prev;
      if(lab.get('load')!=='')return;
      const st=lab.get('status');if(st==='input'&&!fed&&src!==null){lab.feed(src,true);fed=true;return}
      if(st==='exited'||st==='fault'||now-start>30000){rt.off('BEFORE_EXECUTE',begin);rt.off('AFTER_EXECUTE',end);
       resolve({ms:now-start,active:elapsed,steps:lab.get('steps'),status:st,error:lab.get('error'),exit:lab.get('exitCode'),output:lab.get('output'),files:lab.files(),regs:lab.list('reg').slice(),words:lab.list('words').slice(),mem:lab.list('mem').slice(),slotHits:lab.get('slotHits'),blocks:lab.get('blockRuns'),fused:lab.get('fused'),hits:lab.get('cacheHits')})}}
     rt.on('BEFORE_EXECUTE',begin);rt.on('AFTER_EXECUTE',end);
     setTimeout(()=>reject(Error('no runtime events')),35000);
    })}''',[data.hex(),src,assets]);assert result['status']=='exited' and result['exit']==0,str(result)[:300]
   signature=dict(exe=hashlib.sha256(data).hexdigest(),steps=result['steps'],stdout=hashlib.sha256(result['output'].encode()).hexdigest(),files={k:hashlib.sha256(bytes.fromhex(v)).hexdigest() for k,v in result['files'].items()})
   if not j:
    ref=signature;cpu={k:result[k] for k in ('regs','words','mem')};assert result['fused']==0
   else:
    for k in cpu:assert cpu[k]==result[k],(key,k)
    assert result['fused']>0
   assert signature==ref
   if j>1:trials.append([round(result['ms'],2),round(result['active'],2)])
  stats=dict(**ref,**meta,slot_hits=result['slotHits'],block_runs=result['blocks'],debug_match=True,trials_ms=trials,wall_ms=statistics.median(x[0] for x in trials),active_ms=statistics.median(x[1] for x in trials),fused=result['fused'],hits=result['hits']);report[key]=stats
  print(key,stats['steps'],stats['wall_ms'],stats['active_ms'],trials,flush=True)
  if (out/'throughput-base.json').exists():
   old=json.loads((out/('throughput-optimized5pre6.json' if name.startswith(('same6','optimized6')) else 'throughput-optimized4pre5.json' if name.startswith(('same5','optimized5')) else 'throughput-optimized_pre4.json' if name.startswith(('same4','optimized4')) else 'throughput-base.json')).read_text())[key]
   if meta:
    assert ref['steps']<old['steps'] and native_files==ref['files']==old['files'] and native_stdout==ref['stdout']==old['stdout'],(key,native_files,ref,old)
    stats['windows_match']=True
   else:assert all(old[k]==v for k,v in ref.items()),key
 (out/('throughput-'+name+'.json')).write_text(json.dumps(report,indent=2))
 browser.close();s.shutdown()
