from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/receiver55';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/receiver55/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
def add(label,expr,expected,helpers,setup=''):
 cases.append((label,helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}',expected))
def check(label,body,expr,expected,setup='A a;',extra=''):
 add(label,expr,expected,'class A{public:int x;int data[4];'+body+'};'+extra,setup)
view='A a;const A& v=a;'
for direction in [1,-1]:
 def group(*ds):return ''.join(ds[::direction])
 prefix=str(direction)+' '
 f=group('int f(){return 3;}','int f() const{return 7;}')
 at=group('int& at(int i){return data[i];}','const int& at(int i) const{return data[i];}')
 for label,code,expr,rc in [
  ('copy','a.at(1)=4;int c=a.at(1);a.at(1)=9;','c',4),
  ('alias','a.at(0)=3;int& r=a.at(0);r+=4;','v.at(0)',7),
  ('readonly alias','a.at(2)=1;const int& r=v.at(2);a.at(2)=8;','r',8),
  ('two slots','a.at(0)=11;a.at(1)=2;a.at(1)+=v.at(0);','a.at(1)',13),
  ('inc','a.at(2)=6;a.at(2)++;','a.at(2)',7),
  ('once','int i=0;a.at(i++)=5;','i*10+v.at(0)',15),
  ('alias object','A& b=a;b.at(1)=5;','a.at(1)',5),
  ('write const','v.at(0)=9;','0','E551'),('bad bind','int& r=v.at(0);','0','E505'),
  ('bad alias','const int& r=v.at(0);r++;','0','E501')]:check(prefix+label,at,expr,rc,view+code)
 check(prefix+'dispatch',f,'a.f()*10+v.f()',37,view)
 check(prefix+'const local','A(){x=6;}'+f,'a.f()+a.x',13,'const A a;')
 check(prefix+'implicit',f+'int g() const{return f();}','a.g()',7)
 check(prefix+'explicit',f+'int g() const{return this->f();}','a.g()',7)
 check(prefix+'param',f+'int g(const A& v){return v.f();}','a.g(a)',7)
 check(prefix+'ordinary param',f,'g(a)',7,extra='int g(const A& v){return v.f();}')
 check(prefix+'nested',f+at,'a.at(v.f()-5)+a.f()',12,view+'a.at(2)=9;')
 check(prefix+'external',group('int& at(int i);','const int& at(int i) const;'),'v.at(1)',8,view+'a.at(1)=8;','int& A::at(int i){return data[i];}const int& A::at(int i) const{return data[i];}')
 check(prefix+'cross',group('int f(double i){return 2;}','int f(int i) const{return 3;}'),'a.f(1)','E512')
 check(prefix+'const filtered',group('int f(double i){return 2;}','int f(int i) const{return 3;}'),'v.f(1.5)',3,view)
check('scalar','int& get(){return x;}','a.x',11,'A a;a.get()=11;')
check('scalar const','const int& get() const{return this->x;}','v.get()',9,view+'a.x=9;')
check('const only','int f() const{return 4;}','a.f()+v.f()',8,view)
check('const alias','void f(){x++;}','0','E551',view+'v.f();')
check('write through this','void f() const{this->x=8;}','0','E501')
check('write field','void f() const{x=8;}','0','E501')
check('write array','void f() const{data[0]=8;}','0','E501')
check('implicit mutation','void g(){x++;}void f() const{g();}','0','E551')
check('explicit mutation','void g(){x++;}void f() const{this->g();}','0','E551')
check('mutable escape','int& get() const{return x;}','0','E551')
check('local escape','int& get(){int y=0;return y;}','0','E552')
check('temporary escape','const int& get(){return 2;}','0','E552')
check('value write','int get(){return 7;}','0','E551','A a;a.get()=3;')
check('readonly result','const int& get(){return x;}','0','E551','A a;a.get()=3;')
check('object loses const','','0','E505',view+'A& b=v;')
check('wrong alias','','0','E553','int n=4;A& b=n;')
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['7','12','24','1','2']
     (OUT/'Buffer.exe').write_bytes(exe.read_bytes());(OUT/'buffer.s').write_bytes((base/'files/main.s').read_bytes())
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
