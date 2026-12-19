from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,json
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':[]}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'literals',report['cases'])
   try:
    def build(s,expected='',code=0,error=None,args=()):
     (w.files/'main.cpp').write_text('#include <iostream>\n#include <string>\nusing namespace std;\n'+s,encoding='utf8');w.build('coff main',expected,code,args,error)
    build(r'int main(){cout<<"abc\101-\u2591\u251C\u2500\u00E9"<<endl;return 0;}','abcA-░├─é\n')
    build(r'int main(){cout<<"\033[2J\e[1;1H";return 0;}','\x1b[2J\x1b[1;1H')
    build('int main(int n,char const *v[]){cout<<v[1];return n;}','a b',2,args=['a b'])
    build('int main(int n,const char** v){v[1][0]=65;return n;}',error='E916')
    build('typedef struct Row{bool done;std::string title;}Row;int main(){Row r={.done=false,.title="clean"};cout<<r.title;return r.done;}','clean')
    build(r'int main(){cout<<"\777";return 0;}',error='E918')
    build(r'int main(){cout<<"\uD800";return 0;}',error='E919')
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'literals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
