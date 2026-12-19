"""Check process error returns at several expression-stack depths on both runtimes."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import json,subprocess,ctypes,tempfile,sys
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 cases=[('empty-end','Rows r;r.erase(r.end());'),('nonempty-end','Rows r;r.push_back("item");r.erase(r.end());'),('past-end','Rows r;r.push_back("item");r.erase(r.end()+1);'),('reversed','Rows r;r.push_back("a");r.erase(r.end(),r.begin());'),('index','Rows r;cout<<r[0];'),('depth','Rows r;cout<<1+2*stoi("2147483649");'),('overflow','return stoi("2147483649");')]
 log=[];rep={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':log,'passed':False}
 with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(d)/'errors',[])
  try:
   for name,body in cases:
    (w.files/'main.cpp').write_text('#include <vector>\n#include <string>\n#include <iostream>\nusing namespace std;using Rows=std::vector<std::string>;int main(){'+body+'return 77;}',encoding='utf8')
    try:w.build('coff main','',3)
    except AssertionError:pass
    row=w.log[-1];vm=row.get('vm',[]);native=row.get('windows');ok=vm[:4]==['exited',3,'',''] and native==3 and row.get('stdout')==''
    log.append(dict(name=name,source=body,compiler=row['status'],image=row.get('sha256'),vm=vm,native=native,correct_error_exit=ok))
    print(name,vm,native,flush=True)
   rep['passed']=all(r['correct_error_exit'] for r in log)
  finally:w.close();b.close();(OUT/('errors-before.json' if '--baseline' in sys.argv else 'errors.json')).write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf8')
 if not rep['passed']:sys.exit(1)
if __name__=='__main__':main()
