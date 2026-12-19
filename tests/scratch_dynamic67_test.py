from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/dynamic67';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/dynamic67/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
base='Matrix a(2,3);'
for label,code,rc in [
 ('zero','return int(a(1,2));',0),
 ('fractional','a(1,2)=3.25;a(1,2)+=0.5;return int(a(1,2)*4);',15),
 ('stride','a(0,2)=7.0;a(1,0)=8.0;return int(a(0,2)*10+a(1,0));',78),
 ('adjacent','a(1,2)=17.5;return a.height()*10+a.width();',23),
 ('single evaluation','int k=0;a(1,k++)=4.5;return int(a(1,0)*10)+k;',46),
 ('readonly view','const Matrix& v=a;a(0,1)=5.5;return int(v(0,1)*2);',11),
 ('nested','a(0,1)=2.0;a(1,2)=7.0;return int(a(1,int(a(0,1))));',7),
 ('two buffers','Matrix b(1,1);a(0,0)=2.0;b(0,0)=3.0;return int(a(0,0)*10+b(0,0));',23),
 ('const write','const Matrix& v=a;v(0,0)=5.0;return 0;','E671'),
 ('missing argument','return int(a(1));','E511'),
 ('wrong argument','return int(a(0,1,2));','E511'),
 ('wrong rhs','Matrix x=a.solve(1);return 0;','E661')]:check(label,base+code,rc)
check('1 by 1','Matrix a(1,1);Matrix b(1,1);a(0,0)=0.25;b(0,0)=-2.0;Matrix x=a.solve(b);return int(-x(0,0));',8)
check('singular','Matrix a(2,2);Matrix b(2,1);a(0,0)=1.0;a(0,1)=2.0;a(1,0)=2.0;a(1,1)=4.0;Matrix x=a.solve(b);return x.status;',1)
check('nonsquare','Matrix a(2,3);Matrix b(2,1);Matrix x=a.solve(b);return x.status;',2)
check('rhs height','Matrix a(2,2);Matrix b(3,1);Matrix x=a.solve(b);return x.status;',2)
check('fractional pivot','Matrix a(2,2);Matrix b(2,1);a(0,1)=2.0;a(1,0)=0.5;a(1,1)=1.0;b(0,0)=4.0;b(1,0)=3.5;Matrix x=a.solve(b);return int(x(0,0)*10+x(1,0));',32)
check('repeat','int s=0;for(int i=1;i<=3;++i){Matrix a(i,i);Matrix b(i,1);for(int j=0;j<i;++j){a(j,j)=2.0;b(j,0)=6.0;}Matrix x=a.solve(b);s+=int(x(i-1,0));}return s;',9)
check('readonly escape','return 0;','E551','class Bad{double* p;public:double& operator()(int i) const{return p[i];}};')
check('wrong field','return 0;','E672','class Bad{int* p;public:double& operator()(int i){return p[i];}};')
check('scalar call','Box q;q(0)=9.0;return 0;','E671','class Box{public:double operator()(int i){return 1.5;}};')
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=90000)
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
      assert len(values)==3 and all(abs(v-ref)<1e-9 for v,ref in zip(values,[1,10,20])),output
     (OUT/'Dynamic.exe').write_bytes(exe.read_bytes());(OUT/'dynamic.s').write_bytes((base/'files/main.s').read_bytes())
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
