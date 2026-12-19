"""COFF workflow with only the block VM. Isolated compiler and source-free linker roots."""
from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import sys, hashlib, json, tempfile, subprocess, shutil, struct, ctypes
OUT=ROOT/'out/multi88'; OUT.mkdir(parents=True,exist_ok=True)
def sha(data):return hashlib.sha256(data).hexdigest()
def inspect_obj(data):
 machine,n,_,symptr,syms,opt,_=struct.unpack_from('<HHIIIHH',data)
 assert machine==0x8664 and opt==0 and 20+40*n<=len(data) and symptr+18*syms<=len(data)
 sections={};relocs=[]
 for i in range(n):
  name,_,_,size,off,rel,_,count,_,_=struct.unpack_from('<8sIIIIIIHHI',data,20+40*i)
  name=name.rstrip(b'\0').decode();assert off+size<=len(data) and rel+10*count<=len(data)
  sections[name]=size
  for j in range(count):
   addr,idx,kind=struct.unpack_from('<IIH',data,rel+10*j);assert idx<syms and addr+4<=size
   relocs.append(kind)
 assert '.text' in sections
 return dict(sha256=sha(data),sections=sections,symbols=syms,relocations=relocs)
class Workspace:
 def __init__(self,browser,base,log):
  self.files=base/'files';self.files.mkdir(parents=True);(base/'out').mkdir();self.exe=base/'out/main.exe';self.log=log
  self.server=Server(base,0);Thread(target=self.server.serve_forever,daemon=True).start();self.page=browser.new_page();self.page.goto(self.server.url+'/scratch');self.page.wait_for_function('window.compilerReady===true',timeout=30000)
  self.ev=self.page.evaluate;self.ev('vm.setCompilerOptions({enabled:true})');assert self.ev("typeof BlockCPU==='undefined'&&!performance.getEntriesByType('resource').some(r=>/blockcpu.js/.test(r.name))")
 def close(self):
  self.page.close();self.server.shutdown();self.server.server_close()
 def build(self,cmd,expected='',code=0,args=(),error=None,stdin=None,stderr='',terminal=None):
  (self.files/'project.txt').write_text(cmd+'\n',encoding='utf8');before=self.exe.read_bytes() if self.exe.exists() else None
  self.page.locator('#vm-args').fill(json.dumps(args))
  self.ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  self.page.wait_for_function("/^(成功|失败)/.test(lab.vars['v状态'].value)",timeout=60000)
  msg,err,layout,exports=self.ev("[lab.vars['v状态'].value,lab.vars['v错误'].value,lab.vars['l链接布局'].value,lab.vars['l外部符号'].value]")
  row=dict(command=cmd,status=msg,error=err,layout=layout,exports=exports,passed=False);self.log.append(row);print(cmd,str(msg)[:240],flush=True)
  current=self.exe.read_bytes() if self.exe.exists() else None
  if error is not None:
   assert msg.startswith('失败') and error in str(err) and before==current,(msg,err);row.update(passed=True,previous_exe_preserved=True);return
  assert msg.startswith('成功') and not err,(msg,err)
  if cmd.startswith('objcompile '):
   assert before==current;row['passed']=True;return
  assert current and current.hex()==self.ev("lab.vars['vEXE'].value")
  self.page.wait_for_function("lab.get('load')===''&&['exited','fault','input'].includes(lab.get('status'))",timeout=45000)
  if stdin is not None and self.ev("lab.get('status')==='input'"):
   self.ev('s=>lab.feed(s,true)',stdin)
   self.page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=25000)
  state=self.ev("[lab.get('status'),lab.get('exitCode'),lab.get('output'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length]")
  row.update(vm=state,sha256=sha(current),args=list(args));assert self.ev("lab.get('image')")==current.hex()
  row['io']=self.ev("[lab.get('inputAt'),lab.get('api'),lab.get('steps'),lab.list('inputBytes').length]")
  proc=subprocess.run([str(self.exe),*args],cwd=self.exe.parent,input=(stdin or "").encode(),capture_output=True,timeout=6)
  native=proc.stdout.decode().replace('\r\n','\n');native_err=proc.stderr.decode().replace('\r\n','\n');vm_err=self.ev("lab.get('stderrText')") if stderr else '';row.update(stdout=native,windows=proc.returncode);
  if stderr:row.update(stderr=native_err,vm_stderr=vm_err)
  assert state==['exited',code,terminal if terminal is not None else expected,'',0,0],(state,row['io'],native,proc.returncode);assert native==expected and proc.returncode==code and native_err==stderr==vm_err,(native,proc.returncode,proc.stderr,vm_err)
  row['passed']=True;return current

def baseline(browser,tmp,report):
 expected='Initial: 10\nRound: 22\nGrade: 29\nFinal: 30\n';names=['main','score','bonus'];objects={}
 build=Workspace(browser,tmp/'build',report['cases'])
 try:
  for file in (ROOT/'examples/coff').iterdir():
   if file.suffix in ['.cpp','.hpp']:shutil.copyfile(file,build.files/file.name)
  image=build.build('coff main score bonus',expected);(OUT/'Score.exe').write_bytes(image)
  for name in names:
   raw=(build.files/(name+'.obj')).read_bytes();objects[name]=raw;report['objects'][name]=inspect_obj(raw);(OUT/(name+'.obj')).write_bytes(raw)
  assert any(4 in obj['relocations'] for obj in report['objects'].values())
 finally:build.close()
 link=Workspace(browser,tmp/'link',report['cases'])
 try:
  for name,raw in objects.items():(link.files/(name+'.obj')).write_bytes(raw)
  assert set(p.suffix for p in link.files.iterdir())=={'.obj'}
  assert link.build('objlink main score bonus',expected)==image
  assert link.build('objlink bonus score main',expected)!=image
  link.build('objlink main score',error='未定义符号')
  (link.files/'bad.obj').write_bytes(objects['score']);link.build('objlink main score bad bonus',error='重复定义')
  (link.files/'bad.obj').write_bytes(objects['score'][:56]);link.build('objlink main bad bonus',error='越界')
 finally:link.close()


def cli(browser,tmp,report):
 w=Workspace(browser,tmp/'cli',report['cases'])
 try:
  for path in (ROOT/'examples/cli88').iterdir():shutil.copyfile(path,w.files/path.name)
  image=w.build('coff main stats','a b:14\n',args=['a b','','word']);(OUT/'Lengths.exe').write_bytes(image)
  for name in ('main','stats'):
   data=(w.files/(name+'.obj')).read_bytes();report['objects']['cli/'+name]=inspect_obj(data)
  w.build('objlink stats main','',2,[])
  assert w.build('objlink main stats','xy:4\n',args=['xy'])==image
 finally:w.close()

def main():
 ctypes.windll.kernel32.SetErrorMode(3);report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'objects':{},'cases':[],'passed':False}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
   try:
    if '--cli' not in sys.argv:baseline(browser,Path(d),report)
    cli(browser,Path(d),report)
   finally:browser.close()
  report['passed']=True;print('PASS',len(report['cases']))
 finally:(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
