from tests.debug import ROOT,Server,Thread,sync_playwright
from tests.bmp_test import bmp,source_image
import hashlib,json,sys,statistics,tempfile
from pathlib import Path
out=ROOT/'out/scratch-vm';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
 s=Server(Path(tmp),0);Thread(target=s.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 versions=[out/'round7-vm.sb3', ROOT/'ScratchVM.sb3']
 pages=[]
 for project in versions:
  p=browser.new_page(viewport={'width':1600,'height':960})
  def serve_project(path):
   def send(route):route.fulfill(body=path.read_bytes(),content_type='application/octet-stream')
   return send
  p.route('**/ScratchVM.sb3',serve_project(project))
  with p.expect_response(lambda r:r.url.endswith('/ScratchVM.sb3'),timeout=20000) as loaded:
   p.goto(s.url+'/scratch')
  assert loaded.value.body()==project.read_bytes()
  p.wait_for_function('window.compilerReady===true',timeout=25000)
  p.evaluate('vm.setCompilerOptions({enabled:true})');assert p.evaluate("typeof BlockCPU==='undefined'")
  pages.append(p)
 report={'sb3':[hashlib.sha256(f.read_bytes()).hexdigest() for f in versions],'cases':{}}
 assert report['sb3'][0]!=report['sb3'][1]
 for key,src,assets in [('json43','['+','.join(['{"a":1234,"b":false}']*320)+']',{}),('tools41','a bb c\n'*2100,{}),('bmp44',None,{'input.bmp':bmp(source_image(36,36)).hex()})]:
  data=(out/'round6-images'/(key+'.exe')).read_bytes();times=[[],[]];ref=None
  for cycle in range(8):
   for idx in ([0,1] if cycle%2==0 else [1,0]):
    p=pages[idx];p.bring_to_front()
    result=p.evaluate('''async ([hex,src,assets])=>{
     await lab.start(hex,assets);const start=performance.now(),rt=vm.runtime;let prev=0,elapsed=0,fed=false;
     return await new Promise((resolve,reject)=>{
      function begin(){prev=performance.now()}
      function end(){let now=performance.now();elapsed+=now-prev;
       if(lab.get('load')!=='')return;
       const st=lab.get('status');if(st==='input'&&!fed&&src!==null){lab.feed(src,true);fed=true;return}
       if(st==='exited'||st==='fault'||now-start>30000){rt.off('BEFORE_EXECUTE',begin);rt.off('AFTER_EXECUTE',end);
        resolve({ms:now-start,active:elapsed,steps:lab.get('steps'),status:st,error:lab.get('error'),exit:lab.get('exitCode'),output:lab.get('output'),files:lab.files(),flags:lab.get('flags'),carry:lab.get('carry'),xmm:lab.list('xmm').slice(),regs:lab.list('reg').slice(),words:lab.list('words').slice(),mem:lab.list('mem').slice(),slotHits:lab.get('slotHits'),blocks:lab.get('blockRuns'),fused:lab.get('fused'),hits:lab.get('cacheHits')})}}
      rt.on('BEFORE_EXECUTE',begin);rt.on('AFTER_EXECUTE',end);
      setTimeout(()=>reject(Error('no runtime events')),35000);
     })}''',[data.hex(),src,assets]);assert result['status']=='exited' and result['exit']==0,str(result)[:300]
    if idx==1:
     assert p.evaluate("['rax','rcx','rsp','rbp'].every((n,i)=>lab.get(n)===lab.list('reg')[[0,1,4,5][i]])"),key
    if key=='json43':assert json.loads(result['output'])==json.loads(src)
    state={k:result[k] for k in ('steps','output','files','regs','words','mem','flags','carry','xmm','exit')}
    if ref is None:ref=state
    assert state==ref,(key,idx,[k for k in state if state[k]!=ref[k]])
    if cycle:times[idx].append([round(result['ms'],2),round(result['active'],2)])
  summary=dict(steps=ref['steps'],wall_ms=[statistics.median(t[0] for t in a) for a in times],active_ms=[statistics.median(t[1] for t in a) for a in times],exe_sha256=hashlib.sha256(data).hexdigest(),state_equal=True)
  print(key,summary,flush=True);summary['trials']=times;report['cases'][key]=summary
  (out/'round8-pairs.json').write_text(json.dumps(report,indent=2))
 browser.close();s.shutdown()
