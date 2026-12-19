from pathlib import Path as P
import sys,subprocess,json,hashlib,shutil,struct,concurrent.futures,tempfile,os
from tests.scratch_multi88_test import ROOT,sha,inspect_obj
OUT=ROOT/'out/stage104'

def accept():
 h=sha((ROOT/'ScratchVM.sb3').read_bytes())
 layout=json.loads((OUT/'layout.json').read_bytes());aliases=json.loads((ROOT/'out/stage103/aliases.json').read_bytes());objs=json.loads((ROOT/'out/bench7zr/objects/report.json').read_bytes())
 assert layout['passed'] and aliases['passed'] and objs['complete'] and all(o['sb3']==h for o in [layout,aliases,objs])
 assert len(layout['cases'])==8 and layout['cases'][1]['vm']==['exited',0,'8:24:40\n','',0,0]
 assert all(c['passed'] and c['previous_exe_preserved'] for c in layout['cases'][2:])
 assert sha((OUT/'Layout104.exe').read_bytes())==layout['image']
 assert aliases['cases'][0]['sha256']==aliases['cases'][-1]['sha256']==aliases['image']
 assert len(objs['units'])==4 and objs['units']['MyVector']['compiled']
 for name,row in objs['units'].items():
  if row['compiled']:
   assert inspect_obj((ROOT/'out/bench7zr/objects'/row['object']).read_bytes())==row['details']
  else:
   assert '行 326 ' not in row['diagnostic'] and 'Token ' in row['diagnostic']
 report=dict(passed=True,sb3=h,layout=layout['fields'],image=layout['image'],diagnostics=len(layout['cases'])-2,aliases_relink=aliases['image'],objects=objs['count'],units=objs['units'])
 (OUT/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print('verified',h,layout['cases'][1]['vm'],objs['count'],flush=True)
 return report

def main():
 OUT.mkdir(exist_ok=True,parents=True)
 subprocess.run([sys.executable,'-X','utf8','build_scratch_vm.py'],cwd=ROOT,check=True)
 for module in ['scratch_c_types104_test','scratch_decl103_test','objects_7zr']:
  subprocess.run([sys.executable,'-X','utf8','-m','tests.'+module],cwd=ROOT,check=True,timeout=180)
 accept()
if __name__=='__main__':main()
