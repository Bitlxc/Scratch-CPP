from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/temporary61';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/temporary61/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
check('member in return','return makeVector(7).size();',7)
check('subscript in return','return makeVector(6)[5];',25)
check('nested index','return makeVector(6)[makeVector(3)[2]];',16)
check('nested argument','return makeVector(makeVector(5).size())[3];',9)
check('assignment','int x=2;x+=makeVector(6)[4];return x;',18)
check('if condition','if(makeVector(4).size()==4)return 7;return 3;',7)
check('loop','int total=0;for(int i=0;i<makeVector(4).size();i++){total+=makeVector(4)[i];}return total;',14)
check('arg','return twice(makeVector(6)[4]);',32,vector+'int twice(int x){return x*2;}')
check('&& short','return false && makeVector(3).size();',0)
check('|| short','return true || makeVector(3).size();',1)
check('&& taken','return true && makeVector(3).size();',1)
check('short nested','return true && (false && makeVector(2).size() || makeVector(1).size());',1)
probe='#include <iostream>\nclass Box{public:int n;int get(){return n;}~Box(){std::cout<<n;}};Box box(int n){Box b;b.n=n;return b;}'
traces={}
def trace(label,body,text,rc=0):
 check(label,body,rc,probe);traces[label]=text
trace('output order','std::cout<<box(1).get()<<box(2).n;std::cout<<3;return 0;','12213')
trace('reverse order','int n=box(2).n+box(3).get();std::cout<<n;return 0;','325')
trace('nested construction','int n=box(box(2).n+1).n;std::cout<<n;return 0;','323')
trace('before branch','if(box(2).n)std::cout<<7;return 0;','27')
trace('before switch','switch(box(2).n){case 2:std::cout<<7;break;}return 0;','27')
trace('skipped destructor','if(box(1).get()||box(2).n)std::cout<<7;return 0;','17')
trace('taken destructor','if(box(1).get()&&box(2).n)std::cout<<7;return 0;','217')
trace('reused condition','int i=0;while(i<2 && box(1).n){i++;}std::cout<<3;return 0;','113')
trace('early return','Box a;a.n=7;return box(3).n;','37',3)
check('missing subscript','return box(3)[0];','E562',probe)
check('object to scalar','return box(1);','E601',probe)
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=30000)
  msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
  native=None;actual=None;vmtext=None
  allocations=ev("lab.list('alloc').length") if vmstate=='exited' else None
  if isinstance(expected,int):
   if exe.exists() and vmstate=='exited' and code==expected:
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    proc=subprocess.run([exe],cwd=base,timeout=3,capture_output=True);native=proc.returncode
    actual=proc.stdout.decode().replace('\r\n','\n');vmtext=ev('lab.get("output")').replace('\r\n','\n')
    if label=='demo':
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['100','81','13']
     (OUT/'Temporary.exe').write_bytes(exe.read_bytes());(OUT/'temporary.s').write_bytes((base/'files/main.s').read_bytes())
    if native>=2**31:native-=2**32
   passed=native==expected and code==expected and allocations==0 and (label not in traces or actual==vmtext==traces[label])
  else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
  if isinstance(expected,str):
   pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
   if pos:
    tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
   else:passed=False
  report['cases'].append(dict(label=label,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,stdout=actual,vmtext=vmtext,trace=traces.get(label),allocations=allocations,passed=passed))
  if not passed:print('FAIL',label,msg,vmstate,code,native,allocations,actual,vmtext,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
