from pathlib import Path
import json, hashlib, tempfile, shutil, statistics, time, platform
from tests.debug import open_editor, Server, Thread, sync_playwright, ROOT

JS=r'''async (enabled) => {
 const rt=vm.runtime,vars=rt.getTargetForStage().variables;
 if(rt.compilerOptions.enabled!==enabled) throw Error('mode mismatch');
 const status=vars['v状态'];let value=status.value;
 let start,finish,seen=[],steps=[];
 const original=Object.getOwnPropertyDescriptor(status,'value');
 Object.defineProperty(status,'value',{configurable:true,get(){return value},set(x){
   value=x;const now=performance.now();steps.push([x,now-start]);
   for (const th of rt.threads) if(th.target===rt.getTargetForStage() && th.topBlock){
     seen.push({compiled:!!th.isCompiled, generator:!!th.generator,enabled:rt.compilerOptions.enabled});
   }
   if(/^(成功|失败)/.test(x)) finish=now;
 }});
 try {
   start=performance.now();vm.greenFlag();
   while(!finish && performance.now()-start<60000) await new Promise(resolve=>setTimeout(resolve,10));
   if(!finish||!value.startsWith('成功')) throw Error(JSON.stringify([value,vars['v错误'].value,steps,seen]));
   return {ms:finish-start,status:value,enabled:rt.compilerOptions.enabled,threads:seen,steps,hex:vars.vEXE.value,tokens:vars.lToken.value.length};
 } finally {Object.defineProperty(status,'value',{...original,value});}
}'''

def main():
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();shutil.copytree(ROOT/'examples/four/port',base/'files');(base/'out').mkdir();exe=base/'out/main.exe'
  server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
  report={'edge':browser.version,'platform':platform.platform(),'sb3_sha256':hashlib.sha256((ROOT/'Compiler.sb3').read_bytes()).hexdigest(),'case':'Four port','timing':'vm.greenFlag() until success after EXE write; excludes editor load','modes':{}}
  reference=(ROOT/'out/four/Four.exe').read_bytes()
  try:
   for mode in (False,True):
    page=open_editor(browser,server)
    opts=page.evaluate('''enabled=>{const r=vm.runtime;vm.stopAll();if(vm.setCompilerOptions) vm.setCompilerOptions({enabled});else if(r.setCompilerOptions) r.setCompilerOptions({enabled});else r.compilerOptions.enabled=enabled;return {options:r.compilerOptions,fps:r.frameLoop?.framerate||r.framerate,turbo:r.turboMode}}''',mode)
    print(opts,flush=True);runs=[]
    for i in range(6):
     if exe.exists():exe.unlink()
     result=page.evaluate(JS,mode);disk=exe.read_bytes();assert bytes.fromhex(result.pop('hex'))==disk
     result.update(bytes=len(disk),sha256=hashlib.sha256(disk).hexdigest(),matches_reference=disk==reference)
     runs.append(result);print(mode,i,round(result['ms'],2),result['threads'][:1],result['matches_reference'],flush=True)
     if i==0:print('steps:',result['steps'],flush=True)
     assert result['threads'] and all(t['enabled']==mode and t['compiled']==mode for t in result['threads']),result['threads']
    ms=[r['ms'] for r in runs[1:]];report['modes']['compiled' if mode else 'interpreted']=dict(settings=opts,first_ms=runs[0]['ms'],median_ms=statistics.median(ms),mean_ms=statistics.mean(ms),min_ms=min(ms),max_ms=max(ms),runs=runs);page.close()
    print('median',statistics.median(ms),'mean',statistics.mean(ms),flush=True)
   report['ratio']=report['modes']['interpreted']['median_ms']/report['modes']['compiled']['median_ms'];print('ratio',report['ratio']);(ROOT/'out/benchmark_four.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
  finally:browser.close();server.shutdown()
if __name__=='__main__':main()
