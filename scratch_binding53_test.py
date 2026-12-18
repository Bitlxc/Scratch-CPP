from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/binding53';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/binding53/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
def add(label,expr,expected,helpers,setup=''):
 cases.append((label,helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}',expected))
defs=['int f(int& x){x+=2;return 1;}','int f(const int& x){return 2;}','int f(int* p){*p+=3;return 3;}','int f(const int* p){return 4;}']
for order in [1,-1]:
 helpers=''.join(defs[::order])
 for key,setup,arg,rc in [
 ('mutable','int x=5;','x',1),('immutable','const int x=5;','x',2),('expression','int x=3;','x+1',2),('literal','','7',2),('double','','3.25',2),('mutable pointer','int x=2;','&x',3),('const pointer','const int x=2;','&x',4),('array','int a[2]={4,6};','a',3),('const array','const int a[2]={3,4};','a',4),('element','int a[2]={3,4};','a[1]',1),('const element','const int a[2]={3,4};','a[1]',2),('element arithmetic','int a[2]={3,4};','a[1]+1',2),('ptr offset','int a[2]={3,4};int* p=a;','p+1',3),('ptr const offset','int a[2]={3,4};const int* p=a;','p+1',4),('deref','int x=5;int* p=&x;','*p',1),('const deref','int x=5;const int* p=&x;','*p',2),('ref','int x=6;int& r=x;','r',1),('readonly alias','int x=6;const int& r=x;','r',2),('fixed pointer','int x=6;int* const p=&x;','p',3),('nested','int x=5;','f(x)',2)]:
  add(str(order)+key,'f('+arg+')',rc,helpers,setup)
 # An unrelated two-argument reference overload must not change scalar ranking.
 for scalar in ['double','bool','char']:
  group=['int f(int n){return n;}',f'int f({scalar} n){{return 8;}}','int f(const int& n,int y){return 9;}']
  add(str(order)+'rank int vs '+scalar,'f(x)',3,''.join(group[::order]),'int x=3;')
 add(str(order)+'fixed pointer element','x',8,helpers,'int x=6;int* const p=&x;f(p[0]);')
 add(str(order)+'fixed readonly element','f(p[0])',2,helpers,'int x=6;const int* const p=&x;')
 add(str(order)+'value tie broken by next argument','f(x,2)',6,''.join(['int f(int x,double y){return 5;}','int f(const int& x,int y){return 6;}'][::order]),'int x=3;')
add('write-back','x',10,''.join(defs),'int x=5;f(x);f(&x);')
add('indexed once','a[0]*10+i',51,''.join(defs),'int a[2]={3,5};int i=0;f(a[i++]);')
add('ineligible cannot win','f(x,1)',2,'int f(int& n,int a){return 1;}int f(const int& n,double a){return 2;}','const int x=7;')
add('cross ranks','f(x,1)','E512','int f(int& n,double a){return 1;}int f(const int& n,int a){return 2;}','int x=7;')
add('value vs mutable ref','f(x)','E512',defs[0]+'int f(int n){return 5;}','int x=5;')
add('value vs const ref','f(x)','E512',defs[1]+'int f(int n){return 5;}','int x=5;')
add('temporary vs value','f(1)',5,defs[0]+'int f(int n){return 5;}')
add('no pointer match','f(7)','E511',defs[2]+defs[3])
add('qualification','f(&x)',4,defs[3],'int x=4;')
add('deduced value','f(x)',5,'int f(int& a,int b){return 9;}int f(int n){return n;}','int x=5;')
add('temporary slots','f(2,4)',24,'int f(const int& a,const int& b){return a*10+b;}')
add('forward','f(x)',1,'int f(int& n);int f(const int& n);'+defs[1]+defs[0],'int x=3;')
add('qualified ptr duplicate','0','E514',defs[2]+'int f(int* const a){return 9;}')
add('reference plus scalar default','f(x)',10,'int f(int& n,int delta=4){n+=delta;return n;}'+defs[1],'int x=6;')
add('pointer plus scalar default','f(&x)',8,'int f(int* p,int delta=2){return *p+delta;}'+defs[3],'int x=6;')
add('const pointer rejection','f(&x)','E503',defs[2],'const int x=3;')
add('const reference rejection','f(x)','E505',defs[0],'const int x=4;')
add('no mutable temporary','f(5)','E506',defs[0])
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=12000)
  msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
  native=None
  if isinstance(expected,int):
   if exe.exists() and vmstate=='exited' and code==expected:
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    proc=subprocess.run([exe],cwd=base,timeout=3,capture_output=True);native=proc.returncode
    if label=='demo':
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['5','8','7','15','8','15']
     (OUT/'Binding.exe').write_bytes(exe.read_bytes());(OUT/'binding.s').write_bytes((base/'files/main.s').read_bytes())
    if native>=2**31:native-=2**32
   passed=native==expected and code==expected
  else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
  if isinstance(expected,str):
   pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
   if pos:
    tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
   else:passed=False
  report['cases'].append(dict(label=label,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,passed=passed))
  if not passed:print('FAIL',label,msg,vmstate,code,native,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
