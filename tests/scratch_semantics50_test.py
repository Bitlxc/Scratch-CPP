"""Phase 50: compile each input with Scratch blocks, check success and diagnostics separately."""
from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re,sys
OUT=ROOT/'out/semantics50';OUT.mkdir(exist_ok=True)
cases=[]
def case(label,body,expected,helpers=''):
 src=helpers+'\nint main(){\n    '+body+'\n}'
 cases.append((label,src,expected))
read='int readOnly(const int& n){return n;}'
bump='void bump(int& n){n+=1;}'
for typ in ['int','bool','char','double']:
 val=dict(int='3',bool='true',char="'A'",double='3.5')[typ]
 for spelling in ['const '+typ,typ+' const']:
  for op in ['x=0','x+=1','x-=1','++x','x--']:
   case(spelling+' '+op,spelling+' x='+val+'; '+op+';return 0;','E501')
  case(spelling+' uninitialized',spelling+' x;return 0;','E504')
  case(spelling+' shadow',spelling+' x='+val+';{int x=1;x++;}return 9;',9)
for expr,ans in [('7',7),('2+6',8),('-9',-9),('3*4',12),('10/2',5),('8%3',2),('3.75',3),('true',1),('1<2',1),('(9+7)',16)]:
 case('temporary '+expr,'return readOnly('+expr+');',ans,read)
 case('nonconst '+expr,'bump('+expr+');return 0;','E506',bump)
for typ in ['const int','int const']:
 case(typ+' scalar',typ+' n=5;return n;',5)
 case(typ+' mutable ref',typ+' n=5;int& a=n;return a;','E505')
 case(typ+' pass',typ+' n=5;bump(n);return 0;','E505',bump)
 case(typ+' array',typ+' a[2]={3,4};return a[1];',4)
 case(typ+' array-write',typ+' a[2]={3,4};a[0]=8;return 0;','E501')
 case(typ+' array-decay',typ+' a[2]={3,4};int* p=a;return 0;','E503')
 case(typ+' address',typ+' n=5;int* p=&n;return 0;','E503')
 case(typ+' comma',typ+' a=1,b=2;b=8;return a;','E501')
 case(typ+' read-ref',typ+' n=5;return readOnly(n);',5,read)
 case(typ+' scope','int x=4;{'+typ+' x=5;}x+=1;return x;',5)
 for op in ['*p=1','*p+=2','p[0]=1','p[1]-=1','*(p+1)=7']:
  case(typ+'* '+op,'int a[2]={1,2};'+typ+'* p=a;'+op+';return 0;','E502')
 case(typ+'* rebind','int a=1,b=2;'+typ+'* p=&a;p=&b;return *p;',2)
 case(typ+'* read','int a[2]={2,4};'+typ+'* p=a;p++;return *p;',4)
 case(typ+'* leak','int a=1;'+typ+'* p=&a;int* q=p;return *q;','E503')
 case(typ+'* const','int a=4;'+typ+'* const p=&a;return *p;',4)
 case(typ+'* const write','int a=4;'+typ+'* const p=&a;*p=5;return a;','E502')
for op in ['p++','--p','p+=1','p-=1','p=&b']:
 case('fixed '+op,'int a=2,b=4;int* const p=&a;'+op+';return a;','E501')
case('fixed writable','int a=1;int* const p=&a;*p=9;return a;',9)
case('ref alias','int n=2;const int& x=n;n=6;return x;',6)
case('ref lifetime','int n=2;const int& x=n+5;n=9;return x;',7)
case('ref write','int n=2;const int& x=n;x=7;return n;','E501')
case('two temporaries','return sum(3,5);',8,'int sum(const int& a,const int& b){return a+b;}')
case('nested temporary','return readOnly(readOnly(9)+2);',11,read)
case('mutable','int n=6;bump(n);return n;',7,bump)
case('ref body','return bad(3);','E501','int bad(const int& x){x=4;return x;}')
case('ptr body','int x=2;return bad(&x);','E502','int bad(const int* p){*p=7;return *p;}')
case('read pointer','const int x=2;return get(&x);',2,'int get(const int* p){return *p;}')
case('ptr leak','const int x=2;return get(&x);','E503','int get(int* p){return *p;}')
case('cin','const int x=2;cin>>x;return x;','E501')
case('multilevel local','int x=1;int* p=&x;const int** pp=&p;return 0;','E509')
case('multilevel formal','return 0;','E509','int read2(const int** p){return **p;}')
case('fixed mutable element','int x=6;int* const p=&x;int& y=p[0];y=3;return x;',3)
case('fixed const element','int x=6;const int* const p=&x;int& y=p[0];return y;','E505')
case('trailing const formal','return get(8);',8,'int get(int const& n){return n;}')
cases.append(('example',(ROOT/'examples/semantics50/main.cpp').read_text(encoding='utf8'),19))
assert len(set(s for _,s,_ in cases))==len(cases)>=100
report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
 s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
 for label,source,expected in cases:
  exe.unlink(missing_ok=True);(base/'files/main.cpp').write_text(source,encoding='utf8')
  ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
  page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=6500)
  msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
  native=None
  if isinstance(expected,int):
   if exe.exists() and vmstate=='exited' and code==expected:
    assert ev("lab.get('image')")==exe.read_bytes().hex()
    native=subprocess.run([exe],cwd=base,timeout=3,capture_output=True).returncode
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
  if not passed:print('FAIL',label,msg,vmstate,code,flush=True)
 browser.close();s.shutdown()
report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
