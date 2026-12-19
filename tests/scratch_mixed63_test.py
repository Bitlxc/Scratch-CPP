from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/mixed63';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/mixed63/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
setup='Vector2 a(3,4);Vector2 b(5,6);'
for name,body,rc in [
 ('multiply','Vector2 v=a*4;return v.x+v.y;',28),
 ('multiply right','Vector2 v=a+b*3;return v.x+v.y;',40),
 ('multiply left','Vector2 v=a*2+b;return v.x+v.y;',25),
 ('group','Vector2 v=(a+b)*2;return v.x+v.y;',36),
 ('two products','Vector2 v=a*2+b*3;return v.x+v.y;',47),
 ('chained product','Vector2 v=a*2*3;return v.x+v.y;',42),
 ('negative factor','Vector2 v=a * -2;return v.x+10;',4),
 ('postfix','return (a*2+b*3).y;',26),
 ('ordinary view','const Vector2& r=a;Vector2 v=r*2;return v.x;',6),
 ('in place','a+=b;a-=b;a*=4;return a.y;',16),
 ('self','a+=a;return a.x*10+a.y;',68),
 ('temporary rhs','a+=b*3;return a.x+a.y;',40),
 ('nested rhs','a-=(b-a)*2;return a.y;',0),
 ('side effect','int n=2;a*=n++;return a.x*10+n;',63),
 ('loop','for(int i=0;i<3;i++){a+=b;}return a.y;',22),
 ('const error','const Vector2& r=a;r*=2;return 0;','E501'),
 ('bad scalar','a+=3;return 0;','E621'),
 ('bad rhs','a*=b;return 0;','E621'),
 ('scalar left','return (2*a).x;','E621')]:check(name,setup+body,rc)
for order in [1,-1]:
 ops=['Box operator+(int i) const{Box r(n+i+10);return r;}','Box operator+(const Box& b) const{Box r(n+b.n+20);return r;}','Box& operator+=(int i){n+=i+30;return *this;}','Box& operator+=(const Box& b){n+=b.n+40;return *this;}']
 probe='class Box{public:int n;Box(int i){n=i;}'+''.join(ops[::order])+'};'
 check(str(order)+' overload','Box a(1);Box b(2);Box c=a+3+b;return c.n;',36,probe)
 check(str(order)+' compound','Box a(1);Box b(2);a+=3;a+=b;return a.n;',76,probe)
check('external','Box a(3);Box b=a*2;b*=4;return b.n;',24,'class Box{public:int n;Box(int i){n=i;}Box operator*(int i) const;Box& operator*=(int i);};Box Box::operator*(int i) const{Box r(n*i);return r;}Box& Box::operator*=(int i){n*=i;return *this;}')
check('invalid signature','return 0;','E631','class Box{public:int n;Box& operator*=(int i) const{return *this;}};')
check('temporary lifetime','Box a(2);Box b(3);a+=b*2;std::cout<<9;return a.n;',8,'#include <iostream>\nclass Box{public:int n;Box(int i){n=i;}Box operator*(int i) const{Box r(n*i);return r;}Box& operator+=(const Box& b){n+=b.n;return *this;}~Box(){std::cout<<n;}};')
traces={'temporary lifetime':'6938'}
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['27','36']
     (OUT/'Mixed.exe').write_bytes(exe.read_bytes());(OUT/'mixed.s').write_bytes((base/'files/main.s').read_bytes())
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
