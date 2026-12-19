"""Probe a pinned unmodified clistats translation unit; preserves first diagnostics."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright,inspect_obj
from pathlib import Path
import json,tempfile,ctypes,sys
SRC=ROOT/'examples/clistats95';OUT=ROOT/'out/clistats95';OUT.mkdir(parents=True,exist_ok=True)
def main():
 meta=json.loads((SRC/'sources.json').read_bytes());files={n:(SRC/n).read_bytes() for n in meta['files']};assert all(sha(files[n])==v['sha256'] for n,v in meta['files'].items())
 result={'passed':False,'repo':meta['repo'],'commit':meta['commit'],'license':meta['license'],'source':{n:sha(b) for n,b in files.items()},'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'units':{},'first_failure':None}
 def save():(OUT/'probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'c',[])
  try:
   # local extension accepts flat basenames; source bytes remain untouched in examples.
   for n,raw in files.items():
    if n.endswith(('.cpp','.hpp','.h')):(w.files/Path(n).name).write_bytes(raw)
   units=['clistats','clistatstest']
   for unit in units:
    try:
     w.build('objcompile '+unit);obj=(w.files/(unit+'.obj')).read_bytes();result['units'][unit]={'passed':True,'sha256':sha(obj),'object':inspect_obj(obj)};save()
    except Exception as e:
     result['first_failure']={'unit':unit,'error':str(e),'status':w.ev("lab.vars['v状态'].value"),'diagnostic':w.ev("lab.vars['v错误'].value")};save();break
  finally:w.close();b.close();save()
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
