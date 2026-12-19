from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/inverse65';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/inverse65/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
from fractions import Fraction
traces={}
def matrix_test(label,values):
 a,b,c,d=map(Fraction,values);det=a*d-b*c
 expected=[d/det,-b/det,-c/det,a/det]
 code='Matrix2 a('+','.join(map(str,values))+');Matrix2 v=a.inverse();Matrix2 p=a*v;Matrix2 q=v*a;'
 for obj,items in [('v',expected),('p',[1,0,0,1]),('q',[1,0,0,1])]:
  for k,x in enumerate(items):
   value=Fraction(x);lit=f'({value.numerator}.0/{value.denominator}.0)'
   code+=f'if(!near({obj}.m{k//2}{k%2},{lit}))return {k+1};'
 check(label,code+'return 0;',0)
for label,values in [('identity',(1,0,0,1)),('negative determinant',(1,2,3,4)),('swap',(0,1,1,0)),('fractional',(1.5,0.5,-2.25,3.75)),('diagonal',(-4,0,0,8)),('small determinant',(1,1,1,1.125))]:matrix_test(label,values)
setup='Matrix2 a(4.0,7.0,2.0,6.0);'
for name,expr in [('scale','Matrix2 b=a*0.25;return near(b.m01,1.75);'),('promotion','Matrix2 b=a*2;return near(b.m11,12.0);'),('compound','a*=0.5;return near(a.m01,3.5);'),('const receiver','const Matrix2& v=a;Matrix2 b=v.inverse();return near(b.m00,0.6);'),('field write','a.m00=2.75;a.m01+=0.25;return near(a.m00+a.m01,10.0);'),('singular guard','Matrix2 b(1,2,2,4);return near(b.determinant(),0.0);')]:check(name,setup+expr,1)
probe='class Sample{public:int first;double value;int last;Sample(){first=7;value=1.25;last=9;}void adjust(){value+=0.5;}double read() const{return value;}};'
check('mixed layout','Sample s;s.adjust();return s.first*10+s.last+int(s.read()*4);',86,probe)
check('external wide write','Sample s;s.value=3.5;s.value*=2;return s.first*10+s.last+int(s.value);',86,probe)
check('explicit this','Sample s;s.adjust();return int(s.read()*4);',7,probe.replace('value+=','this->value+='))
check('const field','const Sample s;s.value=1.0;return 0;','E501',probe)
check('double field initializer','return 0;','E651','class Bad{double x=1.0;};')
check('not object return',setup+'Matrix2 x=a.determinant();return 0;','E652')
check('mutable method on const','const Sample s;Sample b=s.clone();return 0;','E551',probe.replace('void adjust()', 'Sample clone(){Sample out;return out;}void adjust()'))
for direction in [1,-1]:
 ops=['Scale operator*(double d) const{Scale r(7);return r;}','Scale operator*(int i) const{Scale r(3);return r;}']
 check(str(direction)+' exact','Scale a(1);Scale x=a*2;Scale y=a*2.0;return x.n*10+y.n;',37,'class Scale{public:int n;Scale(int i){n=i;}'+''.join(ops[::direction])+'};')
check('named result after scalar','Box a(6);Box b=a.half();return b.n;',3,'class Box{public:int n;Box(int x){n=x;}Box half() const{int v=n/2;Box out(v);return out;}};')
check('shadowed name','Box a(8);Box b=a.clone();return b.n;',8,'class Box{public:int n;Box(int x){n=x;}Box clone() const{int v=n;{Box out(99);}Box out(v);return out;}};')
# Test CF and ZF independently of matrix arithmetic on the same native image.
for k,(lhs,rhs) in enumerate([(0.0,-1.0),(-1.0,0.0),(-2.5,-2.0),(-1.5,-1.5),(0.0,0.0),(0.000000001,-0.000000001),(3.5,2.25)]):
 code='double x='+format(lhs,'.10f')+';double y='+format(rhs,'.10f')+';'
 comparisons=[('<',lhs<rhs),('>',lhs>rhs),('<=',lhs<=rhs),('>=',lhs>=rhs),('==',lhs==rhs),('!=',lhs!=rhs)]
 for n,(op,expected) in enumerate(comparisons):code+='if((x'+op+'y)!='+str(int(expected))+')return '+str(n+1)+';'
 check('floating comparisons '+str(k),code+'return 0;',0,'')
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
   if exe.exists() and vmstate=='exited':
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    proc=subprocess.run([exe],cwd=base,timeout=3,capture_output=True);native=proc.returncode
    actual=proc.stdout.decode().replace('\r\n','\n');vmtext=ev('lab.get("output")').replace('\r\n','\n')
    if label=='demo':
     for output in (actual,vmtext):
      values=list(map(float,output.splitlines()))
      assert len(values)==4 and all(abs(v-ref)<1e-9 for v,ref in zip(values,[1,0,0,1])),output
     (OUT/'Inverse.exe').write_bytes(exe.read_bytes());(OUT/'inverse.s').write_bytes((base/'files/main.s').read_bytes())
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
