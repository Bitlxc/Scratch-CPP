from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,json
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':[]}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'strings',report['cases'])
   try:
    (w.files/'api.h').write_text('#pragma once\n#include <string>\nint change(std::string s, int k);int cmp(std::string s,std::string t);\n')
    (w.files/'ops.cpp').write_text('#include "api.h"\n#include <iostream>\nint change(std::string s,int k){s="["+s+"]";std::cout<<s<<std::endl;return s.size()+k;}int cmp(std::string s,std::string t){return s.compare(1,3,t);}')
    def run(src,out='',rc=0,error=None):
     (w.files/'main.cpp').write_text('#include "api.h"\n#include <iostream>\nusing namespace std;int main(){'+src+'}',encoding='utf8');return w.build('coff main ops',out,rc,error=error)
    run('string x="alpha";int k=change(x,10);cout<<x<<endl;return k;','[alpha]\nalpha\n',17)
    run('return change("",3);','[]\n',5)
    run('string a="abc";if(a.compare("abc")!=0)return 1;if(a.compare(1,99,"bc")!=0)return 2;if(a.compare(3,9,"x")>=0)return 3;if(a.compare(0,0,"")!=0)return 4;if(cmp("_add!","add")!=0)return 5;return 0;')
    run('string a="hi";return a.compare(42);',error='E921')
    (w.files/'api.h').write_text('#pragma once\n#include <string>\nvoid change(std::string &s);void relay(std::string &s);int sizeOf(const std::string &s);\n')
    (w.files/'ops.cpp').write_text('#include "api.h"\nvoid change(std::string &s){s="["+s+"]";s+=" extended";}void relay(std::string &s){change(s);}int sizeOf(const std::string &s){return s.size();}')
    run('string x="abc";relay(x);cout<<x<<endl;return sizeOf(x);','[abc] extended\n',14)
    run('change("no");return 0;',error='E922')
    run('string x="abcdef";string y=x.substr(2,3);x=x.substr(3);cout<<x<<":"<<y<<endl;return y.size();','def:cde\n',3)
    run('string x(600,65);vector<string> a;a.push_back(x.substr(100,400));a.push_back(x.substr(600));x="other";cout<<a[0]<<":"<<a[1]<<endl;return a.size();','A'*400+':\n',2)
    run('string x="test";cout<<x.substr(2,30)<<endl;return 0;','st\n')
    run('string a="  +12test";string b="-7";cout<<stoi(a)<<":"<<std::stoi(b)<<endl;return stoi(a)+stoi(b);','12:-7\n',5)
    run('cout<<stoi("2147483647")<<endl;cout<<stoi("-2147483648")<<endl;return 0;','2147483647\n-2147483648\n')
    run('return stoi("2147483648");','',3)
    run('return stoi("-x");','',3)
    run('return stoi(3);',error='E933')
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'strings.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
