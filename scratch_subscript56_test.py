from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re
OUT=ROOT/'out/subscript56';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/subscript56/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
def add(label,expr,expected,helpers,setup=''):
 cases.append((label,helpers+'\nint main(){\n    '+setup+'return '+expr+';\n}',expected))
def check(label,body,expr,expected,setup='A a;',extra=''):
 add(label,expr,expected,'class A{public:int x;int data[4];'+body+'};'+extra,setup)
view='A a;const A& v=a;'
for direction in [1,-1]:
 prefix=str(direction)+' '
 op=''.join(['int& operator[](int i){return data[i];}','const int& operator[](int i) const{return data[i];}'][::direction])
 for name,code,expr,expected in [
  ('assign','a[2]=6;','v[2]',6),('compound','a[0]=4;a[1]=5;a[0]+=a[1];','a[0]',9),
  ('alias','a[0]=4;int& r=a[0];r++;','v[0]',5),('view','a[1]=4;const int& r=v[1];a[1]=8;','r',8),
  ('nested','a[0]=1;a[1]=2;a[2]=7;','v[a[v[0]]]',7),('nested write','a[2]=1;a[v[2]]=8;','v[1]',8),
  ('index once','a[0]=6;int i=0;a[i++]*=2;','i*10+a[0]',22),('post','a[2]=6;a[2]++;','v[2]',7),
  ('prefix','a[2]=6;++a[2];','v[2]',7),('decrement','a[0]=7;--a[0];a[0]--;','a[0]',5),
  ('copy','a[1]=8;int c=v[1];a[1]=5;','c',8),('loop','for(int i=0;i<4;i++){a[i]=i+1;}','v[1]+v[3]',6),
  ('const write','v[1]=4;','0','E501'),('const inc','v[0]++;','0','E501'),('const bind','int& r=v[0];','0','E505'),
  ('empty','','a[]','E561'),('multi','','a[0,1]','E561')]:check(prefix+name,op,expr,expected,view+code)
 f='int f(int& i){i+=4;return 1;}int f(const int& i){return 2;}'
 check(prefix+'alias argument',op,'a[0]*10+f(v[0])',72,view+'a[0]=3;f(a[0]);',f)
 check(prefix+'argument once',op,'i*10+a[0]',17,view+'int i=0;a[0]=3;f(a[i++]);',f)
 check(prefix+'arithmetic argument',op,'f(a[0]+1)',2,view+'a[0]=1;',f)
 check(prefix+'const dispatch',''.join(['int operator[](int i){return i+1;}','int operator[](int i) const{return i+5;}'][::direction]),'a[1]*10+v[1]',26,view)
 check(prefix+'index type',''.join(['int operator[](int i){return 4;}','int operator[](double d){return 9;}'][::direction]),'a[1]*10+a[2.5]',49)
check('reverse layout','int& operator[](int i){return data[3-i];}int last(){return data[3];}','a.last()',17,'A a;a[0]=17;')
check('external','int& operator[](int);const int& operator[](int) const;','v[1]',5,view+'a[1]=5;','int& A::operator[](int i){return data[i];}const int& A::operator[](int i) const{return data[i];}')
check('read only return','const int& operator[](int i) const{return data[i];}','0','E551','A a;a[1]=5;')
check('value write','int operator[](int i){return i;}','0','E551','A a;a[1]=5;')
check('mutable only','int& operator[](int i){return data[i];}','v[1]','E511',view)
check('missing','','a[0]','E562')
check('no argument','int operator[](){return 1;}','0','E561')
check('extra argument','int operator[](int i,int j){return 2;}','0','E561')
check('default','int operator[](int i=1){return i;}','0','E561')
check('ref name','int& operator[](int i){return data[i];}','a[1]',8,'A a;a[1]=5;int& ref=a[1];ref+=2;ref++;')
check('ordinary array','','arr[1]',6,'int arr[2]={1,5};++arr[1];')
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
     assert proc.stdout.decode().splitlines()==ev('lab.get("output")').splitlines()==['31','51','2']
     (OUT/'Subscript.exe').write_bytes(exe.read_bytes());(OUT/'subscript.s').write_bytes((base/'files/main.s').read_bytes())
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
