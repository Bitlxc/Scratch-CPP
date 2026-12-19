from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re,sys
OUT=ROOT/'out/defaults52';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/defaults52/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
def add(label,expr,expected,helpers,setup=''):
 cases.append((label,helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}',expected))
for order in [0,1]:
 defs=['int cost(int a,int b=5,int c=2){return a*b+c;}','double cost(double a,double b=1.5){return a*b;}']
 helpers=''.join(defs[::1 if not order else -1])
 for expr,v in [('cost(3)',17),('cost(3,7)',23),('cost(3,7,0)',21),('cost(2.0)',3),('cost(2.0,4.0)',8),('cost(true)',7),('cost(cost(2))',62),('cost(2,3.0)','E512'),('cost()','E511'),('cost(1,2,3,4)','E511')]:add(str(order)+expr,expr,v,helpers)
for typ,val,want in [('int','-7',-7),('int','+9',9),('int','0',0),('int','1.75',1),('int',"'A'",65),('double','2.75',2),('double','-3.75',-3),('double','5',5),('bool','true',1),('bool','false',0),('bool','0.5',1),('char',"'Q'",81),('char',"'\\n'",10)]:
 add(typ+val,'f()',want,'int f('+typ+' x='+val+'){return x;}')
add('same rank','f(1)','E512','int f(int n){return 1;}int f(int n,int b=2){return 2;}')
add('zero ambiguous','f()','E512','int f(int n=1){return 1;}int f(double n=2){return 2;}')
add('gap','0','E522','int f(int a=2,int b){return a+b;}')
add('duplicate','0','E521','int f(int x=1);int f(int y=1){return y;}')
add('runtime expression','0','E523','int f(int x=1+2){return x;}')
add('function expression','0','E523','int f(int x=foo()){return x;}')
add('reference default','0','E523','int f(const int& x=3){return x;}')
add('prototype','f()',9,'int f(int a=9);int f(int x){return x;}')
add('later default','f()',9,'int f(int x){return x;}int f(int a=9);')
add('accumulate','f()',35,'int f(int a,int b=5);int f(int a=3,int b);int f(int x,int y){return x*10+y;}')
add('not yet visible','0','E511','int f(int x);int g(){return f();}int f(int x=2){return x;}')
add('recursion','f(4)',10,'int f(int n,int a=0){if(n==0)return a;return f(n-1,a+n);}')
add('side effect','n*10+x',34,'int f(int x,int y=2){return x+y;}','int n=2;int x=f(n++);')
add('nested','f(f(),f(1))',7,'int f(int x=2,int y=2){return x+y;}int unused(){return 0;}')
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['17','23','21','4.5']
     (OUT/'Defaults.exe').write_bytes(exe.read_bytes());(OUT/'defaults.s').write_bytes((base/'files/main.s').read_bytes())
    if native>=2**31:native-=2**32
   passed=native==expected and code==expected
  else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
  if isinstance(expected,str):
   pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
   if pos:
    tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
   else:passed=False
  report['cases'].append(dict(label=label,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,passed=passed))
  if not passed:print('FAIL',label,msg,vmstate,code,native,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
