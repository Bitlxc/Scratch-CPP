from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor
import json,hashlib,subprocess,shutil,tempfile,ctypes
from pathlib import Path
D=ROOT/'examples/scalar64';OUT=ROOT/'out/scalar64'
def main():
 ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();src=base/'files';shutil.copytree(D,src);(base/'out').mkdir();exe=base/'out/main.exe';srv=Server(base,0);Thread(target=srv.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,srv);log=[]
  def build(command):
   (src/'project.txt').write_text(command+'\n');page.evaluate("vm.runtime.getTargetForStage().variables['v状态'].value='等待';vm.greenFlag()")
   page.wait_for_function("/^(成功|失败)/.test(vm.runtime.getTargetForStage().variables['v状态'].value)",timeout=18000)
   state=page.evaluate('Object.fromEntries(Object.values(vm.runtime.getTargetForStage().variables).map(v=>[v.name,v.value]))');i=state['游标'];print(command,state['状态'],state['Token'][max(0,i-6):i+6],flush=True)
   assert not state['错误'],state['错误'];data=exe.read_bytes();assert data==bytes.fromhex(state['EXE'])
   vm=page.evaluate('''hex=>{const m=new BlockCPU(hex);m.run(300000);return {exit:m.exit,out:m.output,error:m.error,pc:m.pc}}''',data.hex());print(vm,flush=True)
   r=subprocess.run([str(exe)],capture_output=True,cwd=base/'out',timeout=5);out=r.stdout.decode().replace('\r\n','\n');print('Windows',r.returncode,repr(out),flush=True)
   expected='Initial: 1.25 A 1\nMix: 9\ncompare ok\nBalance: 10.25\nNested: 4.5\n'
   assert out==expected==vm['out'] and vm['exit']==r.returncode==0
   log.append(dict(command=command,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),vm=vm,native=out,layout=state['链接布局']))
  try:
   build('coff main math');dump=''
   for name in ('main.obj','math.obj'):
    dump+=subprocess.check_output(['objdump','-dr','-Mintel',name],cwd=src).decode(errors='replace');shutil.copyfile(src/name,OUT/name)
   (OUT/'disassembly.txt').write_text(dump);assert all(k in dump for k in ['xmm1','xmm3','mulsd','divsd','rsp+0x20','rsp+0x28'])
   shutil.copyfile(exe,OUT/'Scalar.exe')
   for n in ('main.cpp','math.cpp','math.hpp'):(src/n).unlink()
   exe.unlink();page.reload();page.wait_for_function('window.compilerReady');build('objlink main math');assert log[0]['sha256']==log[1]['sha256'];build('objlink math main')
   (OUT/'report.json').write_text(json.dumps(log,indent=2));print('PASS',len(log))
  finally:browser.close();srv.shutdown()
if __name__=='__main__':main()
