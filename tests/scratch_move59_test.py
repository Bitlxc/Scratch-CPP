from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/move59';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/move59/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
check('direct move','IntVector a;a.push_back(9);IntVector b(std::move(a));return b[0]+a.size();',9)
check('copy remains deep','IntVector a;a.push_back(8);IntVector b=a;b[0]=3;return a[0]*10+b[0];',83)
check('empty','IntVector a;IntVector b=std::move(a);b.push_back(7);return b[0]+a.size();',7)
check('empty overwrite','IntVector a;IntVector b;b.resize(4);b=std::move(a);return b.size()+b.capacity();',0)
check('identity constructor','IntVector a;a.push_back(5);int& r=a[0];IntVector b=std::move(a);r=9;return b[0];',9)
check('identity assignment','IntVector a;a.push_back(5);IntVector b;b.resize(10);int& r=a[0];b=std::move(a);r=8;return b[0];',8)
check('capacity transfer','IntVector a;a.reserve(77);a.push_back(10);IntVector b=std::move(a);return b.capacity()+a.capacity();',77)
check('reuse source','IntVector a;a.push_back(8);IntVector b=std::move(a);a.push_back(4);return a[0]*10+b[0];',48)
check('source dies first','IntVector b;{IntVector a;a.push_back(23);b=std::move(a);}return b[0];',23)
check('self move','IntVector a;a.push_back(11);a=std::move(a);return a[0]+a.size();',12)
check('alias move','IntVector a;a.push_back(3);IntVector& alias=a;IntVector b=std::move(alias);return a.size()+b[0];',3)
check('chain','IntVector a;a.push_back(7);IntVector b;IntVector c;c=b=std::move(a);b[0]=1;return c[0]*10+b[0];',71)
check('const fallback','IntVector a;a.push_back(8);const IntVector& v=a;IntVector b=std::move(v);b[0]=4;return a[0]*10+b[0];',84)
check('const assignment','IntVector a;a.push_back(2);const IntVector& v=a;IntVector b;b=std::move(v);b[0]=8;return a[0]*10+b[0];',28)
check('repeated moves','IntVector a;IntVector b;a.push_back(4);for(int i=0;i<8;i++){b=std::move(a);a=std::move(b);}return a[0]+b.size();',4)
probe='#include <utility>\nclass Box{public:int n;Box(){n=1;}Box(Box&& rhs){n=rhs.n+5;rhs.n=2;}Box(const Box& rhs){n=rhs.n+1;}Box& operator=(Box&& rhs){n=rhs.n+8;rhs.n=0;return *this;}};'
check('custom move before copy','Box a;Box b=std::move(a);return a.n*10+b.n;',26,probe)
check('custom copy','Box a;Box b=a;return a.n*10+b.n;',12,probe)
check('direct assignment','Box a;Box b;b=std::move(a);return a.n*10+b.n;',9,probe)
check('external move','Box a;Box b=std::move(a);return b.n;',6,probe.replace('Box(Box&& rhs){n=rhs.n+5;rhs.n=2;}','Box(Box&& rhs);')+'Box::Box(Box&& rhs){n=rhs.n+5;rhs.n=2;}')
check('copy only fallback','Box a;Box b=std::move(a);return a.n*10+b.n;',12,probe.replace('Box(Box&& rhs){n=rhs.n+5;rhs.n=2;}',''))
check('lvalue rejected','Box a;Box b;b=a;return 0;','E511',probe)
check('const move only','Box a;const Box& v=a;Box b;b=std::move(v);return 0;','E511',probe)
check('readonly target','Box a;const Box& v=a;v=std::move(a);return 0;','E501',probe)
check('wrong source','Box a;int x=4;a=std::move(x);return 0;','E582',probe)
check('self initialization','Box a=std::move(a);return 0;','E582',probe)
check('invalid expression','Box a;Box b=std::move(a.n);return 0;','E591',probe)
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['0','42','99','43','0']
     (OUT/'Move.exe').write_bytes(exe.read_bytes());(OUT/'move.s').write_bytes((base/'files/main.s').read_bytes())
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
