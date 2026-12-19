from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re,sys
OUT=ROOT/'out/overload51';OUT.mkdir(exist_ok=True)
cases=[]
def case(label,expr,expected,helpers,setup=''):
 src=helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}'
 cases.append((label,src,expected))
example=(ROOT/'examples/overload51/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
T=['int','double','bool','char'];values=['5','1.5','true',"'A'"]
def declaration(i):return 'int pick('+T[i]+' n){return '+str(i+1)+';}'
for order in [T,T[::-1]]:
 helpers=''.join(declaration(T.index(t)) for t in order)
 for label,expr,correct in [('integer','5',1),('double','1.5',2),('bool','true',3),('character',"'A'",4),('comparison','3<4',3),('floating comparison','1.5>2.5',3),('nested','pick(false)',1),('logical','true&&false',3),('sum','2+3',1),('mixed','2+1.5',2)]:case(label+' '+order[0],'pick('+expr+')',correct,helpers)
for i in range(4):
 for j in range(i+1,4):
  for k,x in enumerate(values):
   def rank(a,b):return 0 if a==b else 1 if a in (2,3) and b==0 else 2
   u,v=rank(k,i),rank(k,j)
   case('pair '+str((i,j,k)),'pick('+x+')','E512' if u==v else (i+1 if u<v else j+1),declaration(i)+declaration(j))
case('mixed left','f(1,2.0)',1,'int f(int a,double b){return 1;}int f(double a,int b){return 2;}')
case('mixed right','f(1.5,2)',2,'int f(int a,double b){return 1;}int f(double a,int b){return 2;}')
case('cross','f(1,1)','E512','int f(int a,double b){return 1;}int f(double a,int b){return 2;}')
case('rank not sum','f(1,2,3)','E512','int f(int x,int y,double z){return 1;}int f(double x,double y,int z){return 2;}')
case('arity','f()+f(1)+f(1,2)',7,'int f(){return 1;}int f(int a){return 2;}int f(int a,int b){return 4;}')
case('missing arg','f()','E511',declaration(0).replace('pick','f'))
case('extra arg','pick(1,2)','E511',declaration(0)+declaration(1))
case('unsupported pointer','pick(&x)','E511',declaration(0)+declaration(1),'int x=1;')
case('prototype','f(1)+f(2.0)',3,'int f(int n);int f(double m);int f(double y){return 2;}int f(int x){return 1;}')
case('recursive','f(5)',120,'int f(double d){return 0;}int f(int n){if(n<2)return 1;return n*f(n-1);}')
case('convert left','f(3,2)',32,'int f(double a,int b){return int(a)*10+b;}')
case('convert right','f(3,2.75)',32,'int f(int a,int b){return a*10+b;}')
case('convert both','f(3,2.75)',32,'int f(double a,int b){return int(a)*10+b;}')
case('side effects','z*10+i',32,'int f(double a){return int(a)+2;}int f(int a,int b){return 0;}','int i=1;int z=f(i++);')
case('return conflict','0','E513','int f(int a){return 1;}double f(int b){return 1.0;}')
case('prototype conflict','0','E513','int f(int a);double f(int b);')
case('duplicate','0','E514','int f(int a){return 1;}int f(int b){return 2;}')
case('top const','0','E514','int f(int a){return 1;}int f(const int b){return 2;}')
case('const reference','readOnly(7)',7,'int readOnly(const int& n){return n;}')
case('bool conversion','f(0.5)',1,'int f(bool a){return a;}')
case('convert char','f(67)',67,'int f(char a){return a;}')
if '--quick' in sys.argv:cases=cases[:5]+cases[-21:]
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=12000)
  msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
  native=None
  if isinstance(expected,int):
   if exe.exists() and vmstate=='exited' and code==expected:
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    proc=subprocess.run([exe],cwd=base,timeout=3,capture_output=True);native=proc.returncode
    if label=='demo':
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['5','4']
     (OUT/'Overload.exe').write_bytes(exe.read_bytes());(OUT/'overload.s').write_bytes((base/'files/main.s').read_bytes())
    if native>=2**31:native-=2**32
   passed=native==expected and code==expected
  else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
  if isinstance(expected,str):
   pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
   if pos:
    tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
   else:passed=False
   if label=='const int x=0':passed=passed and '行 3 列 20' in msg
   if label=='nonconst 7':passed=passed and '行 3 列 10' in msg
  report['cases'].append(dict(label=label,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,passed=passed))
  if not passed:print('FAIL',label,msg,vmstate,code,native,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
