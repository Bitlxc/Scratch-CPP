from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor
from pathlib import Path
import tempfile,shutil,json,subprocess,hashlib,ctypes
OUT=ROOT/'out/modules';SRC=ROOT/'examples/modules'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();src=base/'files';shutil.copytree(SRC,src);dest=base/'out';dest.mkdir();exe=dest/'main.exe';srv=Server(base,0);Thread(target=srv.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,srv);log=[]
  def build(command,err='',marker='CARAVAN SAFE  HP 10  Gold 6'):
   (src/'project.txt').write_text(command+'\n',encoding='utf8');before=sha(exe) if exe.exists() else None
   page.evaluate("vm.runtime.getTargetForStage().variables['v状态'].value='等待';vm.greenFlag()")
   try:page.wait_for_function("/^(成功|失败)/.test(vm.runtime.getTargetForStage().variables['v状态'].value)",timeout=24000)
   finally:
    state=page.evaluate('Object.fromEntries(Object.values(vm.runtime.getTargetForStage().variables).map(v=>[v.name,v.value]))');print(command,state['状态'],state.get('链接布局'),state.get('流游标'),state.get('字段'),flush=True)
   entry={'command':command,'status':state['状态'],'layout':state['链接布局'],'exports':state['外部符号']};log.append(entry)
   if err:
    assert err in state['错误'] and before==sha(exe),state['错误'];return
   assert not state['错误'],state['错误']
   if command.startswith('compile'):
    assert before==sha(exe);return
   assert exe.read_bytes()==bytes.fromhex(state['EXE']);entry['hash']=sha(exe);entry['bytes']=exe.stat().st_size;entry['relocations']=len(state['待定标签'])
   keys='baahaahaa\n';native=subprocess.run([str(exe)],cwd=dest,input=keys.encode(),capture_output=True,timeout=6);text=native.stdout.decode().replace('\r\n','\n')
   guest=page.evaluate("""([hex,keys])=>{const m=new BlockCPU(hex);m.feed(keys,true);m.run(30000000);return {out:m.output,exit:m.exit,error:m.error}}""",[state['EXE'],keys]);print(native.returncode,text[-50:],guest['error'],flush=True)
   assert native.returncode==guest['exit']==0 and text==guest['out'] and marker in text,(text[-170:],guest['out'][-170:]);entry['output']=hashlib.sha256(text.encode()).hexdigest();return entry
  try:
   full=build('build main combat scene');objects=['main.sbo','combat.sbo','scene.sbo'];initial={n:sha(src/n) for n in objects}
   for n in objects:shutil.copyfile(src/n,OUT/n)
   shutil.copyfile(exe,OUT/'Caravan.exe');shutil.copyfile(src/'main.s',OUT/'listing.s')
   for n in ('main.cpp','route.hpp','scene.cpp','combat.cpp'): (src/n).unlink()
   native_before=full['hash'];exe.unlink();page.reload();page.wait_for_function('window.compilerReady')
   same=build('link main combat scene');assert same['hash']==native_before
   reverse=build('link scene combat main');assert reverse['hash']!=native_before and reverse['output']==full['output']
   build('link main combat','未定义符号');shutil.copyfile(src/'scene.sbo',src/'duplicate.sbo');build('link main combat scene duplicate','重复定义')
   (src/'broken.sbo').write_bytes((src/'scene.sbo').read_bytes()[:80]);build('link main combat broken','机器码')
   shutil.copyfile(SRC/'route.hpp',src/'route.hpp');(src/'scene.cpp').write_text((SRC/'scene.cpp').read_text().replace('Dust wolf','Snow wolf'))
   build('compile scene');assert sha(src/'scene.sbo')!=initial['scene.sbo'] and all(sha(src/n)==initial[n] for n in objects[:2]);(src/'scene.cpp').unlink();(src/'route.hpp').unlink();changed=build('link main combat scene',marker='Snow wolf');assert changed['output']!=full['output']
   (OUT/'report.json').write_text(json.dumps(dict(cases=log,objects=initial),indent=2,ensure_ascii=False),encoding='utf8');print('PASS',len(log),full,flush=True)
  finally:browser.close();srv.shutdown()
if __name__=='__main__':main()
