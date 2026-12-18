from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/methods54';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/methods54/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
def add(label,expr,expected,helpers,setup=''):
 cases.append((label,helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}',expected))
def check(label,body,expr,expected,setup='A a;',extra=''):
 add(label,expr,expected,'class A{public:int x;'+body+'};'+extra,setup)
for direction in [1,-1]:
 def group(*ds):return ''.join(ds[::direction])
 prefix=str(direction)+' '
 ct=group('A(){x=7;}','A(int i){x=i;}','A(double d){x=9;}','A(int i,int j){x=i+j;}')
 for args,rc in [('',7),('(5)',5),('(2.5)',9),('(4,6)',10),('(true)',1)]:check(prefix+'construct'+args,ct,'a.x',rc,'A a'+args+';')
 f=group('int f(int i){return i+1;}','int f(double d){return 9;}','int f(){return 3;}')
 for arg,rc in [('',3),('2',3),('4.5',9),('true',2),('a.f(3.5)',10)]:check(prefix+'method '+arg,f,'a.f('+arg+')',rc)
 check(prefix+'forward','int g(){return f(5)+f(0.5);}'+f,'a.g()',15)
 check(prefix+'this','int g(){return this->f(3);}'+f,'a.g()',4)
 check(prefix+'outer',f,'twice(a.f(3))',8,extra='int twice(int n){return n*2;}')
 check(prefix+'receiver',f,'a.f(b.f(1))',3,'A a; A b;')
 check(prefix+'default',group('int f(int i,int k=3){return i*k;}','int f(double d){return 6;}'),'a.f(4)',12)
 check(prefix+'ctor default',group('A(int i=5){x=i;}','A(double d){x=8;}'),'a.x',5)
 check(prefix+'reference',group('int f(int& i){i+=4;return i;}','int f(const int& i){return 2;}'),'i+a.f(1)',9,'A a;int i=3;a.f(i);')
 check(prefix+'pointer',group('int f(int* p){return 1;}','int f(const int* p){return 2;}'),'a.f(&v)',2,'A a;const int v=8;')
 check(prefix+'different returns',group('double f(int i){return 2.5;}','int f(double d){return 3;}'),'a.f(1)*2+a.f(1.0)',8)
 check(prefix+'mixed',group('int f(int i,double y){return i+y;}','int f(double x,int j){return 5;}'),'a.f(2,4.5)',6)
 check(prefix+'ambiguous',group('int f(int i,double y){return 1;}','int f(double i,int y){return 2;}'),'a.f(1,2)','E512')
 check(prefix+'arity',f,'a.f(1,2)','E511')
 check(prefix+'no default ctor',group('A(int i){}','A(double d){}'),'0','E511')
 check(prefix+'same name other class',f,'b.f(2)+a.f(2)',10,'A a;B b;','class B{public:int f(int i){return 7;}int f(double d){return 8;}};')
check('external methods','int f(double);int f(int);','a.f(2)+a.f(3.5)',11,extra='int A::f(int n){return n;}int A::f(double d){return 9;}')
check('external constructors','A();A(int);','a.x+b.x',12,'A a;A b(8);','A::A(int n){x=n;} A::A(){x=4;}')
check('duplicate','int f(int i){return i;}int f(int k){return k;}','0','E514')
check('external mismatch','int f(int);int f(double);','0','E542',extra='int A::f(bool b){return 3;}')
check('external return mismatch','int f(int);int f(double);','0','E513',extra='double A::f(int i){return 3.0;}')
check('invalid default','int f(int i=1,int k){return i;}int f(double d){return 2;}','0','E522')
check('ambiguous constructor','A(){} A(int i=1){}','0','E512')
check('const object write','void f(const A& other){other.x=5;}void f(int v){}','0','E501')
check('wrong object','int f(const A& other){return other.x;}int f(int v){return v;}','a.f(b)','E511','A a;B b;','class B{public:int x;};')
check('negative default','int f(int n=-3){return 10+n;}int f(double d){return 0;}','a.f()',7)
check('decimal default','int f(double d=2.5){return d*4;}int f(int i){return 2;}','a.f()',10)
check('const ref constructor','A(const int& n){x=n;}A(double n){x=5;}','a.x',7,'A a(7);')
check('constructor nested','A(int n){x=n;}A(double n){x=2;}int f(int n){return x+n;}int f(double d){return 8;}','b.x',6,'A a(1);A b(a.f(5));')
check('alias self','void add(int i){x+=i;}void add(const A& k){x+=k.x;}','a.x',10,'A a;a.x=5;a.add(a);')
check('old single class','A(int i){x=i;}int f(int i){return i+x;}','a.f(5)',8,'A a(3);')
check('single body and destructor','A(int i){x=i;}A(){x=3;}~A(){x=0;}','a.x',3)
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['0','11','15','9','12','6']
     (OUT/'Methods.exe').write_bytes(exe.read_bytes());(OUT/'methods.s').write_bytes((base/'files/main.s').read_bytes())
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
