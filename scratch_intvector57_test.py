from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/intvector57';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/intvector57/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
check('empty','IntVector v;return v.size()+v.capacity();',0)
check('once','IntVector v;v.push_back(9);return v[0];',9)
check('grow','IntVector v;for(int i=0;i<33;++i)v.push_back(i+1);return v[0]+v[16]+v[32]+v.capacity();',115)
check('preserve','IntVector v;for(int i=0;i<65;i++)v.push_back(i*3);for(int j=0;j<65;j++){if(v[j]!=j*3)return 1;}return 0;',0)
check('negative values','IntVector v;v.push_back(-9);v.resize(50);return v[0]+10;',1)
check('shrink then grow','IntVector v;v.resize(10);v[0]=6;v[1]=9;v[9]=17;v.resize(1);v.resize(10);return v[0]+v[1]+v[9];',6)
check('clear reuse','IntVector v;v.push_back(7);v.resize(0);v.push_back(3);return v[0]+v.size();',4)
check('reserve does not shrink','IntVector v;v.reserve(16);v.reserve(1);v.push_back(5);return v.capacity()+v.size();',17)
check('two objects','IntVector a;IntVector b;a.push_back(4);b.push_back(9);a.resize(8);b.resize(5);return a[0]*10+b[0];',49)
check('alias after growth','IntVector v;v.resize(7);int& r=v[4];r=8;const IntVector& view=v;return view[4];',8)
check('one evaluation','IntVector v;v.resize(3);int i=0;v[i++]+=7;return i*10+v[0];',17)
check('nested lifetime','IntVector a;a.push_back(17);{IntVector b;b.resize(32);b[2]=8;}return a[0];',17)
check('repeated lifetime','int total=0;for(int i=0;i<10;i++){IntVector a;a.push_back(i);total+=a[0];}return total;',45)
check('early return','IntVector v;v.resize(8);if(v.size()==8)return 4;return 1;',4)
check('readonly','IntVector v;const IntVector& c=v;c[0]=4;return 0;','E501')
check('readonly growth','IntVector v;const IntVector& c=v;c.resize(4);return 0;','E551')
check('readonly binding','IntVector v;const IntVector& c=v;int& x=c[0];return 0;','E505')
check('pointer field','A a;a.p=new int[2];int* q=a.p;q[1]=9;int n=q[1];delete[] a.p;return n;',9,'class A{public:int* p;};')
check('this assignment','A a;return a.get();',13,'class A{int* p;public:A(){this->p=new int[1];p[0]=13;}~A(){delete[] p;}int get(){return p[0];}};')
check('pointer null reset','A a;a.reset();return 0;',0,'class A{int* p;public:A(){p=new int[3];}void reset(){delete[] p;p=nullptr;}~A(){delete[] p;}};')
check('invalid initializer','return 0;','E571','class A{int* p=8;};')
check('array of pointers','return 0;','E571','class A{int* p[2];};')
check('invalid assignment','A a;a.p=9;return 0;','E572','class A{public:int* p;};')
check('discard const','A a;const int x=4;a.p=&x;return 0;','E503','class A{public:int* p;};')
check('readonly pointer rebind','return 0;','E501','class A{int* p;public:void f() const{p=new int[1];}};')
check('escape pointer slot','return 0;','E552','class A{int* p;public:int& bad(){return p;}};')
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=30000)
  msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
  native=None
  allocations=ev("lab.list('alloc').length") if vmstate=='exited' else None
  if isinstance(expected,int):
   if exe.exists() and vmstate=='exited' and code==expected:
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    proc=subprocess.run([exe],cwd=base,timeout=3,capture_output=True);native=proc.returncode
    if label=='demo':
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['100','25','0','0']
     (OUT/'IntVector.exe').write_bytes(exe.read_bytes());(OUT/'intvector.s').write_bytes((base/'files/main.s').read_bytes())
    if native>=2**31:native-=2**32
   passed=native==expected and code==expected and allocations==0
  else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
  if isinstance(expected,str):
   pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
   if pos:
    tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
   else:passed=False
  report['cases'].append(dict(label=label,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,allocations=allocations,passed=passed))
  if not passed:print('FAIL',label,msg,vmstate,code,native,allocations,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
