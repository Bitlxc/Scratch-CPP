from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/return60';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/return60/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
check('empty','IntVector v=makeVector(0);v.push_back(4);return v[0];',4)
check('forward','IntVector v=outer(6);return v[5];',25,vector+'IntVector outer(int n){return makeVector(n);}')
check('two destinations','IntVector v=makeVector(5);IntVector w=makeVector(6);w[4]=1;return v[4]+w[4];',17)
check('assignment','IntVector v;v.push_back(99);v=makeVector(8);return v[7];',49)
check('loop assignment','IntVector v;for(int i=1;i<9;i++)v=makeVector(i);return v[7];',49)
check('branches','IntVector v=pick(1);IntVector w=pick(0);return v[0]*10+w[0];',37,vector+'IntVector pick(int n){IntVector a;IntVector b;a.push_back(3);b.push_back(7);if(n)return a;return b;}')
check('many args','IntVector a=build(2,3,4);return a[0];',29,vector+'IntVector build(int x,int y,int z){IntVector v;v.push_back(x+y+z*z+8);return v;}')
check('nested arg','IntVector v=makeVector(twice(3));return v[5];',25,vector+'int twice(int n){return n*2;}')
check('forward declaration','IntVector v=outer(5);return v[4];',16,vector+'IntVector build(int n);IntVector outer(int n){return build(n);} IntVector build(int n){return makeVector(n);}')
probe='#include <iostream>\nclass Box{public:int n;Box(){n=2;std::cout<<1;}Box(const Box& x){n=x.n;std::cout<<2;}Box(Box&& x){n=x.n;std::cout<<3;}Box& operator=(Box&& x){n=x.n;std::cout<<4;return *this;}~Box(){std::cout<<5;}};'
check('nrvo','Box b=build();return b.n;',2,probe+'Box build(){Box x;return x;}')
check('move fallback','Box b=build();return b.n;',2,probe+'Box build(){int i=0;Box x;return x;}')
check('copy fallback','Box b=build();return b.n;',2,probe+'Box build(){const Box x;return x;}')
check('temporary destructor','Box b;b=build();std::cout<<6;return b.n;',2,probe+'Box build(){Box x;return x;}')
check('missing return','return 0;','E601',probe+'Box bad(){Box x;}')
check('bad scalar','return 0;','E602',probe+'Box bad(){return 5;}')
check('wrong destination','Box b=makeVector(3);return 0;','E602',vector+probe)
check('bad use','return makeVector(3);','E601')
traces={'nrvo':'15','move fallback':'1355','copy fallback':'1255','temporary destructor':'114565'}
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
    if label in traces:
     assert proc.stdout.decode()==ev('lab.get("output")')==traces[label],(label,proc.stdout,ev('lab.get("output")'))
    if label=='demo':
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['100','81']
     (OUT/'Return.exe').write_bytes(exe.read_bytes());(OUT/'return.s').write_bytes((base/'files/main.s').read_bytes())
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
