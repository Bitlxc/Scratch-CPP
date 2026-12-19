"""Independent COFF inspection and source-free relink tests. Never invoke a native linker."""
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor
from pathlib import Path
import hashlib,json,tempfile,shutil,subprocess,ctypes
SRC=ROOT/'examples/coff';OUT=ROOT/'out/coff'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();src=base/'files';shutil.copytree(SRC,src);(base/'out').mkdir();exe=base/'out/main.exe';srv=Server(base,0);Thread(target=srv.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,srv);log=[]
  def build(cmd,error=None):
   (src/'project.txt').write_text(cmd+'\n',encoding='utf8');before=digest(exe) if exe.exists() else None
   page.evaluate("vm.runtime.getTargetForStage().variables['v状态'].value='等待';vm.greenFlag()")
   page.wait_for_function("/^(成功|失败)/.test(vm.runtime.getTargetForStage().variables['v状态'].value)",timeout=22000)
   v=page.evaluate('Object.fromEntries(Object.values(vm.runtime.getTargetForStage().variables).map(v=>[v.name,v.value]))');print(cmd,v['状态'],v.get('链接布局'),v.get('外部符号'),flush=True)
   entry={'command':cmd,'status':v['状态'],'exports':v['外部符号'],'layout':v['链接布局']};log.append(entry)
   if error:
    assert error in v['错误'] and before==digest(exe),v['错误'];return
   if v['错误']:
    print({k:str(v.get(k))[:260] for k in ['对象字节','对象名','读名','符号表址','字段','签名名','读值','读位置','标签','待定标签','原型名','实参签名','全局数据','游标']});raise ValueError(v['错误'])
   if cmd.startswith('objcompile'):
    assert before==(digest(exe) if exe.exists() else None);return
   assert exe.read_bytes()==bytes.fromhex(v['EXE']);entry['hash']=digest(exe);entry['bytes']=exe.stat().st_size;entry['relocations']=len(v['待定标签'])
   vm=page.evaluate('''hex=>{const c=new BlockCPU(hex);c.run(2000000);return {exit:c.exit,text:c.output,err:c.error,pc:c.pc}}''',v['EXE']);print('vm',vm,flush=True)
   assert vm['exit']==0 and vm['text']=='Initial: 10\nRound: 22\nGrade: 29\nFinal: 30\n'
   native=subprocess.run([str(exe)],cwd=base/'out',capture_output=True,timeout=5);assert native.returncode==0 and native.stdout.decode().replace('\r\n','\n')==vm['text'];entry['output']=vm['text'];return entry['hash']
  try:
   original=build('coff main score bonus');dump=''
   for name in ('main.obj','score.obj','bonus.obj'):
    p=src/name;r=subprocess.run(['objdump','-h','-t','-r',name],cwd=src,capture_output=True,timeout=6);text=r.stdout.decode(errors='replace');print(name,len(text),r.stderr[:200]);assert r.returncode==0 and 'pe-x86-64' in text and '.text' in text and '.data' in text,text[:450];dump+=text;shutil.copyfile(p,OUT/name)
   assert 'IMAGE_REL_AMD64_REL32' in dump and 'data:score' in dump and 'reward$_int' in dump and 'reward$_char' in dump
   (OUT/'objdump.txt').write_text(dump,encoding='utf8');shutil.copyfile(exe,OUT/'Score.exe')
   for name in ('main.cpp','score.cpp','bonus.cpp','score.hpp'):(src/name).unlink()
   exe.unlink();page.reload();page.wait_for_function('window.compilerReady');assert build('objlink main score bonus')==original
   assert build('objlink bonus score main')!=original
   build('objlink main score','未定义符号');shutil.copyfile(src/'score.obj',src/'bad.obj');build('objlink main score bad bonus','重复定义')
   (src/'bad.obj').write_bytes((src/'score.obj').read_bytes()[:56]);build('objlink main bad bonus','越界')
   (src/'bad.cpp').write_text('char bonus(int x){return 2;}');build('objcompile bad');build('objlink main score bad','未定义符号')
   (src/'bad.cpp').write_text('int f(int x); int main(){return f(\'A\');}');build('objcompile bad','无匹配重载')
   (src/'bad.cpp').write_text('int f(int x); char f(int x){return 1;}');build('objcompile bad','返回类型冲突')
   (OUT/'report.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf8');print('PASS',len(log))
  finally:browser.close();srv.shutdown()
if __name__=='__main__':main()
