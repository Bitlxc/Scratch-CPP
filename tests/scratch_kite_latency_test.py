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
 p.evaluate('''()=>{
 const r=vm.runtime.renderer,c=document.createElement('canvas');c.width=320;c.height=60;
 const ctx=c.getContext('2d',{willReadFrequently:true}),draw=r.draw.bind(r);
 window.samples=[];window.keysAt=[];let prev=-1;
 for(const type of ['keydown','keyup'])window.addEventListener(type,e=>{if(['a','d'].includes(e.key))keysAt.push({key:e.key,type,t:performance.now(),q:lab.list('events').length/3})},true);
 r.draw=function(...a){const result=draw(...a),f=lab.get('blits');
 if(f>0&&f!==prev){prev=f;ctx.drawImage(r.canvas,140,474,320,60,0,0,320,60);let buf=ctx.getImageData(0,0,320,60).data,n=0,s=0;
 for(let i=0;i<buf.length;i+=4)if(buf[i]>235&&buf[i+1]>165&&buf[i+1]<195&&buf[i+2]<110){s+=(i/4)%320;n++}
 if(n>50)samples.push({f,x:Math.round(s/n),t:performance.now()})}return result};
 window.mouseNoise=()=>{const box=r.canvas.getBoundingClientRect();for(let i=0;i<28;i++)r.canvas.dispatchEvent(new PointerEvent('pointermove',{clientX:box.left+box.width*(.3+i*.01),clientY:box.top+box.height*.5,bubbles:true}))}
 }''')
 def trial(noise):
  p.evaluate('s=>{samples.length=0;keysAt.length=0;return lab.start(s)}',data.hex());p.wait_for_function("samples.length>=3",timeout=5000)
  if noise:p.evaluate('mouseNoise()')
  p.keyboard.down('d');p.wait_for_function('samples.at(-1).x>samples[0].x+5',timeout=4500)
  p.wait_for_timeout(140);p.keyboard.up('d');p.keyboard.down('a');p.wait_for_function('samples.at(-1).x<samples.at(-2).x-5',timeout=4000)
  p.keyboard.up('a');p.wait_for_timeout(290)
  frames,keys=p.evaluate('[samples,keysAt]');lat=[]
  for event in (keys[0],keys[2]):
   direction=1 if event['key']=='d' else -1
   lat.append(round(next(y['t'] for x,y in zip(frames,frames[1:]) if y['t']>=event['t'] and (y['x']-x['x'])*direction>5)-event['t'],1))
  pos=[v['x'] for v in frames if v['t']>=keys[-1]['t']];assert len(pos)>=2
  return dict(press=lat[0],reverse=lat[1],stop_delta=abs(pos[-1]-pos[0]),queued=keys[0]['q'],positions=[x['x'] for x in frames])
 report={}
 for mode in ['quiet','mouse']:
  trials=[trial(mode=='mouse') for _ in range(3)];report[mode]=dict(trials=trials,press=statistics.median(t['press'] for t in trials),reverse=statistics.median(t['reverse'] for t in trials))
  print(mode,[(t['press'],t['reverse'],t['stop_delta'],t['queued']) for t in trials],flush=True)
 (out/(name+'.json')).write_text(json.dumps(report,indent=2));browser.close();s.shutdown()
