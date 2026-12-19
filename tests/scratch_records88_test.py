from tests.scratch_multi88_test import *

def run():
 ctypes.windll.kernel32.SetErrorMode(3)
 log=[];report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':log,'passed':False}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
   w=Workspace(browser,Path(d)/'records',log)
   try:
    (w.files/'entry.h').write_text('#pragma once\n#include <string>\nstruct Entry { static int serial; int id; std::string text; bool marked=false; Entry(std::string s): id(serial++),text(s) {} };\n',encoding='utf8')
    (w.files/'main.cpp').write_text('#include <iostream>\n#include "entry.h"\nusing std::cout; using std::endl; int main(){ std::string s="red"; Entry a(s); s="blue"; Entry b(s); cout<<a.id<<":"<<a.text<<":"<<b.id<<":"<<b.text<<endl;return Entry::serial;}',encoding='utf8')
    (w.files/'ids.cpp').write_text('#include "entry.h"\nint Entry::serial = 7;\n',encoding='utf8')
    raw=w.build('coff main ids','7:red:8:blue\n',9);(OUT/'Records.exe').write_bytes(raw)
    assert w.build('objlink main ids','7:red:8:blue\n',9)==raw
    w.build('objlink main',error='未定义符号')
    (w.files/'main.cpp').write_text('#include <iostream>\n#include <vector>\n#include "entry.h"\nusing namespace std; int main(){string s(400,65); Entry a(s); a.text=a.text; vector<Entry> rows;rows.push_back(a);a.text="short";rows.push_back(a);rows.pop_back();cout<<rows[0].text<<endl;rows.clear();return Entry::serial;}',encoding='utf8')
    w.build('coff main ids','A'*400+'\n',8)
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'records.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run()
