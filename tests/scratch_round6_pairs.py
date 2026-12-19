from tests.debug import ROOT,Server,Thread,sync_playwright
from tests.bmp_test import bmp,source_image
import hashlib,json,sys,statistics,tempfile
from pathlib import Path
out=ROOT/'out/scratch-vm';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
 s=Server(Path(tmp),0);Thread(target=s.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 p=browser.new_page(viewport={'width':1600,'height':960});p.goto(s.url+'/scratch');p.wait_for_function('window.compilerReady===true',timeout=25000)
 p.evaluate('vm.setCompilerOptions({enabled:true})')
 assert p.evaluate("typeof BlockCPU==='undefined'")
 report={}
 key='json43';assets={};src='['+','.join(['{"a":1234,"b":false}']*320)+']'
 images=[(out/f'round{n}-images/json43.exe').read_bytes() for n in [5,6]]
 times=[[],[]];signatures=[None,None];steps=[0,0]
 for cycle in range(8):
  for idx in ([0,1] if cycle%2==0 else [1,0]):
   data=images[idx]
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
   assert json.loads(result['output'])==json.loads(src)
   sig=hashlib.sha256(result['output'].encode()).hexdigest()
   if signatures[idx] is None:signatures[idx]=sig
   assert sig==signatures[idx];steps[idx]=result['steps']
   if cycle:times[idx].append([round(result['ms'],2),round(result['active'],2)])
 assert signatures[0]==signatures[1]
 report=dict(steps=steps,wall_ms=[statistics.median(t[0] for t in a) for a in times],active_ms=[statistics.median(t[1] for t in a) for a in times],trials=times,items=320,output_sha256=signatures[0]);print(report)
 (out/'round6-json-pairs.json').write_text(json.dumps(report,indent=2));browser.close();s.shutdown()
