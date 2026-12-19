from debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import tempfile,json,subprocess,hashlib,re

def run_cases(OUT,cases,unique,traces,lines,stem,class_counts=None,inputs=None,headers=None,arguments=None,check_panel=None,prepare_files=None,verify_files=None,expected_stderr=None):
 report={'sb3':hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest(),'cases':[]}
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();exe=base/'out/main.exe'
  for filename,text in (headers or {}).items(): (base/'files'/filename).write_text(text,encoding='utf8')
  s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');page=browser.new_page();page.goto(s.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=25000);ev=page.evaluate;ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'")
  for label,source,expected in cases:
   exe.unlink(missing_ok=True);(base/'files/main.cpp').write_bytes(source.encode('utf8'))
   if prepare_files:prepare_files(label,page,base)
   args=(arguments or {}).get(label,[])
   if arguments is not None:page.locator('#vm-args').fill(json.dumps(args))
   ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
   page.wait_for_function("String(lab.vars['v状态'].value).startsWith('失败')||String(lab.vars['v状态'].value).startsWith('成功')&&lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=90000)
   stdin=(inputs or {}).get(label,'')
   if ev("lab.get('status')==='input'") and inputs is not None:
    ev('s=>lab.feed(s,true)',stdin)
    page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=20000)
   msg,vmstate,code=ev("[lab.vars['v状态'].value,lab.get('status'),lab.get('exitCode')]")
   instances=ev("lab.vars['l模板实例名'].value.slice()")
   definitions=ev("lab.vars['l函数名'].value.filter(n=>String(n).includes('#tpl#'))")
   classes,layouts,methods=ev("[lab.vars['l类实例名'].value.slice(),lab.vars['l类名'].value.map((n,i)=>[n,lab.vars['l类大小'].value[i]]).filter(x=>String(x[0]).includes('#cls#')),lab.vars['l函数名'].value.filter(n=>String(n).includes('#cls#'))]")
   native=None;actual=None;vmtext=None;native_err='';vm_err='';err_expected=(expected_stderr or {}).get(label,'')
   allocations=ev("lab.list('alloc').length") if vmstate=='exited' else None
   if isinstance(expected,int):
    if exe.exists() and vmstate=='exited':
     assert ev("lab.get('image')")==exe.read_bytes().hex()
     proc=subprocess.run([exe,*args],cwd=base,input=stdin.encode(),timeout=3,capture_output=True);native=proc.returncode
     actual=proc.stdout.decode().replace('\r\n','\n');vmtext=ev('lab.get("output")').replace('\r\n','\n')
     if expected_stderr is not None:
      native_err=proc.stderr.decode().replace('\r\n','\n');vm_err=ev('lab.get("stderrText")').replace('\r\n','\n')
      if vm_err and vmtext.endswith(vm_err):vmtext=vmtext[:-len(vm_err)]
     if label=='demo':
      assert actual.splitlines()==vmtext.splitlines()==lines,(actual,vmtext)
      (OUT/(stem+'.exe')).write_bytes(exe.read_bytes());(OUT/(stem.lower()+'.s')).write_bytes((base/'files/main.s').read_bytes())
     if native>=2**31:native-=2**32
    passed=native_err==vm_err==err_expected and actual==vmtext and native==expected and code==expected and allocations==0 and len(instances)==unique.get(label,len(instances)) and sorted(instances)==sorted(definitions) and len(set(instances))==len(instances) and (label not in traces or actual==vmtext==traces[label])
    if class_counts is not None:
     passed=passed and len(classes)==class_counts.get(label,1) and sorted(classes)==sorted(n for n,_ in layouts) and len(set(methods))==len(methods)
   else:passed=bool(msg.startswith('失败') and expected in msg and re.search(r'行 [1-9]\d* 列 [1-9]\d*',msg) and not exe.exists())
   if isinstance(expected,str):
    pos=re.search(r'「(.*?)」.*行 (\d+) 列 (\d+)',msg)
    if pos:
     tok,line,col=pos.groups();passed=passed and source.splitlines()[int(line)-1][int(col)-1:].startswith(tok)
    else:passed=False
   report['cases'].append(dict(label=label,args=args,stdin=stdin,source=source,expected=expected,compiler=msg,vm=code if vmstate=='exited' else vmstate,windows=native,classes=classes,layouts=layouts,methods=methods,instances=instances,definitions=definitions,stdout=actual,stderr=native_err,vmstderr=vm_err,vmtext=vmtext,trace=traces.get(label),allocations=allocations,passed=passed))
   if passed and verify_files and isinstance(expected,int):report['cases'][-1]['files']=verify_files(label,page,base)
   if label=='demo' and passed and check_panel:report['panel']=check_panel(page)
   if not passed:print('FAIL',label,msg,vmstate,code,native,allocations,actual,vmtext,repr(native_err),repr(vm_err),flush=True)
  browser.close();s.shutdown()
 report['passed']=sum(c['passed'] for c in report['cases']);report['positive']=sum(isinstance(c['expected'],int) for c in report['cases']);report['negative']=len(cases)-report['positive']
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report['passed'],len(cases),report['positive'],report['negative']);assert report['passed']==len(cases)
