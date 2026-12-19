"""Compile pinned upstream CsvScout files without modification; probe only, no claim of support."""
from scratch_multi88_test import Workspace,ROOT,sha,sync_playwright,inspect_obj
from pathlib import Path
import json,tempfile,subprocess,ctypes,hashlib,sys
SRC=ROOT/'examples/csv-scout95';OUT=ROOT/'out/csv95';OUT.mkdir(parents=True,exist_ok=True)
def main():
 meta=json.loads((SRC/'sources.json').read_bytes());files={n:(SRC/n).read_bytes() for n in meta['files']};assert all(sha(files[n])==v['sha256'] for n,v in meta['files'].items())
 old=json.loads((OUT/'probe.json').read_bytes()) if (OUT/'probe.json').exists() else {}
 result={'passed':False,'repo':meta['repo'],'commit':meta['commit'],'license':meta['license'],'source':{n:sha(b) for n,b in files.items()},'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'units':{},'commands':[],'first_failure':None,'attempts':old.get('attempts',[])}
 def save(): (OUT/'probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'csv',[])
  try:
   # TurboWarp's local-file bridge deliberately exposes flat basenames; retain
   # exact upstream bytes while mirroring the accepted project file layout.
   for n,raw in files.items():
    if n.endswith(('.cpp','.hpp','.h')):(w.files/Path(n).name).write_bytes(raw)
   (w.files/'project.txt').write_text('objcompile tests\n',encoding='utf8')
   units=[sys.argv[1]] if len(sys.argv)>1 and sys.argv[1] in ('main','tests') else ['tests','main']
   for unit in units:
    try:
     w.build('objcompile '+unit)
     obj=(w.files/(unit+'.obj')).read_bytes();result['units'][unit]={'passed':True,'object':inspect_obj(obj),'sha256':sha(obj)};save()
    except Exception as e:
     msg,err=w.ev("[lab.vars['v状态'].value,lab.vars['v错误'].value]");result['first_failure']={'unit':unit,'error':str(e),'status':msg,'diagnostic':err,'sources':{n:sha(v) for n,v in files.items()}};save();break
   if result['units'].get('tests',{}).get('passed'):
    try:
     (w.files/'project.txt').write_text('objlink tests\n',encoding='utf8');before=set(p.name for p in w.files.glob('*.obj'))
     (w.files/'project.txt').write_text('coff tests\n',encoding='utf8');w.build('objlink tests')
     image=w.exe.read_bytes();result.update(image=sha(image),runtime=None);(OUT/'CsvScoutTests.exe').write_bytes(image)
     n=subprocess.run([str(w.exe)],capture_output=True,timeout=10);w.ev("async()=>{lab.set('status','idle');await lab.start(lab.get('image'))}");w.page.wait_for_function("['exited','fault','input'].includes(lab.get('status'))&&lab.get('load')===''",timeout=30000)
     vm=w.ev("()=>({status:lab.get('status'),code:lab.get('exitCode'),out:lab.get('output'),err:lab.get('error'),alloc:lab.list('alloc').length,handles:lab.list('handles').length})")
     result['runtime']={'windows':n.returncode,'stdout':n.stdout.decode(errors='replace'),'stderr':n.stderr.decode(errors='replace'),'vm':vm};result['passed']=n.returncode==0 and not n.stdout and not n.stderr and vm['status']=='exited' and vm['code']==vm['alloc']==vm['handles']==0 and not vm['err'];save()
    except Exception as e:
     if not result['first_failure']:result['first_failure']={'unit':'link/runtime','error':str(e),'status':w.ev("lab.vars['v状态'].value"),'diagnostic':w.ev("lab.vars['v错误'].value")};save()
  finally:
   w.close();b.close()
   if result['first_failure']:
    result['attempts'].append({'sb3':result['sb3'],'unit':result['first_failure']['unit'],'diagnostic':result['first_failure']['diagnostic'],'source':result['source']})
   elif result['passed']:result['attempts'].append({'sb3':result['sb3'],'unit':'complete','diagnostic':'passed','source':result['source']})
   save()
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

