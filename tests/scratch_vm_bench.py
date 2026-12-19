from tests.debug import ROOT,Server,Thread,sync_playwright
import tempfile,json,sys,statistics,hashlib
frames=int(sys.argv[2]) if len(sys.argv)>2 else 9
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
 p.evaluate('''async hex=>{
 const rt=vm.runtime,r=rt.renderer;window.samples=[];const t=performance.now();
 const buf=document.createElement('canvas');buf.width=80;buf.height=40;const ctx=buf.getContext('2d',{willReadFrequently:true});
 const draw=r.draw.bind(r);r.draw=function(...args){const v=draw(...args);let n=lab.get('blits');if(lab.get('win')===1&&n>=0&&samples.length<5000){
 ctx.drawImage(r.canvas,140,166,960,480,0,0,80,40);let a=ctx.getImageData(0,0,80,40).data,ink=0,sky=0;
 for(let i=0;i<a.length;i+=4){if(a[i]<150&&a[i+1]<180&&a[i+2]<190)ink++;if(a[i+2]-a[i]>12)sky++}
 samples.push({t:Math.round(performance.now()-t),n,steps:lab.get('steps'),ink,sky,pc:lab.get('pc')});}return v};await lab.start(hex)}''',data.hex())
 p.wait_for_function("limit=>samples.some(x=>x.n>=limit)||lab.get('status')==='fault'",arg=frames,timeout=90000)
 samples=p.evaluate('samples');assert p.evaluate("lab.get('error')")==''
 times={}
 for x in samples:times.setdefault(x['n'],x['t'])
 gaps=[times[i]-times[i-1] for i in range(2,frames+1)]
 view=[x for x in samples if 1<=x['n']<frames]
 report=dict(sha256=hashlib.sha256(data).hexdigest(),first_ms=times[1],median_ms=statistics.median(gaps),gaps_ms=gaps,draws=len(view),white=sum(x['sky']<50 for x in view),min_sky=min(x['sky'] for x in view),max_sky=max(x['sky'] for x in view),steps=samples[-1]['steps'])
 report.update(frames=frames,cache_hits=p.evaluate("lab.get('cacheHits')"),cache_misses=p.evaluate("lab.get('cacheMisses')"))
 print(report);report['samples']=samples
 (out/(name+'.json')).write_text(json.dumps(report,indent=2));browser.close();s.shutdown()
 assert report['white']==0 and report['min_sky']>2000, 'Kitepost lost its painted client area'
