from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/gauss66';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/gauss66/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
def lit(x):return format(float(x),'.15f')
def system(label,A,x):
 n=len(A);rhs=[sum(a*b for a,b in zip(row,x)) for row in A]
 body='System s;'
 for i,row in enumerate(A):
  for j,v in enumerate(row+[rhs[i]]):body+=f's.a[{i}][{j}]={lit(v)};'
 body+=f'const System& input=s;System y=input.solve({n},0.000000000001);if(y.status!=0)return 9;'
 for i,v in enumerate(x):body+=f'if(s.magnitude(y.x[{i}]-({lit(v)}))>0.000000001)return {i+1};'
 body+=f'for(int i=0;i<{n};++i){{double r=-s.a[i][{n}];for(int j=0;j<{n};++j)r+=s.a[i][j]*y.x[j];if(s.magnitude(r)>0.000000001)return 10;}}return 0;'
 check(label,body,0)
system('one variable',[[4]],[-0.25])
system('zero pivot',[[0,1],[2,3]],[1.25,-2])
system('fractional',[[0.5,0.25],[0.125,1.5]],[-2,3.5])
system('tiny pivot',[[0.0000000000001,1],[2,1]],[2,3])
system('later pivot',[[1,2,3],[1,2,4],[0,3,4]],[2,-3,7])
for n in [4,5,6]:system(str(n)+' by '+str(n),[[n+1 if i==j else (i+j)%3-1 for j in range(n)] for i in range(n)],[i-2.5 for i in range(n)])
check('singular','System s;s.a[0][0]=1.0;s.a[0][1]=2.0;s.a[0][2]=3.0;s.a[1][0]=2.0;s.a[1][1]=4.0;s.a[1][2]=6.0;System y=s.solve(2,0.000000001);return y.status;',1)
check('invalid size','System s;System y=s.solve(7,0.00001);return y.status;',2)
check('negative tolerance','System s;System y=s.solve(2,-0.1);return y.status;',2)
check('pivot tolerance','System s;s.a[0][0]=0.00000001;s.a[0][1]=0.00000002;System a=s.solve(1,0.001);System b=s.solve(1,0.000000000001);return a.status*10+int(b.x[0]);',12)
probe='class Box{public:int first;double a[2][3];int last;Box(){first=1;last=2;}Box scaled(int i,double v) const{Box b;b.a[1][i]=v*2;return b;}};'
check('adjacent fields','Box b;b.a[1][2]=2.5;b.a[1][2]+=0.5;return b.first*100+b.last*10+int(b.a[1][2]);',123,probe)
check('argument conversion','Box b;Box y=b.scaled(1,3);return int(y.a[1][1]);',6,probe)
check('nested argument','Box b;int i=0;Box y=b.scaled(i++,half(7));return i*10+int(y.a[1][0]);',17,probe+'double half(int n){return n/2.0;}')
check('arity','Box b;Box y=b.scaled(0);return 0;','E661',probe)
check('wrong type','Box b;int i=2;Box y=b.scaled(0,&i);return 0;','E661',probe)
check('readonly array','Box b;const Box& v=b;v.a[0][0]=4.0;return 0;','E501',probe)
check('missing indices','Box b;return int(b.a);','E662',probe)
check('floating row','Box b;return int(b.a[0.5][0]);','E662',probe)
check('floating column','Box b;b.a[0][1.25]=7.0;return 0;','E662',probe)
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
      assert len(values)==3 and all(abs(v-ref)<1e-9 for v,ref in zip(values,[2,3,-1])),output
     (OUT/'Gauss.exe').write_bytes(exe.read_bytes());(OUT/'gauss.s').write_bytes((base/'files/main.s').read_bytes())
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
