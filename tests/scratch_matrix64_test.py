from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/matrix64';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/matrix64/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
setup='Matrix2 a(1,2,3,4);Matrix2 b(5,6,7,8);'
# Independent row-by-column oracle. Every case checks all four cells, including negatives.
def product(a,b):
 return tuple(sum(a[2*i+k]*b[2*k+j] for k in range(2)) for i in range(2) for j in range(2))
def verify(label,code,want,pre=setup,decl=vector):
 comparisons=''.join('if(v.m%d%d!=%d)return %d;'%(i//2,i%2,w,i+1) for i,w in enumerate(want))
 check(label,pre+'Matrix2 v='+code+';'+comparisons+'return 0;',0,decl)
a=(1,2,3,4);b=(5,6,7,8);identity=(1,0,0,1);zero=(0,0,0,0)
for i,(left,right) in enumerate([(a,b),(b,a),(a,identity),(identity,b),(a,zero),(zero,b),((-3,4,0,2),(2,-1,4,3)),((2,4,3,6),b),((0,1,1,0),a)]):
 pre='Matrix2 a('+','.join(map(str,left))+');Matrix2 b('+','.join(map(str,right))+');'
 verify('product '+str(i),'product(a,b)',product(left,right),pre)
verify('chained','a*b*a',product(product(a,b),a))
verify('parenthesized','a*(b+a)',product(a,tuple(x+y for x,y in zip(a,b))))
verify('mixed return','combine(a,b,-2)',tuple(x-2*y for x,y in zip(a,b)))
verify('two products','a*b-b*a',tuple(x-y for x,y in zip(product(a,b),product(b,a))))
verify('nested return','nested(a,b)',product(tuple(x+y for x,y in zip(a,b)),tuple(x-y for x,y in zip(a,b))),decl=vector+'Matrix2 nested(const Matrix2& a,const Matrix2& b){return (a+b)*(a-b);}')
verify('branch return','branch(a,b,0)',product(b,a),decl=vector+'Matrix2 branch(const Matrix2& a,const Matrix2& b,int k){if(k)return a*b;return b*a;}')
check('method after return',setup+'return product(a,b).determinant();',4)
check('trace',setup+'return combine(a,b,2).trace();',31)
check('zero determinant','Matrix2 a(2,4,3,6);return a.determinant();',0)
check('negative determinant',setup+'return 10+a.determinant();',8)
check('unchanged inputs',setup+'Matrix2 v=product(a,b);return a.trace()+b.trace();',18)
check('bad left','return 0;','E621',vector+'Matrix2 wrong(const Matrix2& a){return 2*a;}')
check('bad return','return 0;','E621',vector+'Matrix2 wrong(){return 2+3;}')
check('mixed types','return 0;','E621',vector+'class Other{public:int n;};Matrix2 wrong(const Matrix2& a,const Other& b){return a*b;}')
probe='#include <iostream>\nclass Box{public:int n;Box(int i){n=i;}Box operator+(const Box& rhs) const{Box r(n+rhs.n);return r;}~Box(){std::cout<<n;}};Box add(const Box& a,const Box& b){return a+b+a;}'
check('direct result lifetime','Box a(1);Box b(2);Box c=add(a,b);std::cout<<9;return c.n;',4,probe)
traces={'direct result lifetime':'39421'}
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['4','31']
     (OUT/'Matrix.exe').write_bytes(exe.read_bytes());(OUT/'matrix.s').write_bytes((base/'files/main.s').read_bytes())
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
