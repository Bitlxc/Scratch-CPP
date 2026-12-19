from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/copy58';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/copy58/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
check('direct constructor','IntVector a;a.push_back(6);IntVector b(a);b[0]=9;return a[0]*10+b[0];',69)
check('empty copy','IntVector a;IntVector b=a;b.push_back(4);return a.size()+b[0];',4)
check('empty assignment','IntVector a;IntVector b;b.resize(20);b=a;return b.size()+b.capacity();',0)
check('empty self','IntVector a;a=a;return a.size();',0)
check('alias self','IntVector a;a.push_back(7);const IntVector& v=a;a=v;return a[0];',7)
check('source destroyed','IntVector b;{IntVector a;a.resize(7);a[3]=42;b=a;}b.push_back(8);return b[3]+b[7];',50)
check('copy destroyed','IntVector a;a.push_back(18);{IntVector b=a;b[0]=91;}return a[0];',18)
check('const source','IntVector a;a.push_back(9);const IntVector& view=a;IntVector b=view;IntVector c;c=view;b[0]=1;c[0]=3;return a[0]+b[0]+c[0];',13)
check('overwriting','IntVector a;a.resize(9);IntVector b;b.resize(12);for(int i=0;i<6;i++){a[8]=i;b=a;}return b.size()+b[8];',14)
check('independent resize','IntVector a;a.resize(11);a[10]=16;IntVector b=a;b.resize(1);a.resize(30);return b.size()+a[10];',17)
check('chained','IntVector a;a.push_back(3);IntVector b;IntVector c;c=b=a;b[0]=4;return c[0]*10+b[0];',34)
check('assignment as initializer','IntVector a;a.push_back(3);IntVector b;IntVector c=b=a;b[0]=4;return c[0]*10+b[0];',34)
check('alias target','IntVector a;a.push_back(5);IntVector b;IntVector& r=b;r=a;return b[0];',5)
check('readonly target','IntVector a;const IntVector& v=a;v=a;return 0;','E501')
check('readonly inner target','IntVector a;const IntVector& v=a;IntVector b;b=v=a;return 0;','E501')
check('no source','IntVector a=a;return 0;','E582')
check('wrong source','int a=7;IntVector b=a;return 0;','E582')
check('wrong assignment','IntVector a;int b=7;a=b;return 0;','E582')
probe='class Box{public:int n;Box(){n=1;}Box(const Box& rhs){n=rhs.n+2;}Box& operator=(const Box& rhs){n=rhs.n+4;return *this;}};'
check('custom bodies','Box a;Box b=a;Box c;c=b;return b.n*10+c.n;',37,probe)
check('chained returns receiver','Box a;Box b;Box c;c=b=a;return b.n*10+c.n;',59,probe)
check('external bodies','Box a;Box b=a;Box c;c=b;return b.n*10+c.n;',37,'class Box{public:int n;Box(){n=1;}Box(const Box& rhs);Box& operator=(const Box& rhs);};Box::Box(const Box& rhs){n=rhs.n+2;}Box& Box::operator=(const Box& rhs){n=rhs.n+4;return *this;}')
check('missing constructor','Box a;Box b=a;return 0;','E581','class Box{public:int n;};')
check('missing assignment','Box a;Box b;b=a;return 0;','E581','class Box{public:int n;};')
check('bad return','return 0;','E583',probe.replace('return *this','return rhs'))
check('wrong signature','return 0;','E581','class Box{public:int n;Box& operator=(int i){return *this;}};')
check('readonly rhs','return 0;','E501',probe.replace('n=rhs.n+4','rhs.n=3'))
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['10','99','88']
     (OUT/'Copy.exe').write_bytes(exe.read_bytes());(OUT/'copy.s').write_bytes((base/'files/main.s').read_bytes())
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
