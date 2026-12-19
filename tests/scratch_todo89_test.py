"""Isolated upstream compile probe. Never treat compile-only as runtime acceptance."""
from tests.scratch_multi88_test import Workspace,ROOT,inspect_obj,sha,sync_playwright
from pathlib import Path
import json,tempfile,sys
SRC=ROOT/'examples/todo89';OUT=ROOT/'out/todo89';OUT.mkdir(exist_ok=True)
def read_inputs():
 meta=json.loads((SRC/'sources.json').read_bytes());files={}
 assert meta['commit']=='91178144cbf56037ca633cdedbaade4838cffa44'
 for name,m in meta['files'].items():
  raw=(SRC/name).read_bytes();assert sha(raw)==m['sha256'] and meta['commit'] in m['url']
  if name.endswith(('.h','.cpp')):files[name]=raw
 return files

def main():
 files=read_inputs();report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'source':{k:sha(v) for k,v in files.items()},'cases':[],'units':{},'compiled':False}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(tmp)/'compile',report['cases'])
   try:
    for n,raw in files.items():(w.files/n).write_bytes(raw)
    for n in ('main','todoFn'):
     try:w.build('objcompile '+n)
     except AssertionError:
      if not report['cases'][-1]['error']:raise
      report['cases'][-1]['context']=w.ev("()=>{let i=lab.vars['v游标'].value;return lab.vars['lToken'].value.slice(Math.max(0,i-6),i+8)}")
      print(report['cases'][-1]['context']);continue
     obj=(w.files/(n+'.obj')).read_bytes();report['units'][n]=inspect_obj(obj);(OUT/(n+'.obj')).write_bytes(obj)
    assert all((w.files/k).read_bytes()==v for k,v in files.items());report['compiled']=len(report['units'])==2
   finally:w.close();browser.close()
 finally:
  data=json.dumps(report,ensure_ascii=False,indent=2);(OUT/'compile.json').write_text(data,encoding='utf8')
  if len(report['cases'])==2 and not (OUT/'first.json').exists():(OUT/'first.json').write_text(data,encoding='utf8')
 if not report['compiled']:sys.exit(1)
if __name__=='__main__':main()
