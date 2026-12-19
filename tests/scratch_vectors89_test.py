from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
import tempfile,json
from pathlib import Path
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':[]}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'vector',report['cases'])
   try:
    (w.files/'names.h').write_text('#pragma once\n#include <vector>\n#include <string>\nusing Lines = std::vector<std::string>;\n')
    def build(src,expected='',code=0,error=None):
     (w.files/'main.cpp').write_text('#include "names.h"\n#include <iostream>\nusing namespace std;\nint main(){'+src+'}',encoding='utf8');w.build('coff main',expected,code,error=error)
    build('Lines x; string s="first"; x.push_back(s);s="changed";x.push_back(s);x[1]=x[0];x[0]=x[0];cout<<x[0]<<":"<<x[1]<<endl;x.pop_back();return x.size();','first:first\n',1)
    build('std::vector<std::string> words;string t(400,65);for(int i=0;i<20;i++) words.push_back(t);cout<<words[19]<<endl;words.clear();return words.empty();','A'*400+'\n',1)
    build('Lines xs;xs.push_back(33);return 1;',error='E905')
    build('Lines xs;cout<<xs["bad"];return 0;',error='E903')
    (w.files/'api.h').write_text('#pragma once\n#include "names.h"\nint change(Lines a);void appendRow(Lines& a);Lines makeRows(int n);\n')
    (w.files/'ops.cpp').write_text('#include "api.h"\nint change(Lines a){a[0]="local";a.push_back("private");return a.size();}void appendRow(Lines& a){a.push_back("shared");}Lines makeRows(int n){Lines x;for(int i=0;i<n;i++)x.push_back("seed");return x;}')
    (w.files/'main.cpp').write_text('#include "api.h"\n#include <iostream>\nusing namespace std;int main(){Lines x=makeRows(8);int n=change(x);appendRow(x);Lines y=x;y[0]="copy";cout<<x[0]<<":"<<x[8]<<":"<<y[0]<<endl;return n;}')
    image=w.build('coff main ops','seed:shared:copy\n',9)
    assert image==w.build('objlink main ops','seed:shared:copy\n',9)
    build('Lines a;a.push_back("one");a.push_back("two");a.push_back("end");for(std::string word:a){if(word=="two")continue;if(word=="end")break;word+="!";cout<<word<<endl;}cout<<a[0]<<endl;return 0;','one!\none\n')
    build('Lines list;list.push_back("early");for(string word:list){return word.size();}return 0;','',5)
    build('Lines a;for(string s:a){return 1;}return 0;')
    build('Lines a;a.push_back(";general");string name=a[0].substr(1);cout<<name<<":"<<a[0][0]<<endl;return name.size();','general:;\n',7)
    build('Lines a;a.push_back("012345");a.push_back(a[0].substr(1,3));cout<<a[1]<<endl;return 0;','123\n')
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'vectors.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
