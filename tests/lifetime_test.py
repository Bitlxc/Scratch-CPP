from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import tempfile,shutil,json,subprocess,ctypes
OUT=ROOT/'out/lifetime'
def main():
 ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'files').mkdir();(base/'out').mkdir();s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})')
  try:
   shutil.copyfile(ROOT/'examples/lifetime/main.cpp',base/'files/main.cpp')
   try:report=run(page,base,'lifetime',None,None,None)
   finally:
    state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));i=state['游标'];print(state['状态'],state['Token'][max(0,i-7):i+7])
   exe=base/'out/main.exe';vm=page.evaluate('''hex=>{const c=new BlockCPU(hex);c.run(30000000);return {status:c.status,error:c.error,pc:c.pc,output:c.output.slice(-120),size:c.output.length,exit:c.exit,live:c.allocs.size,peak:c.peakLive,growths:c.growths,steps:c.steps}}''',exe.read_bytes().hex());print(vm,flush=True)
   r=subprocess.run([str(exe)],capture_output=True,timeout=5,cwd=base/'out');out=r.stdout.decode(errors='replace').replace('\r\n','\n');print('Windows',r.returncode,repr(out[-140:]),flush=True)
   expected='8195:abD\n2048:6:2047:123:6138\nX\n2173\n'
   assert out==expected==vm['output'] and r.returncode==vm['exit']==0 and vm['live']==0 and vm['peak']<=12
   report.update(vm=vm,native=out);shutil.copyfile(exe,OUT/'Lifetime.exe');(OUT/'report.json').write_text(json.dumps(report,indent=2))
  finally:browser.close();s.shutdown()
if __name__=='__main__':main()
