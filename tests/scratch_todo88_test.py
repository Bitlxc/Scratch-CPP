"""Compile each unmodified upstream translation unit in a clean TurboWarp project."""
from tests.scratch_multi88_test import Workspace, sha, inspect_obj, ROOT, sync_playwright
from pathlib import Path
import json, tempfile, sys, ctypes
SRC=ROOT/'examples/todo88'; OUT=ROOT/'out/todo88';OUT.mkdir(parents=True,exist_ok=True)
def sources():
 meta=json.loads((SRC/'sources.json').read_bytes());files={}
 for name,record in meta['files'].items():
  raw=(SRC/name).read_bytes();assert sha(raw)==record['sha256'] and meta['commit'] in record['url']
  if name.endswith(('.cpp','.h')):files[Path(name).name]=raw
 return files

import subprocess
MENU='///---TO-DO Manager---///\n\n-------------------------------\n[C] Create a Task\n[V] View a Task\n[S] Show All Tasks\n[Q] Quit\n\n-------------------------------\n'
CREATE='Create a Task\nTask Title: Task Description: New task created successfully!\n'
VIEW='View a Task\nEnter Task Title: '
SHOW='Showing all tasks...\n'
BYE='Bye.\n'
def item(i,title,desc):return f'\nTask ID: {i}\nTitle: {title}\nDescription: {desc}\nStatus: Ongoing\n\n----------------------------------------\n'
def scenarios():
 yield 'quit','Q\n',''
 yield 'empty','V\nS\n?\nQ\n','View a Task\nNo existing tasks.\n'+SHOW+'No command applicable, try again.\n'
 yield 'create','C\nfirst item\nread a book\nS\nQ\n',CREATE+SHOW+item(1,'first item','read a book')
 yield 'lookup','C\nAlpha\nold\nC\nBeta\nnew\nV\nAlpha\nV\ngone\nS\nQ\n',CREATE*2+VIEW+'Task Found!\nTask ID: 1\nTask Title: Alpha\nTask Description: old\nStatus: Ongoing\n'+VIEW+'No such task exists.\n'+SHOW+item(1,'Alpha','old')+item(2,'Beta','new')
 yield 'growth',''.join(f'C\nTask {i}\nDetail {i}\n' for i in range(1,13))+'S\nQ\n',CREATE*12+SHOW+''.join(item(i,f'Task {i}',f'Detail {i}') for i in range(1,13))
 yield 'utf8','C\n读书\n第一章\nS\nQ\n',CREATE+SHOW+item(1,'读书','第一章')

 yield 'empty-fields','C\n\n\nS\nQ\n',CREATE+SHOW+item(1,'','')
 yield 'long','C\n'+'A'*300+'\n'+'b'*600+'\nS\nQ\n',CREATE+SHOW+item(1,'A'*300,'b'*600)

def exercise(w,report):
 assert all(p.suffix=='.obj' for p in w.files.iterdir())
 raw=w.build('objlink main task',MENU+BYE,stdin='Q\n');(OUT/'Todo.exe').write_bytes(raw)
 report['image']=sha(raw);report['runs']=[]
 for name,stdin,body in scenarios():
  expected=MENU+body+BYE
  row={'name':name,'input':stdin,'expected':expected,'passed':False};report['runs'].append(row)
  if name=='quit':
   row.update(passed=True,vm=report['cases'][-1]['vm'],windows=report['cases'][-1]['windows'],stdout=report['cases'][-1]['stdout']);continue
  native=subprocess.run([str(w.exe)],cwd=w.exe.parent,input=stdin.encode(),capture_output=True,timeout=5)
  row.update(windows=native.returncode,stdout=native.stdout.decode('utf8','replace').replace('\r\n','\n'),stderr=native.stderr.decode('utf8','replace'))
  w.ev("async()=>{lab.set('status','idle');await lab.start(lab.get('image'))}")
  w.page.wait_for_function("lab.get('load')===''&&['input','fault','exited'].includes(lab.get('status'))",timeout=25000)
  assert w.ev("lab.get('image')")==raw.hex()
  w.ev('s=>lab.feed(s,true)',stdin);w.page.wait_for_function("['exited','fault'].includes(lab.get('status'))",timeout=35000)
  state=w.ev("[lab.get('status'),lab.get('exitCode'),lab.get('output'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length]");row['vm']=state
  row['passed']=state==['exited',0,expected,'',0,0] and row['stdout']==expected and not row['stderr'] and native.returncode==0
  print(name,row['passed'],state[:2],state[3:],native.returncode,flush=True)
  if not row['passed']:
   for key,val in [('native',row['stdout']),('vm',state[2])]:
    at=next((j for j,(x,y) in enumerate(zip(val,expected)) if x!=y),min(len(val),len(expected)))
    print(key,at,repr(val[at:at+120]),'expected',repr(expected[at:at+120]),flush=True)
   raise AssertionError(name)
 assert w.build('objlink task main',MENU+BYE,stdin='Q\n')!=raw
 w.build('objlink main',error='未定义符号');report['passed']=True

def relink_probe():
 raw=sources();log=[];evidence={'cases':log,'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes())}
 with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'relink',log)
  try:
   for name in ('task','main'):(w.files/(name+'.obj')).write_bytes((OUT/(name+'.obj')).read_bytes())
   for cmd in ('objlink task main','objlink main task','objlink task main'):
    try:w.build(cmd,MENU+BYE,stdin='Q\n')
    except Exception as e:
     print(str(e)[:500],flush=True);evidence['failure']=str(e)[:500];break
  finally:
   evidence['state']=w.ev("[lab.get('status'),lab.get('error'),lab.vars['v状态'].value,lab.get('steps'),lab.get('inputAt')]");w.close();browser.close()
   (OUT/'relink.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf8')

def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 raw=sources();report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'source':{k:sha(v) for k,v in raw.items()},'units':{},'cases':[],'passed':False}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
   w=Workspace(browser,Path(d)/'source',report['cases'])
   try:
    for name,data in raw.items():(w.files/name).write_bytes(data)
    for module in ('task','main'):
     try:w.build('objcompile '+module)
     except AssertionError:
      if not report['cases'][-1]['error']:raise
      report['cases'][-1]['context']=w.ev("()=>{const i=lab.vars['v游标'].value;return lab.vars['lToken'].value.slice(Math.max(0,i-6),i+6)}")
      print(report['cases'][-1]['context'],flush=True);continue
     data=(w.files/(module+'.obj')).read_bytes();report['units'][module]=inspect_obj(data);(OUT/(module+'.obj')).write_bytes(data)
    assert all((w.files/k).read_bytes()==v for k,v in raw.items())
   finally:w.close()
   if len(report['units'])==2:
    link=Workspace(browser,Path(d)/'objects',report['cases'])
    try:
     for name in report['units']:(link.files/(name+'.obj')).write_bytes((OUT/(name+'.obj')).read_bytes())
     exercise(link,report)
    finally:link.close()
   browser.close()
  report['compiled']=len(report['units'])==2
 finally:
  data=json.dumps(report,indent=2,ensure_ascii=False);(OUT/'report.json').write_text(data,encoding='utf8')
  if not (OUT/'first.json').exists() and report['cases']:(OUT/'first.json').write_text(data,encoding='utf8')
 if not report['compiled']:sys.exit(1)
if __name__=='__main__':
 if '--probe' in sys.argv:relink_probe()
 else:main()
