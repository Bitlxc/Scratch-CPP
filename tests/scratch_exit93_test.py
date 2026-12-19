from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,json,sys
OUT=ROOT/'out/diff93';OUT.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'calls',[]);rows=[]
 try:
  for kind,decl,arg in [('string','std::string','s'),('vector','Rows','xs'),('borrowed','const Rows&','xs')]:
   for explicit in (False,True):
    pre='#include <vector>\n#include <string>\n#include <iostream>\nusing Rows=std::vector<std::string>;\n'
    (w.files/'main.cpp').write_text(pre+'void use('+decl+' v){std::cout<<v.size();'+('return;' if explicit else '')+'} int main(){std::string s="abc";Rows xs;xs.push_back(s);for(int i=0;i<5;i++)use('+arg+');return 0;}')
    try:w.build('coff main','33333' if kind=='string' else '11111')
    except AssertionError:pass
    row=w.log[-1];rows.append(dict(kind=kind,explicit=explicit,**row));print(kind,explicit,row.get('vm'),row.get('windows'),row['status'])
 finally:w.close();b.close()
 report={'cases':rows,'passed':all(r['passed'] for r in rows),'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes())};(OUT/('lifetime-before.json' if '--baseline' in sys.argv else 'lifetime.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if not report['passed'] and '--baseline' not in sys.argv:sys.exit(1)
