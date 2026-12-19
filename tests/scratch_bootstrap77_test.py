from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,hashlib,json,time,subprocess,re,sys
OUT=ROOT/'out/bootstrap77';OUT.mkdir(exist_ok=True)
source=(ROOT/'bootstrap.cpp').read_bytes()
def digest(data):return hashlib.sha256(data).hexdigest()
report=dict(sb3=digest((ROOT/'ScratchVM.sb3').read_bytes()),source=digest(source),cases=[])
def save(): (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
def compile_green():
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe';server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
  try:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(server.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=45000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
   (base/'files/main.cpp').write_bytes(source);start=time.monotonic();ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
   page.wait_for_function("/^(成功|失败)/.test(String(lab.vars['v状态'].value))",timeout=160000)
   msg,count,fn,context=ev("()=>{const v=lab.vars;let i=+v['v游标'].value;return [v['v状态'].value,v.lToken.value.length,v['l函数名'].value.length,v.lToken.value.slice(i-10,i+9)]}")
   report.update(message=msg,seconds=round(time.monotonic()-start,3),tokens=count,functions=fn);save();print(report,context,flush=True)
   assert msg.startswith('成功') and exe.exists(),msg
   (OUT/'bootstrap.exe').write_bytes(exe.read_bytes());(OUT/'bootstrap.s').write_bytes((base/'files/main.s').read_bytes());report['exe']=digest(exe.read_bytes());save()
   def state():return ev("[lab.get('status'),lab.get('error'),lab.get('steps'),lab.get('inputAt'),String(lab.get('output')).length,String(lab.get('output')).slice(0,60),lab.get('exitCode'),lab.list('alloc').length]")
   page.wait_for_function("lab.get('load')===''&&['fault','input','exited'].includes(lab.get('status'))",timeout=30000);print(state(),flush=True)
   assert ev("lab.get('image')")==exe.read_bytes().hex()
   if ev("lab.get('status')==='input'"):
    ev('s=>lab.feed(s,true)','int main(){putchar(72);putchar(105);return 0;}')
    try:page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=60000)
    finally:print(state(),flush=True)
   data=ev("lab.get('output')");report['state']=state();report['matchesWindows']=data==invoke(OUT/'bootstrap.exe',b'int main(){putchar(72);putchar(105);return 0;}').stdout.decode('ascii');save();print(report['matchesWindows']);assert report['matchesWindows'] and state()[0]=='exited' and state()[6:]==[0,0]
   ev('vm.stopAll()');browser.close()
  finally:server.shutdown()
def invoke(exe,data=b''):
 p=subprocess.run([str(exe)],input=data,capture_output=True,cwd=OUT,timeout=25);print(exe.name,p.returncode,len(p.stdout),p.stdout[:120],p.stderr[:100],flush=True);return p

def compile_native(exe,data,name):
 p=invoke(exe,data);assert p.returncode==0 and re.fullmatch(b'[0-9a-fA-F]+',p.stdout),p.stdout[:200]
 image=bytes.fromhex(p.stdout.decode('ascii'));assert image[:2]==b'MZ' and image[image[60]:image[60]+4]==b'PE\x00\x00';target=OUT/(name+'.exe');target.write_bytes(image);return target
if __name__=='__main__':
 compile_green();boot=OUT/'bootstrap.exe'
 for name,text,inp,expected,rc in [('Hello','int main(){putchar(72);putchar(105);return 0;}',b'',b'Hi',0),('Arithmetic','int main(){int n=1;int s=0;while(n<=10){s=s+n;n=n+1;}return s;}',b'',b'',55),('Echo','int main(){int c=getchar();while(c>=0){putchar(c);c=getchar();}return 0;}',b'hello world',b'hello world',0)]:
  child=compile_native(boot,text.encode(),name);p=invoke(child,inp);assert (p.stdout,p.returncode)==(expected,rc);report['cases'].append(dict(name=name,stdout=p.stdout.decode(),exit=p.returncode));save()
 bad=invoke(boot,b'int main(){return unknown;}');assert bad.returncode!=0 and bad.stdout;report['diagnostic']=bad.stdout.decode();save()
 a=compile_native(boot,source,'stage2');b=compile_native(a,source,'stage3');assert a.read_bytes()==b.read_bytes();report['fixed_point']=digest(a.read_bytes());save()
