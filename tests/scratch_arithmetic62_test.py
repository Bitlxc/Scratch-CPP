from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/arithmetic62';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/arithmetic62/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
setup='Vector2 a(3,4);Vector2 b(5,6);Vector2 c(1,2);'
for name,body,rc in [
 ('add','Vector2 v=a+b;return v.x*10+v.y;',90),
 ('subtract','Vector2 v=b-a;return v.x*10+v.y;',22),
 ('reverse','return (a-b).x+10;',8),
 ('associativity','return (b-a-c).y;',0),
 ('grouped','return (b-(a-c)).y;',4),
 ('nested initialization','Vector2 v=a+(b-c);return v.x*10+v.y;',78),
 ('both temporaries','return ((a+b)-(c+a)).x;',4),
 ('two uses','return (a+b).x+(a-c).y;',10),
 ('const operands','const Vector2& x=a;const Vector2& y=b;return (x+y).y;',10),
 ('unchanged','Vector2 v=a+b-c;return a.x+b.y+c.y;',11),
 ('loop','int s=0;for(int i=0;i<5;i++)s+=(a+b).x;return s;',40),
 ('short circuit','return false && (a+b).x;',0),
 ('grouped init','Vector2 v=(a+b);return v.x*10+v.y;',90),
 ('outer parentheses','Vector2 v=((a+b)-(c+a));return v.x*10+v.y;',44),
 ('scalar left','return (3+a).x;','E621'),
 ('wrong operand','return (a+3).x;','E621'),
 ('missing multiply','return (a*b).x;','E621')]:check(name,setup+body,rc)
probe='#include <iostream>\nclass Box{public:int n;Box(int value){n=value;}Box operator+(const Box& rhs) const{Box r(n*10+rhs.n);return r;}~Box(){std::cout<<n;}};'
check('custom','Box a(1);Box b(2);Box c(3);Box d=a+b+c;return d.n;',123,probe)
check('destruction','Box a(1);Box b(2);int x=(a+b).n;std::cout<<9;return x;',12,probe)
check('skipped','Box a(1);Box b(2);return true || (a+b).n;',1,probe)
check('external','Box a(1);Box b(2);return (a+b).n;',12,probe.replace('const{Box r(n*10+rhs.n);return r;}','const;')+'Box Box::operator+(const Box& rhs) const{Box r(n*10+rhs.n);return r;}')
check('missing','Box a(1);Box b(2);return (a-b).n;','E622',probe)
check('invalid','return 0;','E623',probe.replace('const{Box r','{Box r'))
traces={'custom':'12123321','destruction':'12921','skipped':'21','external':'1221'}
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['7','8','8']
     (OUT/'Arithmetic.exe').write_bytes(exe.read_bytes());(OUT/'arithmetic.s').write_bytes((base/'files/main.s').read_bytes())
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
